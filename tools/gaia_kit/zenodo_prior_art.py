"""Deep Zenodo Prior-Art Scanner for Gaia DR4 targets.

Searches Zenodo REST API by exact `source_id`, target names, and recent Gaia DR4
topic queries, then downloads and scans *inside* `.csv`, `.tsv`, `.json`, `.txt`,
`.zip`, and `.tar.gz` attachments (cached in SQLite) for `source_id`, name, and
spherical coordinate matches.
"""

from __future__ import annotations

import csv
import io
import json
import math
import re
import tarfile
import time
import zipfile
from typing import Any, Callable

from .cache import SQLiteCache, cached_http_request, make_cache_key

ZENODO_RECORDS_URL = "https://zenodo.org/api/records"
DEFAULT_TOPIC_QUERY = "Gaia DR4 (compact OR flyby OR quintuple OR exoplanet)"
DEFAULT_ATTACHMENT_TTL_SECONDS: float = 30 * 24 * 3600  # 30 days
DEFAULT_MAX_FILE_BYTES: int = 50 * 1024 * 1024  # 50 MB

TEXT_EXTENSIONS = (".csv", ".tsv", ".json", ".txt", ".dat", ".md")
ARCHIVE_EXTENSIONS = (".zip", ".tar.gz", ".tgz", ".tar")

RA_COL_NAMES = frozenset(
    {"ra", "ra_deg", "ra_icrs", "raj2000", "_raj2000", "ra_j2000", "ra_epoch", "ra_gaia"}
)
DEC_COL_NAMES = frozenset(
    {"dec", "dec_deg", "dec_icrs", "dej2000", "_dej2000", "dec_j2000", "dec_epoch", "dec_gaia"}
)


def angular_sep_arcsec(ra1_deg: float, dec1_deg: float, ra2_deg: float, dec2_deg: float) -> float:
    """Compute spherical angular separation in arcseconds using the haversine formula."""
    r1 = math.radians(ra1_deg)
    d1 = math.radians(dec1_deg)
    r2 = math.radians(ra2_deg)
    d2 = math.radians(dec2_deg)
    dra = r2 - r1
    ddec = d2 - d1
    a = math.sin(ddec / 2.0) ** 2 + math.cos(d1) * math.cos(d2) * math.sin(dra / 2.0) ** 2
    a = min(1.0, max(0.0, a))
    return math.degrees(2.0 * math.asin(math.sqrt(a))) * 3600.0


def _try_float(val: Any) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        f = float(val)
        return f if math.isfinite(f) else None
    s = str(val).strip()
    if not s:
        return None
    try:
        f = float(s)
        return f if math.isfinite(f) else None
    except ValueError:
        return None


def _file_kind(filename: str) -> str | None:
    lower = filename.lower()
    if lower.endswith(".zip"):
        return "zip"
    if lower.endswith(".tar.gz") or lower.endswith(".tgz") or lower.endswith(".tar"):
        return "tar"
    for ext in TEXT_EXTENSIONS:
        if lower.endswith(ext):
            return ext.lstrip(".")
    return None


def _compile_patterns(
    source_ids: list[str],
    names: list[str],
) -> tuple[list[tuple[str, re.Pattern[str]]], list[tuple[str, re.Pattern[str]]]]:
    sid_patterns = [
        (sid, re.compile(rf"(?<!\d){re.escape(sid)}(?!\d)"))
        for sid in source_ids
        if sid
    ]
    name_patterns = [
        (name, re.compile(rf"(?<![A-Za-z0-9]){re.escape(name)}(?![A-Za-z0-9])", re.IGNORECASE))
        for name in names
        if name
    ]
    return sid_patterns, name_patterns


def _extract_snippet(text: str, start: int, end: int, radius: int = 60) -> str:
    lo = max(0, start - radius)
    hi = min(len(text), end + radius)
    return " ".join(text[lo:hi].split())


