"""Cached ESA Gaia DR4 (and generic IVOA) TAP synchronous query runner."""

from __future__ import annotations

import csv
import io
import json
import time
from typing import Any, Callable

from .cache import SQLiteCache, cached_http_request, make_cache_key

GAIA_TAP_URL = "https://gea.esac.esa.int/tap-server/tap/sync"
SIMBAD_TAP_URL = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"
VIZIER_TAP_URL = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"


def normalize_adql(adql: str) -> str:
    """Collapse arbitrary whitespace so equivalent ADQL queries share a cache key."""
    return " ".join(adql.strip().split())


def parse_tap_json(payload: bytes) -> tuple[list[str], list[dict[str, Any]]]:
    """Parse an IVOA/ESA TAP JSON response into `(columns, rows)`."""
    obj = json.loads(payload.decode("utf-8"))
    metadata = obj.get("metadata", [])
    columns = [str(col.get("name", f"col_{i}")) for i, col in enumerate(metadata)]
    data = obj.get("data", [])
    rows: list[dict[str, Any]] = []
    for raw_row in data:
        if isinstance(raw_row, dict):
            rows.append(raw_row)
        else:
            rows.append(dict(zip(columns, raw_row)))
    return columns, rows


def parse_tap_csv(payload: bytes) -> tuple[list[str], list[dict[str, Any]]]:
    """Parse a TAP CSV response into `(columns, rows)`."""
    text = payload.decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    columns = list(reader.fieldnames or [])
    rows = [dict(row) for row in reader]
    return columns, rows


def format_rows_csv(columns: list[str], rows: list[dict[str, Any]]) -> str:
    """Serialize `(columns, rows)` to deterministic CSV text."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: ("" if row.get(k) is None else row.get(k)) for k in columns})
    return buf.getvalue()


def format_rows_markdown(
    columns: list[str],
    rows: list[dict[str, Any]],
    *,
    max_rows: int | None = None,
) -> str:
    """Render `(columns, rows)` as a clean GitHub-flavored Markdown table."""
    if not columns:
        return "_No columns returned._"
    shown = rows if max_rows is None else rows[:max_rows]
    header = "| " + " | ".join(columns) + " |"
    sep = "| " + " | ".join(["---"] * len(columns)) + " |"
    lines = [header, sep]
    for row in shown:
        vals = []
        for col in columns:
            val = row.get(col)
            if val is None:
                vals.append("")
            elif isinstance(val, float):
                vals.append(f"{val:.6g}")
            else:
                vals.append(str(val).replace("|", "\\|").replace("\n", " "))
        lines.append("| " + " | ".join(vals) + " |")
    if max_rows is not None and len(rows) > max_rows:
        lines.append(f"\n_Showing {max_rows} of {len(rows)} rows._")
    return "\n".join(lines)


def run_tap_query(
    adql: str,
    *,
    endpoint: str = GAIA_TAP_URL,
    fmt: str = "json",
    namespace: str = "tap",
    cache: SQLiteCache | None = None,
    no_cache: bool = False,
    ttl: float | None = ...,  # type: ignore[assignment]
    timeout: float = 60.0,
    retries: int = 3,
    backoff_base: float = 1.0,
    opener: Callable[..., Any] | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """Execute a synchronous TAP ADQL query with SQLite caching and 5xx retries.

    `fmt` may be `'json'` or `'csv'`. Returns a structured dict containing:
    `endpoint`, `query`, `format`, `columns`, `rows`, `row_count`, `cached`,
    and (when `fmt == 'csv'`) `raw_csv`.
    """
    fmt_lower = fmt.lower()
    if fmt_lower not in {"json", "csv"}:
        raise ValueError(f"Unsupported TAP format: {fmt!r} (expected 'json' or 'csv')")

    normalized = normalize_adql(adql)
    cache_key = make_cache_key(namespace, endpoint, fmt_lower, normalized)
    params = {
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": fmt_lower,
        "QUERY": normalized,
    }
    accept = "application/json" if fmt_lower == "json" else "text/csv"

    payload, from_cache = cached_http_request(
        endpoint,
        method="POST",
        params=params,
        headers={"Accept": accept},
        cache=cache,
        namespace=namespace,
        cache_key=cache_key,
        label=normalized[:200],
        no_cache=no_cache,
        ttl=ttl,
        timeout=timeout,
        retries=retries,
        backoff_base=backoff_base,
        opener=opener,
        sleep_fn=sleep_fn,
    )

    if fmt_lower == "json":
        columns, rows = parse_tap_json(payload)
        return {
            "endpoint": endpoint,
            "query": normalized,
            "format": "json",
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
            "cached": from_cache,
        }

    columns, rows = parse_tap_csv(payload)
    return {
        "endpoint": endpoint,
        "query": normalized,
        "format": "csv",
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "cached": from_cache,
        "raw_csv": payload.decode("utf-8", errors="replace"),
    }
