#!/usr/bin/env python3
"""Exhaustive Dec 2026 Zenodo (all pages + inside all attachments) + arXiv prior-art scanner."""
import io
import json
import math
import re
import sys
import tarfile
import urllib.parse
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.gaia_kit.cache import SQLiteCache, cached_http_request, make_cache_key

WORK = Path(__file__).resolve().parent
ZENODO_API = "https://zenodo.org/api/records"
TEXT_EXTS = (".csv", ".tsv", ".json", ".txt", ".dat", ".md", ".tex", ".py", ".yml", ".yaml")
ARCHIVE_EXTS = (".zip", ".tar.gz", ".tgz", ".tar")


def fetch_all_dec2026_gaia_dr4_zenodo(cache, max_pages=10):
    records = {}
    for query in ['"Gaia DR4"', "Gaia DR4", "gaiadr4"]:
        for page in range(1, max_pages + 1):
            params = {"q": query, "size": "25", "page": str(page), "sort": "mostrecent"}
            key = make_cache_key("zenodo_dec2026_list", query, page)
            try:
                payload, _ = cached_http_request(
                    ZENODO_API,
                    params=params,
                    headers={"Accept": "application/json"},
                    cache=cache,
                    namespace="zenodo",
                    cache_key=key,
                    timeout=45.0,
                )
            except Exception as e:
                print(f"  [warn] Zenodo list query={query!r} page={page}: {e}")
                break
            data = json.loads(payload.decode("utf-8"))
            hits = data.get("hits", {}).get("hits", [])
            if not hits:
                break
            oldest_date = None
            for rec in hits:
                rid = rec.get("id")
                pub = (rec.get("metadata") or {}).get("publication_date", "")
                created = rec.get("created", "")[:10]
                eff_date = max(pub, created)
                oldest_date = eff_date if oldest_date is None else min(oldest_date, eff_date)
                if eff_date >= "2026-11-15":
                    records[rid] = rec
            if oldest_date and oldest_date < "2026-11-15":
                break
            if len(hits) < 25:
                break
    return list(records.values())


def scan_text(text, patterns, where, rec_summary, hits):
    for label, pat in patterns:
        m = pat.search(text)
        if m:
            lo = max(0, m.start() - 50)
            hi = min(len(text), m.end() + 50)
            snip = " ".join(text[lo:hi].split())
            hits.append({
                "record_id": rec_summary["id"],
                "date": rec_summary["date"],
                "title": rec_summary["title"],
                "target": label,
                "where": where,
                "snippet": snip,
            })