def _scan_text_lines(
    text: str,
    *,
    where: str,
    sid_patterns: list[tuple[str, re.Pattern[str]]],
    name_patterns: list[tuple[str, re.Pattern[str]]],
) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    if not sid_patterns and not name_patterns:
        return hits

    for line_no, line in enumerate(text.splitlines(), start=1):
        if not line:
            continue
        for sid, pat in sid_patterns:
            m = pat.search(line)
            if m:
                hits.append(
                    {
                        "match_where": where,
                        "match_type": "source_id",
                        "target": sid,
                        "line_or_row": line_no,
                        "separation_arcsec": None,
                        "snippet": _extract_snippet(line, m.start(), m.end()),
                    }
                )
        for name, pat in name_patterns:
            m = pat.search(line)
            if m:
                hits.append(
                    {
                        "match_where": where,
                        "match_type": "name",
                        "target": name,
                        "line_or_row": line_no,
                        "separation_arcsec": None,
                        "snippet": _extract_snippet(line, m.start(), m.end()),
                    }
                )
    return hits


def _scan_delimited_coords(
    text: str,
    *,
    delimiter: str,
    where: str,
    coords: list[tuple[float, float]],
    radius_arcsec: float,
) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    if not coords:
        return hits

    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    if not reader.fieldnames:
        return hits

    lower_map = {col.strip().lower(): col for col in reader.fieldnames if col}
    ra_col = next((lower_map[c] for c in RA_COL_NAMES if c in lower_map), None)
    dec_col = next((lower_map[c] for c in DEC_COL_NAMES if c in lower_map), None)
    if not ra_col or not dec_col:
        return hits

    for row_no, row in enumerate(reader, start=2):
        ra_val = _try_float(row.get(ra_col))
        dec_val = _try_float(row.get(dec_col))
        if ra_val is None or dec_val is None:
            continue
        if not (-90.0 <= dec_val <= 90.0 and -360.0 <= ra_val <= 360.0):
            continue
        for target_ra, target_dec in coords:
            sep = angular_sep_arcsec(target_ra, target_dec, ra_val, dec_val)
            if sep <= radius_arcsec:
                hits.append(
                    {
                        "match_where": where,
                        "match_type": "coordinate",
                        "target": f"{target_ra:.6f},{target_dec:.6f}",
                        "line_or_row": row_no,
                        "separation_arcsec": round(sep, 3),
                        "snippet": f"{ra_col}={ra_val}, {dec_col}={dec_val}",
                    }
                )
    return hits


def _scan_json_coords(
    obj: Any,
    *,
    where: str,
    coords: list[tuple[float, float]],
    radius_arcsec: float,
    path: str = "$",
) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    if not coords:
        return hits

    if isinstance(obj, dict):
        lower_keys = {str(k).strip().lower(): k for k in obj.keys()}
        ra_key = next((lower_keys[c] for c in RA_COL_NAMES if c in lower_keys), None)
        dec_key = next((lower_keys[c] for c in DEC_COL_NAMES if c in lower_keys), None)
        if ra_key is not None and dec_key is not None:
            ra_val = _try_float(obj.get(ra_key))
            dec_val = _try_float(obj.get(dec_key))
            if (
                ra_val is not None
                and dec_val is not None
                and -90.0 <= dec_val <= 90.0
                and -360.0 <= ra_val <= 360.0
            ):
                for target_ra, target_dec in coords:
                    sep = angular_sep_arcsec(target_ra, target_dec, ra_val, dec_val)
                    if sep <= radius_arcsec:
                        hits.append(
                            {
                                "match_where": where,
                                "match_type": "coordinate",
                                "target": f"{target_ra:.6f},{target_dec:.6f}",
                                "line_or_row": path,
                                "separation_arcsec": round(sep, 3),
                                "snippet": f"{ra_key}={ra_val}, {dec_key}={dec_val}",
                            }
                        )
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                hits.extend(
                    _scan_json_coords(
                        v,
                        where=where,
                        coords=coords,
                        radius_arcsec=radius_arcsec,
                        path=f"{path}.{k}",
                    )
                )
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            if isinstance(item, (dict, list)):
                hits.extend(
                    _scan_json_coords(
                        item,
                        where=where,
                        coords=coords,
                        radius_arcsec=radius_arcsec,
                        path=f"{path}[{idx}]",
                    )
                )
    return hits


