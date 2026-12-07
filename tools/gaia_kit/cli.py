"""Unified CLI for gaia_kit: `python3 -m tools.gaia_kit tap|prior-art|vet|stats`."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Callable, Sequence

from .cache import DEFAULT_TTL_SECONDS, SQLiteCache
from .tap import GAIA_TAP_URL, format_rows_csv, format_rows_markdown, run_tap_query
from .vet import format_vet_markdown, vet_sources
from .zenodo_prior_art import (
    DEFAULT_MAX_FILE_BYTES,
    DEFAULT_TOPIC_QUERY,
    format_prior_art_markdown,
    scan_zenodo_prior_art,
)


def _split_csv_args(values: list[str] | None) -> list[str]:
    out: list[str] = []
    for item in values or []:
        for part in item.split(","):
            s = part.strip()
            if s:
                out.append(s)
    return out


def _parse_coords(coord_args: list[str] | None) -> list[tuple[float, float]]:
    coords: list[tuple[float, float]] = []
    for raw in coord_args or []:
        parts = [p.strip() for p in raw.split(",")]
        if len(parts) != 2:
            raise ValueError(f"Invalid --coord value {raw!r}; expected 'RA,DEC' in degrees.")
        coords.append((float(parts[0]), float(parts[1])))
    return coords


def _write_output(text: str, output_path: str | None) -> None:
    if output_path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + ("\n" if not text.endswith("\n") else ""), encoding="utf-8")
    else:
        print(text)


def _add_cache_flags(parser: argparse.ArgumentParser, *, suppress_defaults: bool = False) -> None:
    default_none = argparse.SUPPRESS if suppress_defaults else None
    default_false = argparse.SUPPRESS if suppress_defaults else False
    parser.add_argument(
        "--cache",
        dest="cache_path",
        default=default_none,
        help="Path to SQLite cache DB (default: $GAIA_KIT_CACHE or ~/.cache/gaia_kit/cache.sqlite).",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        default=default_false,
        help="Bypass cache reads for this command (still writes fresh responses to cache).",
    )
    parser.add_argument(
        "--ttl",
        type=float,
        default=argparse.SUPPRESS if suppress_defaults else DEFAULT_TTL_SECONDS,
        help="Cache TTL in seconds (default: 604800 = 7 days).",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m tools.gaia_kit",
        description="Deterministic, SQLite-cached Gaia DR4 astronomy research toolkit.",
    )
    _add_cache_flags(parser, suppress_defaults=True)

    subparsers = parser.add_subparsers(dest="command", required=True)

    # --- tap ---
    p_tap = subparsers.add_parser("tap", help="Run a cached ESA Gaia DR4 (or IVOA) TAP sync query.")
    _add_cache_flags(p_tap)
    q_group = p_tap.add_mutually_exclusive_group(required=True)
    q_group.add_argument("--query", "-q", help="ADQL query string.")
    q_group.add_argument("--query-file", "-f", help="Path to file containing ADQL query.")
    p_tap.add_argument("--endpoint", default=GAIA_TAP_URL, help=f"TAP sync URL (default: {GAIA_TAP_URL}).")
    p_tap.add_argument(
        "--format",
        choices=("json", "csv", "markdown"),
        default="json",
        help="Output format (default: json).",
    )
    p_tap.add_argument("--timeout", type=float, default=60.0, help="HTTP timeout in seconds.")
    p_tap.add_argument("--retries", type=int, default=3, help="Retry count on transient 5xx/network errors.")
    p_tap.add_argument("--output", "-o", help="Write output to file instead of stdout.")

    # --- prior-art ---
    p_pa = subparsers.add_parser(
        "prior-art",
        help="Deep Zenodo prior-art scanner (searches metadata + inside .csv/.tsv/.json/.txt/.zip/.tar.gz).",
    )
    _add_cache_flags(p_pa)
    p_pa.add_argument(
        "--source-id",
        action="append",
        dest="source_ids",
        default=[],
        help="Target Gaia DR4 source_id (repeatable or comma-separated).",
    )
    p_pa.add_argument(
        "--coord",
        action="append",
        dest="coords",
        default=[],
        help="Target ICRS coordinate 'RA,DEC' in degrees (repeatable).",
    )
    p_pa.add_argument(
        "--name",
        action="append",
        dest="names",
        default=[],
        help="Target name / alias to search (repeatable).",
    )
    p_pa.add_argument(
        "--topic-query",
        default=DEFAULT_TOPIC_QUERY,
        help=f"Recent Zenodo topic query (default: {DEFAULT_TOPIC_QUERY!r}).",
    )
    p_pa.add_argument(
        "--no-topic",
        action="store_true",
        help="Disable topic search and query only explicit source_ids/names.",
    )
    p_pa.add_argument("--max-records", type=int, default=25, help="Max records per topic query (default: 25).")
    p_pa.add_argument(
        "--radius-arcsec",
        type=float,
        default=10.0,
        help="Coordinate match radius in arcseconds (default: 10.0).",
    )
    p_pa.add_argument(
        "--max-file-mb",
        type=float,
        default=DEFAULT_MAX_FILE_BYTES / (1024 * 1024),
        help="Skip attachments larger than this size in MB (default: 50).",
    )
    p_pa.add_argument(
        "--no-attachments",
        action="store_true",
        help="Only scan Zenodo metadata (NOT recommended; default scans inside archives & tables).",
    )
    p_pa.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    p_pa.add_argument("--output", "-o", help="Write output to file instead of stdout.")

    # --- vet ---
    p_vet = subparsers.add_parser(
        "vet",
        help="Cached multi-catalog vetter (Gaia DR4 + NSS + spurious + <15\" neighbors + SIMBAD + VizieR).",
    )
    _add_cache_flags(p_vet)
    p_vet.add_argument(
        "positional_source_ids",
        nargs="*",
        help="Gaia DR4 source_ids (positional, space- or comma-separated).",
    )
    p_vet.add_argument(
        "--source-id",
        action="append",
        dest="source_ids",
        default=[],
        help="Gaia DR4 source_id (repeatable or comma-separated).",
    )
    p_vet.add_argument(
        "--neighbor-radius",
        type=float,
        default=15.0,
        help="Gaia DR4 cone-search neighbor radius in arcseconds (default: 15.0).",
    )
    p_vet.add_argument("--skip-neighbors", action="store_true", help="Skip Gaia DR4 neighbor cone search.")
    p_vet.add_argument("--skip-simbad", action="store_true", help="Skip SIMBAD TAP query.")
    p_vet.add_argument("--skip-vizier", action="store_true", help="Skip VizieR TAP queries.")
    p_vet.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    p_vet.add_argument("--output", "-o", help="Write output to file instead of stdout.")

    # --- stats ---
    p_stats = subparsers.add_parser("stats", help="Show SQLite cache statistics or purge/clear entries.")
    _add_cache_flags(p_stats)
    p_stats.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format (default: text).",
    )
    p_stats.add_argument("--purge-expired", action="store_true", help="Delete expired cache rows.")
    p_stats.add_argument(
        "--clear",
        nargs="?",
        const="__ALL__",
        default=None,
        metavar="NAMESPACE",
        help="Clear all cache entries, or only entries in NAMESPACE.",
    )

    return parser


def main(
    argv: Sequence[str] | None = None,
    *,
    opener: Callable[..., Any] | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    cache_path = getattr(args, "cache_path", None)
    no_cache = bool(getattr(args, "no_cache", False))
    ttl = getattr(args, "ttl", DEFAULT_TTL_SECONDS)

    with SQLiteCache(cache_path, default_ttl=ttl) as cache:
        if args.command == "stats":
            purged = cache.purge_expired() if args.purge_expired else 0
            cleared = 0
            if args.clear is not None:
                cleared = cache.clear(None if args.clear == "__ALL__" else args.clear)
            st = cache.stats()
            if args.purge_expired:
                st["purged_expired"] = purged
            if args.clear is not None:
                st["cleared_entries"] = cleared

            if args.format == "json":
                print(json.dumps(st, indent=2, sort_keys=True))
            else:
                print(f"Cache DB:      {st['db_path']} ({st['db_size_bytes']} bytes)")
                print(f"Entries:       {st['total_entries']} ({st['total_payload_bytes']} payload bytes)")
                print(
                    f"Hits / Misses: {st['hits']} / {st['misses']} "
                    f"(bypasses={st['bypasses']}, writes={st['writes']}, hit_rate={st['hit_rate']:.1%})"
                )
                if st["by_namespace"]:
                    print("Namespaces:")
                    for ns, info in st["by_namespace"].items():
                        print(f"  - {ns}: {info['entries']} entries ({info['payload_bytes']} bytes)")
                if args.purge_expired:
                    print(f"Purged expired: {purged}")
                if args.clear is not None:
                    print(f"Cleared entries: {cleared}")
            return 0

        if args.command == "tap":
            adql = (
                Path(args.query_file).read_text(encoding="utf-8")
                if args.query_file
                else args.query
            )
            tap_fmt = "csv" if args.format == "csv" else "json"
            result = run_tap_query(
                adql,
                endpoint=args.endpoint,
                fmt=tap_fmt,
                cache=cache,
                no_cache=no_cache,
                ttl=ttl,
                timeout=args.timeout,
                retries=args.retries,
                opener=opener,
                sleep_fn=sleep_fn,
            )
            if args.format == "json":
                _write_output(json.dumps(result, indent=2), args.output)
            elif args.format == "csv":
                text = result.get("raw_csv") or format_rows_csv(result["columns"], result["rows"])
                _write_output(text.rstrip("\n"), args.output)
            else:
                _write_output(format_rows_markdown(result["columns"], result["rows"]), args.output)
            return 0

        if args.command == "prior-art":
            sids = _split_csv_args(args.source_ids)
            coords = _parse_coords(args.coords)
            names = [n.strip() for n in (args.names or []) if n.strip()]
            topic = None if args.no_topic else args.topic_query
            result = scan_zenodo_prior_art(
                source_ids=sids,
                coords=coords,
                names=names,
                topic_query=topic,
                max_records=args.max_records,
                coord_radius_arcsec=args.radius_arcsec,
                scan_attachments=not args.no_attachments,
                max_file_bytes=int(args.max_file_mb * 1024 * 1024),
                cache=cache,
                no_cache=no_cache,
                ttl=ttl,
                opener=opener,
                sleep_fn=sleep_fn,
            )
            if args.format == "json":
                _write_output(json.dumps(result, indent=2), args.output)
            else:
                _write_output(format_prior_art_markdown(result), args.output)
            return 0

        if args.command == "vet":
            sids = _split_csv_args(list(args.positional_source_ids) + list(args.source_ids))
            report = vet_sources(
                sids,
                neighbor_radius_arcsec=args.neighbor_radius,
                include_neighbors=not args.skip_neighbors,
                include_simbad=not args.skip_simbad,
                include_vizier=not args.skip_vizier,
                cache=cache,
                no_cache=no_cache,
                ttl=ttl,
                opener=opener,
                sleep_fn=sleep_fn,
            )
            if args.format == "json":
                _write_output(json.dumps(report, indent=2), args.output)
            else:
                _write_output(format_vet_markdown(report), args.output)
            return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