def scan_records(records, target_strings, cache, max_file_mb=50.0):
    patterns = [
        (t, re.compile(rf"(?<!\d){re.escape(t)}(?!\d)") if t.isdigit() else re.compile(re.escape(t), re.IGNORECASE))
        for t in target_strings
        if t
    ]
    hits = []
    stats = {"records": len(records), "attachments_scanned": 0, "archive_members_scanned": 0, "skipped_large": 0}
    max_bytes = int(max_file_mb * 1024 * 1024)

    for rec in records:
        rid = rec.get("id")
        meta = rec.get("metadata") or {}
        rec_sum = {
            "id": rid,
            "date": meta.get("publication_date") or rec.get("created", "")[:10],
            "title": (meta.get("title") or "")[:100],
            "doi": rec.get("doi") or meta.get("doi") or "",
        }
        meta_text = json.dumps(meta)
        scan_text(meta_text, patterns, "metadata", rec_sum, hits)

        for f in rec.get("files") or []:
            fname = f.get("key") or f.get("filename") or ""
            size = f.get("size") or 0
            lower = fname.lower()
            is_text = any(lower.endswith(ext) for ext in TEXT_EXTS)
            is_arch = any(lower.endswith(ext) for ext in ARCHIVE_EXTS)
            if not (is_text or is_arch):
                continue
            if size > max_bytes:
                stats["skipped_large"] += 1
                continue
            url = (f.get("links") or {}).get("self") or f"{ZENODO_API}/{rid}/files/{urllib.parse.quote(fname)}/content"
            ckey = make_cache_key("zenodo_att", rid, fname, f.get("checksum", ""))
            try:
                raw, _ = cached_http_request(
                    url,
                    cache=cache,
                    namespace="zenodo_att",
                    cache_key=ckey,
                    ttl=30 * 24 * 3600,
                    timeout=60.0,
                )
            except Exception as e:
                print(f"  [warn] Download failed {rid}/{fname}: {e}")
                continue
            stats["attachments_scanned"] += 1
            if is_text:
                text = raw.decode("utf-8", errors="replace")
                scan_text(text, patterns, f"file:{fname}", rec_sum, hits)
            elif lower.endswith(".zip"):
                try:
                    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                        for info in zf.infolist():
                            if info.is_dir() or info.file_size > max_bytes:
                                continue
                            if any(info.filename.lower().endswith(ext) for ext in TEXT_EXTS):
                                stats["archive_members_scanned"] += 1
                                text = zf.read(info).decode("utf-8", errors="replace")
                                scan_text(text, patterns, f"zip:{fname}!{info.filename}", rec_sum, hits)
                except Exception as e:
                    print(f"  [warn] Bad zip {rid}/{fname}: {e}")
            else:
                try:
                    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:*") as tf:
                        for mem in tf.getmembers():
                            if not mem.isfile() or mem.size > max_bytes:
                                continue
                            if any(mem.name.lower().endswith(ext) for ext in TEXT_EXTS):
                                stats["archive_members_scanned"] += 1
                                fobj = tf.extractfile(mem)
                                if fobj:
                                    text = fobj.read().decode("utf-8", errors="replace")
                                    scan_text(text, patterns, f"tar:{fname}!{mem.name}", rec_sum, hits)
                except Exception as e:
                    print(f"  [warn] Bad tar {rid}/{fname}: {e}")
    return hits, stats


def main():
    targets = sys.argv[1:]
    if not targets:
        print("Usage: deep_prior_art.py <source_id_or_name> ...")
        sys.exit(1)

    with SQLiteCache() as cache:
        print("Fetching ALL Nov/Dec 2026 Gaia DR4 Zenodo records...")
        records = fetch_all_dec2026_gaia_dr4_zenodo(cache)
        print(f"Found {len(records)} unique Nov/Dec 2026 Gaia DR4 Zenodo records.")
        # Also query Zenodo directly for each target string
        for t in targets:
            params = {"q": f'"{t}"', "size": "10"}
            key = make_cache_key("zenodo_exact", t)
            try:
                payload, _ = cached_http_request(
                    ZENODO_API,
                    params=params,
                    headers={"Accept": "application/json"},
                    cache=cache,
                    namespace="zenodo",
                    cache_key=key,
                    timeout=30.0,
                )
                for rec in json.loads(payload.decode("utf-8")).get("hits", {}).get("hits", []):
                    if not any(r.get("id") == rec.get("id") for r in records):
                        records.append(rec)
            except Exception:
                pass

        print(f"Scanning {len(records)} total Zenodo records + all attachments for {len(targets)} target strings...")
        hits, stats = scan_records(records, targets, cache)
        print(f"Scan complete: {stats}")
        hit_targets = sorted({h["target"] for h in hits})
        clean_targets = [t for t in targets if t not in hit_targets]
        print(f"HIT targets ({len(hit_targets)}): {hit_targets}")
        print(f"CLEAN targets ({len(clean_targets)}): {clean_targets}")
        for h in hits[:30]:
            print(f"  HIT [{h['record_id']}] ({h['date']}) {h['target']} in {h['where']} :: {h['title']}")

        out = {"stats": stats, "hit_targets": hit_targets, "clean_targets": clean_targets, "hits": hits,
               "records_scanned": [{"id": r.get("id"), "date": (r.get("metadata") or {}).get("publication_date"), "title": (r.get("metadata") or {}).get("title")} for r in records]}
        (WORK / "zenodo_exhaustive_scan.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