def scan_payload_bytes(
    filename: str,
    payload: bytes,
    *,
    sid_patterns: list[tuple[str, re.Pattern[str]]],
    name_patterns: list[tuple[str, re.Pattern[str]]],
    coords: list[tuple[float, float]],
    coord_radius_arcsec: float = 10.0,
    where_prefix: str = "attachment:",
    depth: int = 0,
) -> tuple[list[dict[str, Any]], int]:
    """Scan a single file or archive payload in memory.

    Returns `(hits, archive_members_scanned)`.
    """
    kind = _file_kind(filename)
    if kind is None:
        return [], 0

    hits: list[dict[str, Any]] = []
    members_scanned = 0

    if kind == "zip":
        if depth > 1:
            return [], 0
        with zipfile.ZipFile(io.BytesIO(payload)) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                member_kind = _file_kind(info.filename)
                if member_kind is None:
                    continue
                if info.file_size > DEFAULT_MAX_FILE_BYTES:
                    continue
                member_bytes = zf.read(info)
                members_scanned += 1
                sub_hits, sub_members = scan_payload_bytes(
                    info.filename,
                    member_bytes,
                    sid_patterns=sid_patterns,
                    name_patterns=name_patterns,
                    coords=coords,
                    coord_radius_arcsec=coord_radius_arcsec,
                    where_prefix=f"{where_prefix}{filename}!",
                    depth=depth + 1,
                )
                hits.extend(sub_hits)
                members_scanned += sub_members
        return hits, members_scanned

    if kind == "tar":
        if depth > 1:
            return [], 0
        with tarfile.open(fileobj=io.BytesIO(payload), mode="r:*") as tf:
            for member in tf.getmembers():
                if not member.isfile():
                    continue
                member_kind = _file_kind(member.name)
                if member_kind is None:
                    continue
                if member.size > DEFAULT_MAX_FILE_BYTES:
                    continue
                extracted = tf.extractfile(member)
                if extracted is None:
                    continue
                member_bytes = extracted.read()
                members_scanned += 1
                sub_hits, sub_members = scan_payload_bytes(
                    member.name,
                    member_bytes,
                    sid_patterns=sid_patterns,
                    name_patterns=name_patterns,
                    coords=coords,
                    coord_radius_arcsec=coord_radius_arcsec,
                    where_prefix=f"{where_prefix}{filename}!",
                    depth=depth + 1,
                )
                hits.extend(sub_hits)
                members_scanned += sub_members
        return hits, members_scanned

    # Plain text / structured table / JSON
    text = payload.decode("utf-8", errors="replace")
    where = f"{where_prefix}{filename}"
    hits.extend(
        _scan_text_lines(
            text,
            where=where,
            sid_patterns=sid_patterns,
            name_patterns=name_patterns,
        )
    )

    if coords:
        if kind == "csv":
            hits.extend(
                _scan_delimited_coords(
                    text,
                    delimiter=",",
                    where=where,
                    coords=coords,
                    radius_arcsec=coord_radius_arcsec,
                )
            )
        elif kind == "tsv":
            hits.extend(
                _scan_delimited_coords(
                    text,
                    delimiter="\t",
                    where=where,
                    coords=coords,
                    radius_arcsec=coord_radius_arcsec,
                )
            )
        elif kind == "json":
            try:
                parsed = json.loads(text)
            except json.JSONDecodeError:
                parsed = None
            if parsed is not None:
                hits.extend(
                    _scan_json_coords(
                        parsed,
                        where=where,
                        coords=coords,
                        radius_arcsec=coord_radius_arcsec,
                    )
                )

    return hits, members_scanned


