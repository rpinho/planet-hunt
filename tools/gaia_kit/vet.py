"""Cached multi-catalog vetter for Gaia DR4 source_ids.

Queries:
  - Gaia DR4 `gaiadr4.gaia_source`
  - Gaia DR4 `gaiadr4.nss_two_body_orbit`
  - Gaia DR4 `gaiadr4.spurious_signal`
  - Gaia DR4 cone-search neighbors (<15" by default)
  - SIMBAD TAP (`basic` table cone search)
  - VizieR TAP:
      * `J/ApJ/935/L9/table1` (Bailer-Jones 2022)
      * `II/246/out` (2MASS PSC)
      * `II/328/allwise` (AllWISE)
      * `II/335/galex_ais` (GALEX AIS)
"""

from __future__ import annotations

import time
from typing import Any, Callable

from .cache import SQLiteCache
from .tap import GAIA_TAP_URL, SIMBAD_TAP_URL, VIZIER_TAP_URL, run_tap_query
from .zenodo_prior_art import angular_sep_arcsec

GAIA_SOURCE_COLS = (
    "source_id, ra, dec, parallax, parallax_error, parallax_over_error, "
    "pmra, pmdec, phot_g_mean_mag, bp_rp, ruwe, radial_velocity, radial_velocity_error, "
    "astrometric_excess_noise, astrometric_excess_noise_sig, "
    "ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, "
    "non_single_star, duplicated_source, in_qso_candidates, in_galaxy_candidates"
)

NSS_TWO_BODY_COLS = (
    "source_id, nss_solution_type, period, period_error, eccentricity, eccentricity_error, "
    "semi_amplitude_primary, semi_amplitude_primary_error, significance, goodness_of_fit"
)

VIZIER_CATALOGS: dict[str, dict[str, str]] = {
    "bailer_jones_2022": {
        "table": '"J/ApJ/935/L9/table1"',
        "ra_col": "RAJ2000",
        "dec_col": "DEJ2000",
        "select": "TOP 5 *",
        "radius_arcsec": "10.0",
    },
    "tmass": {
        "table": '"II/246/out"',
        "ra_col": "RAJ2000",
        "dec_col": "DEJ2000",
        "select": "TOP 3 RAJ2000, DEJ2000, Jmag, Hmag, Kmag, Qflg",
        "radius_arcsec": "5.0",
    },
    "allwise": {
        "table": '"II/328/allwise"',
        "ra_col": "RAJ2000",
        "dec_col": "DEJ2000",
        "select": "TOP 3 RAJ2000, DEJ2000, W1mag, W2mag, W3mag, W4mag, qph",
        "radius_arcsec": "5.0",
    },
    "galex": {
        "table": '"II/335/galex_ais"',
        "ra_col": "RAJ2000",
        "dec_col": "DEJ2000",
        "select": "TOP 3 RAJ2000, DEJ2000, FUVmag, NUVmag",
        "radius_arcsec": "5.0",
    },
}


def _validate_source_ids(source_ids: list[str | int]) -> list[int]:
    cleaned: list[int] = []
    seen: set[int] = set()
    for raw in source_ids:
        s = str(raw).strip()
        if not s:
            continue
        if not s.isdigit():
            raise ValueError(f"Invalid Gaia source_id (must be integer digits): {raw!r}")
        val = int(s)
        if val not in seen:
            seen.add(val)
            cleaned.append(val)
    if not cleaned:
        raise ValueError("At least one Gaia DR4 source_id is required.")
    return cleaned


def _safe_tap(
    adql: str,
    *,
    endpoint: str,
    namespace: str,
    cache: SQLiteCache | None,
    no_cache: bool,
    ttl: float | None,
    timeout: float,
    retries: int,
    opener: Callable[..., Any] | None,
    sleep_fn: Callable[[float], None],
) -> tuple[list[dict[str, Any]], str | None]:
    try:
        res = run_tap_query(
            adql,
            endpoint=endpoint,
            fmt="json",
            namespace=namespace,
            cache=cache,
            no_cache=no_cache,
            ttl=ttl,
            timeout=timeout,
            retries=retries,
            opener=opener,
            sleep_fn=sleep_fn,
        )
        return res["rows"], None
    except Exception as exc:  # noqa: BLE001
        return [], str(exc)