def _search_zenodo_records(
    query: str,
    *,
    size: int = 25,
    sort: str = "mostrecent",
    cache: SQLiteCache | None = None,
    no_cache: bool = False,
    ttl: float | None = ...,  # type: ignore[assignment]
    timeout: float = 45.0,
    retries: int = 3,
    opener: Callable[..., Any] | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> list[dict[str, Any]]:
    params = {"q": query, "size": str(size), "sort": sort}
    cache_key = make_cache_key("zenodo_search", query, size, sort)
    payload, _ = cached_http_request(
        ZENODO_RECORDS_URL,
        method="GET",
        params=params,
        headers={"Accept": "application/json"},
        cache=cache,
        namespace="zenodo",
        cache_key=cache_key,
        label=f"zenodo:{query[:160]}",
        no_cache=no_cache,
        ttl=ttl,
        timeout=timeout,
        retries=retries,
        opener=opener,
        sleep_fn=sleep_fn,
    )
    obj = json.loads(payload.decode("utf-8"))
    hits_block = obj.get("hits", {})
    if isinstance(hits_block, dict):
        return list(hits_block.get("hits", []))
    return []


def _record_summary(record: dict[str, Any]) -> dict[str, Any]:
    meta = record.get("metadata") or {}
    links = record.get("links") or {}
    return {
        "record_id": record.get("id"),
        "doi": record.get("doi") or meta.get("doi") or "",
        "title": meta.get("title") or "",
        "publication_date": meta.get("publication_date") or "",
        "url": links.get("self_html") or links.get("html") or f"https://zenodo.org/records/{record.get('id')}",
    }


def _attachment_url(record_id: Any, file_info: dict[str, Any]) -> str | None:
    links = file_info.get("links") or {}
    for key in ("self", "download", "content"):
        if links.get(key):
            return str(links[key])
    fname = file_info.get("key") or file_info.get("filename")
    if record_id is not None and fname:
        return f"{ZENODO_RECORDS_URL}/{record_id}/files/{fname}/content"
    return None


def scan_zenodo_prior_art(
    *,
    source_ids: list[str] | None = None,
    coords: list[tuple[float, float]] | None = None,
    names: list[str] | None = None,
    topic_query: str | None = DEFAULT_TOPIC_QUERY,
    max_records: int = 25,
    coord_radius_arcsec: float = 10.0,
    scan_attachments: bool = True,
    max_file_bytes: int = DEFAULT_MAX_FILE_BYTES,
    cache: SQLiteCache | None = None,
    no_cache: bool = False,
    ttl: float | None = ...,  # type: ignore[assignment]
    attachment_ttl: float | None = DEFAULT_ATTACHMENT_TTL_SECONDS,
    timeout: float = 60.0,
    retries: int = 3,
    opener: Callable[..., Any] | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """Run a deep Zenodo prior-art scan across metadata AND archive/table attachments."""
    clean_sids = [str(s).strip() for s in (source_ids or []) if str(s).strip()]
    clean_names = [str(n).strip() for n in (names or []) if str(n).strip()]
    clean_coords = [(float(ra), float(dec)) for ra, dec in (coords or [])]

    sid_patterns, name_patterns = _compile_patterns(clean_sids, clean_names)

    queries_to_run: list[tuple[str, int]] = []
    for sid in clean_sids:
        queries_to_run.append((f'"{sid}"', 10))
    for name in clean_names:
        queries_to_run.append((f'"{name}"', 10))
    if topic_query and topic_query.strip():
        queries_to_run.append((topic_query.strip(), max_records))

    records_by_id: dict[str, dict[str, Any]] = {}
    queries_run: list[dict[str, Any]] = []

    for q, size in queries_to_run:
        try:
            recs = _search_zenodo_records(
                q,
                size=size,
                cache=cache,
                no_cache=no_cache,
                ttl=ttl,
                timeout=timeout,
                retries=retries,
                opener=opener,
                sleep_fn=sleep_fn,
            )
            queries_run.append({"query": q, "returned": len(recs), "error": None})
            for rec in recs:
                rec_id = str(rec.get("id"))
                if rec_id not in records_by_id:
                    records_by_id[rec_id] = rec
        except Exception as exc:  # noqa: BLE001
            queries_run.append({"query": q, "returned": 0, "error": str(exc)})

    all_hits: list[dict[str, Any]] = []
    skipped_files: list[dict[str, Any]] = []
    attachments_scanned = 0
    archive_members_scanned = 0

    for rec in records_by_id.values():
        summary = _record_summary(rec)
        meta = rec.get("metadata") or {}
        meta_text = "\n".join(
            [
                str(meta.get("title") or ""),
                str(meta.get("description") or ""),
                " ".join(str(k) for k in (meta.get("keywords") or [])),
                " ".join(
                    str(c.get("name", ""))
                    for c in (meta.get("creators") or [])
                    if isinstance(c, dict)
                ),
            ]
        )
        for h in _scan_text_lines(
            meta_text,
            where="metadata",
            sid_patterns=sid_patterns,
            name_patterns=name_patterns,
        ):
            all_hits.append({**summary, **h})

        if not scan_attachments:
            continue

        for file_info in rec.get("files") or []:
            filename = str(file_info.get("key") or file_info.get("filename") or "")
            if not filename:
                continue
            kind = _file_kind(filename)
            if kind is None:
                skipped_files.append(
                    {
                        "record_id": summary["record_id"],
                        "filename": filename,
                        "reason": "unsupported_ext",
                    }
                )
                continue

            size_bytes = file_info.get("size")
            if isinstance(size_bytes, int) and size_bytes > max_file_bytes:
                skipped_files.append(
                    {
                        "record_id": summary["record_id"],
                        "filename": filename,
                        "size_bytes": size_bytes,
                        "reason": "too_large",
                    }
                )
                continue

            url = _attachment_url(summary["record_id"], file_info)
            if not url:
                continue

            checksum = str(file_info.get("checksum") or "")
            file_cache_key = make_cache_key("zenodo_file", url, checksum)
            try:
                payload, _ = cached_http_request(
                    url,
                    method="GET",
                    cache=cache,
                    namespace="zenodo_file",
                    cache_key=file_cache_key,
                    label=f"zenodo:{summary['record_id']}:{filename}",
                    no_cache=no_cache,
                    ttl=attachment_ttl,
                    timeout=timeout,
                    retries=retries,
                    opener=opener,
                    sleep_fn=sleep_fn,
                )
            except Exception as exc:  # noqa: BLE001
                skipped_files.append(
                    {
                        "record_id": summary["record_id"],
                        "filename": filename,
                        "reason": f"download_error: {exc}",
                    }
                )
                continue

            attachments_scanned += 1
            try:
                file_hits, sub_members = scan_payload_bytes(
                    filename,
                    payload,
                    sid_patterns=sid_patterns,
                    name_patterns=name_patterns,
                    coords=clean_coords,
                    coord_radius_arcsec=coord_radius_arcsec,
                )
                archive_members_scanned += sub_members
                for h in file_hits:
                    all_hits.append({**summary, **h})
            except (zipfile.BadZipFile, tarfile.TarError, OSError) as exc:
                skipped_files.append(
                    {
                        "record_id": summary["record_id"],
                        "filename": filename,
                        "reason": f"archive_error: {exc}",
                    }
                )

    return {
        "status": "PRIOR_ART_FOUND" if all_hits else "NO_PRIOR_ART_FOUND",
        "targets": {
            "source_ids": clean_sids,
            "coords": [{"ra": ra, "dec": dec} for ra, dec in clean_coords],
            "names": clean_names,
        },
        "queries_run": queries_run,
        "records_inspected": len(records_by_id),
        "attachments_scanned": attachments_scanned,
        "archive_members_scanned": archive_members_scanned,
        "skipped_files": skipped_files,
        "hits": all_hits,
    }


def format_prior_art_markdown(result: dict[str, Any]) -> str:
    """Format a Zenodo prior-art scan result as a concise Markdown report."""
    lines = [
        f"## Zenodo Deep Prior-Art Scan — `{result['status']}`",
        "",
        f"- **Records inspected:** {result['records_inspected']}",
        f"- **Attachments scanned:** {result['attachments_scanned']} "
        f"(archive members scanned: {result['archive_members_scanned']})",
        f"- **Hits:** {len(result['hits'])}",
    ]
    if result["skipped_files"]:
        lines.append(f"- **Skipped files:** {len(result['skipped_files'])}")

    if result["hits"]:
        lines.extend(
            [
                "",
                "| Record | Date | Target | Type | Where | Sep (\") | Title |",
                "| --- | --- | --- | --- | --- | --- | --- |",
            ]
        )
        for h in result["hits"]:
            sep = "" if h.get("separation_arcsec") is None else f"{h['separation_arcsec']:.2f}"
            title = str(h.get("title", "")).replace("|", "\\|")[:60]
            where = str(h.get("match_where", "")).replace("|", "\\|")
            rec_link = f"[{h.get('record_id')}]({h.get('url')})"
            lines.append(
                f"| {rec_link} | {h.get('publication_date', '')} | `{h.get('target')}` "
                f"| {h.get('match_type')} | `{where}` | {sep} | {title} |"
            )
    return "\n".join(lines)