def _fetch_neighbors(
    source_id: int,
    ra: float,
    dec: float,
    target_g: float | None,
    radius_arcsec: float,
    **tap_kwargs: Any,
) -> dict[str, Any]:
    radius_deg = radius_arcsec / 3600.0
    adql = (
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, ruwe "
        "FROM gaiadr4.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.8f}, {dec:.8f}, {radius_deg:.8f})) "
        f"AND source_id != {source_id}"
    )
    rows, err = _safe_tap(adql, endpoint=GAIA_TAP_URL, namespace="tap_neighbors", **tap_kwargs)
    neighbors: list[dict[str, Any]] = []
    for r in rows:
        n_ra = r.get("ra")
        n_dec = r.get("dec")
        sep = (
            round(angular_sep_arcsec(ra, dec, float(n_ra), float(n_dec)), 3)
            if n_ra is not None and n_dec is not None
            else None
        )
        n_g = r.get("phot_g_mean_mag")
        delta_g = (
            round(float(n_g) - float(target_g), 3)
            if n_g is not None and target_g is not None
            else None
        )
        neighbors.append(
            {
                "source_id": r.get("source_id"),
                "sep_arcsec": sep,
                "phot_g_mean_mag": n_g,
                "delta_g": delta_g,
                "parallax": r.get("parallax"),
                "ruwe": r.get("ruwe"),
            }
        )
    neighbors.sort(key=lambda x: x["sep_arcsec"] if x["sep_arcsec"] is not None else 1e9)
    closest = neighbors[0]["sep_arcsec"] if neighbors else None
    brightest_dg = min(
        (n["delta_g"] for n in neighbors if n["delta_g"] is not None),
        default=None,
    )
    return {
        "radius_arcsec": radius_arcsec,
        "count": len(neighbors),
        "closest_arcsec": closest,
        "brightest_delta_g": brightest_dg,
        "rows": neighbors,
        "error": err,
    }


def _fetch_simbad(
    ra: float,
    dec: float,
    radius_arcsec: float,
    **tap_kwargs: Any,
) -> dict[str, Any]:
    radius_deg = radius_arcsec / 3600.0
    adql = (
        "SELECT TOP 5 main_id, otype, ra, dec, rvz_radvel, sp_type "
        "FROM basic "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.8f}, {dec:.8f}, {radius_deg:.8f}))"
    )
    rows, err = _safe_tap(adql, endpoint=SIMBAD_TAP_URL, namespace="simbad", **tap_kwargs)
    for r in rows:
        if r.get("ra") is not None and r.get("dec") is not None:
            r["sep_arcsec"] = round(
                angular_sep_arcsec(ra, dec, float(r["ra"]), float(r["dec"])), 3
            )
    rows.sort(key=lambda x: x.get("sep_arcsec", 1e9))
    return {"matches": rows, "error": err}


def _fetch_vizier_catalog(
    cat_key: str,
    ra: float,
    dec: float,
    **tap_kwargs: Any,
) -> dict[str, Any]:
    spec = VIZIER_CATALOGS[cat_key]
    radius_deg = float(spec["radius_arcsec"]) / 3600.0
    adql = (
        f"SELECT {spec['select']} FROM {spec['table']} "
        f"WHERE 1=CONTAINS(POINT('ICRS', {spec['ra_col']}, {spec['dec_col']}), "
        f"CIRCLE('ICRS', {ra:.8f}, {dec:.8f}, {radius_deg:.8f}))"
    )
    rows, err = _safe_tap(adql, endpoint=VIZIER_TAP_URL, namespace=f"vizier_{cat_key}", **tap_kwargs)
    for r in rows:
        r_ra = r.get(spec["ra_col"])
        r_dec = r.get(spec["dec_col"])
        if r_ra is not None and r_dec is not None:
            r["sep_arcsec"] = round(angular_sep_arcsec(ra, dec, float(r_ra), float(r_dec)), 3)
    rows.sort(key=lambda x: x.get("sep_arcsec", 1e9))
    return {"table": spec["table"].strip('"'), "matches": rows, "error": err}


def _compute_flags(entry: dict[str, Any]) -> list[str]:
    flags: list[str] = []
    gaia = entry.get("gaia_source") or {}
    if not gaia:
        return ["NOT_IN_GAIA_DR4"]

    ruwe = gaia.get("ruwe")
    if ruwe is not None and float(ruwe) > 1.4:
        flags.append("HIGH_RUWE")
    if gaia.get("duplicated_source"):
        flags.append("DUPLICATED")
    if gaia.get("in_qso_candidates") or gaia.get("in_galaxy_candidates"):
        flags.append("EXTRAGALACTIC")

    if entry.get("nss_two_body_orbit"):
        flags.append("NSS_ORBIT")
    if entry.get("spurious_signal"):
        flags.append("SPURIOUS")

    nbrs = entry.get("neighbors") or {}
    if (nbrs.get("count") or 0) >= 3:
        flags.append("CROWDED")
    closest = nbrs.get("closest_arcsec")
    if closest is not None and closest < 3.0:
        flags.append("CLOSE_NEIGHBOR")

    bj22 = (entry.get("vizier") or {}).get("bailer_jones_2022") or {}
    if bj22.get("matches"):
        flags.append("BJ22_MATCH")

    return flags


def vet_sources(
    source_ids: list[str | int],
    *,
    neighbor_radius_arcsec: float = 15.0,
    simbad_radius_arcsec: float = 5.0,
    include_neighbors: bool = True,
    include_simbad: bool = True,
    include_vizier: bool = True,
    cache: SQLiteCache | None = None,
    no_cache: bool = False,
    ttl: float | None = ...,  # type: ignore[assignment]
    timeout: float = 60.0,
    retries: int = 3,
    opener: Callable[..., Any] | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """Vet a list of Gaia DR4 `source_id`s across Gaia DR4, SIMBAD, and VizieR."""
    sids = _validate_source_ids(source_ids)
    id_csv = ", ".join(str(s) for s in sids)

    tap_kwargs: dict[str, Any] = {
        "cache": cache,
        "no_cache": no_cache,
        "ttl": ttl,
        "timeout": timeout,
        "retries": retries,
        "opener": opener,
        "sleep_fn": sleep_fn,
    }

    # 1. Batch Gaia DR4 core tables
    gaia_rows, gaia_err = _safe_tap(
        f"SELECT {GAIA_SOURCE_COLS} FROM gaiadr4.gaia_source WHERE source_id IN ({id_csv})",
        endpoint=GAIA_TAP_URL,
        namespace="tap_vet",
        **tap_kwargs,
    )
    nss_rows, nss_err = _safe_tap(
        f"SELECT {NSS_TWO_BODY_COLS} FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({id_csv})",
        endpoint=GAIA_TAP_URL,
        namespace="tap_vet",
        **tap_kwargs,
    )
    spurious_rows, spurious_err = _safe_tap(
        f"SELECT * FROM gaiadr4.spurious_signal WHERE source_id IN ({id_csv})",
        endpoint=GAIA_TAP_URL,
        namespace="tap_vet",
        **tap_kwargs,
    )

    gaia_by_id = {int(r["source_id"]): r for r in gaia_rows if r.get("source_id") is not None}
    nss_by_id: dict[int, list[dict[str, Any]]] = {}
    for r in nss_rows:
        if r.get("source_id") is not None:
            nss_by_id.setdefault(int(r["source_id"]), []).append(r)
    spurious_by_id: dict[int, list[dict[str, Any]]] = {}
    for r in spurious_rows:
        if r.get("source_id") is not None:
            spurious_by_id.setdefault(int(r["source_id"]), []).append(r)

    results: list[dict[str, Any]] = []
    for sid in sids:
        g = gaia_by_id.get(sid)
        ra = float(g["ra"]) if g and g.get("ra") is not None else None
        dec = float(g["dec"]) if g and g.get("dec") is not None else None
        gmag = float(g["phot_g_mean_mag"]) if g and g.get("phot_g_mean_mag") is not None else None

        neighbors_info: dict[str, Any] = {"count": 0, "rows": [], "error": None}
        simbad_info: dict[str, Any] = {"matches": [], "error": None}
        vizier_info: dict[str, Any] = {}

        if ra is not None and dec is not None:
            if include_neighbors:
                neighbors_info = _fetch_neighbors(
                    sid, ra, dec, gmag, neighbor_radius_arcsec, **tap_kwargs
                )
            if include_simbad:
                simbad_info = _fetch_simbad(ra, dec, simbad_radius_arcsec, **tap_kwargs)
            if include_vizier:
                for cat_key in VIZIER_CATALOGS:
                    vizier_info[cat_key] = _fetch_vizier_catalog(cat_key, ra, dec, **tap_kwargs)

        entry: dict[str, Any] = {
            "source_id": sid,
            "gaia_source": g,
            "nss_two_body_orbit": nss_by_id.get(sid, []),
            "spurious_signal": spurious_by_id.get(sid, []),
            "neighbors": neighbors_info,
            "simbad": simbad_info,
            "vizier": vizier_info,
        }
        entry["flags"] = _compute_flags(entry)
        results.append(entry)

    return {
        "source_count": len(sids),
        "table_errors": {
            "gaia_source": gaia_err,
            "nss_two_body_orbit": nss_err,
            "spurious_signal": spurious_err,
        },
        "sources": results,
    }


def _fmt_num(val: Any, fmt: str = "{:.2f}") -> str:
    if val is None:
        return "—"
    try:
        return fmt.format(float(val))
    except (TypeError, ValueError):
        return str(val)


def format_vet_markdown(report: dict[str, Any]) -> str:
    """Render a multi-catalog vetting report as a concise Markdown table."""
    lines = [
        "## Gaia DR4 Multi-Catalog Vetting Summary",
        "",
        "| source_id | G | BP-RP | plx (mas) | RUWE | NSS | Spurious | Nbrs | SIMBAD | BJ22 | 2MASS K | W1-W2 | GALEX NUV | Flags |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for src in report.get("sources", []):
        sid = src["source_id"]
        g = src.get("gaia_source") or {}
        nss_list = src.get("nss_two_body_orbit") or []
        nss_str = (
            f"{nss_list[0].get('nss_solution_type', 'yes')} (P={_fmt_num(nss_list[0].get('period'), '{:.1f}')}d)"
            if nss_list
            else "—"
        )
        spurious_str = f"yes ({len(src.get('spurious_signal') or [])})" if src.get("spurious_signal") else "—"

        nbrs = src.get("neighbors") or {}
        nbr_cnt = nbrs.get("count", 0)
        nbr_str = f"{nbr_cnt} ({_fmt_num(nbrs.get('closest_arcsec'), '{:.1f}')}\")" if nbr_cnt else "0"

        simbad_matches = (src.get("simbad") or {}).get("matches") or []
        simbad_str = (
            f"{simbad_matches[0].get('main_id', '?')} ({simbad_matches[0].get('otype', '')})"
            if simbad_matches
            else "—"
        )

        viz = src.get("vizier") or {}
        bj22_matches = (viz.get("bailer_jones_2022") or {}).get("matches") or []
        bj22_str = f"MATCH ({len(bj22_matches)})" if bj22_matches else "—"

        tmass_matches = (viz.get("tmass") or {}).get("matches") or []
        kmag_str = _fmt_num(tmass_matches[0].get("Kmag")) if tmass_matches else "—"

        wise_matches = (viz.get("allwise") or {}).get("matches") or []
        w1w2_str = "—"
        if wise_matches:
            w1 = wise_matches[0].get("W1mag")
            w2 = wise_matches[0].get("W2mag")
            if w1 is not None and w2 is not None:
                w1w2_str = _fmt_num(float(w1) - float(w2))

        galex_matches = (viz.get("galex") or {}).get("matches") or []
        nuv_str = _fmt_num(galex_matches[0].get("NUVmag")) if galex_matches else "—"

        flags_str = ", ".join(src.get("flags") or []) or "CLEAN"
        lines.append(
            f"| `{sid}` | {_fmt_num(g.get('phot_g_mean_mag'))} | {_fmt_num(g.get('bp_rp'))} "
            f"| {_fmt_num(g.get('parallax'))} | {_fmt_num(g.get('ruwe'))} | {nss_str} "
            f"| {spurious_str} | {nbr_str} | {simbad_str} | {bj22_str} | {kmag_str} "
            f"| {w1w2_str} | {nuv_str} | {flags_str} |"
        )

    errs = {k: v for k, v in (report.get("table_errors") or {}).items() if v}
    if errs:
        lines.append("")
        lines.append("_Table notes:_ " + "; ".join(f"`{k}`: {v}" for k, v in errs.items()))
    return "\n".join(lines)
