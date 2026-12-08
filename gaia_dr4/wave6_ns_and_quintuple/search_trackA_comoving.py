#!/usr/bin/env python3
"""Search for resolved comoving Gaia DR4 companions to nearby nss_multiple_orbits systems."""
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.gaia_kit.cache import SQLiteCache
from tools.gaia_kit.tap import run_tap_query

WORK = Path(__file__).resolve().parent
IN_CSV = WORK / "trackA_multi_orbits.csv"
OUT_CSV = WORK / "trackA_systems.csv"


def ang_sep_arcsec(ra1, dec1, ra2, dec2):
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    sin_d = math.sin((d2 - d1) / 2.0)
    sin_r = math.sin((r2 - r1) / 2.0)
    a = sin_d * sin_d + math.cos(d1) * math.cos(d2) * sin_r * sin_r
    return math.degrees(2.0 * math.asin(min(1.0, math.sqrt(a)))) * 3600.0


def main():
    rows = []
    seen = set()
    with IN_CSV.open() as f:
        for r in csv.DictReader(f):
            sid = r["source_id"]
            if sid in seen:
                continue
            seen.add(sid)
            pm = math.hypot(float(r["pmra"]), float(r["pmdec"]))
            if pm < 20.0:  # require significant PM to avoid field contamination
                continue
            rows.append(r)

    print(f"Loaded {len(rows)} unique nearby nss_multiple_orbits targets (PM >= 20 mas/yr)")
    targets = rows[:120]

    matches = []
    batch_size = 15
    with SQLiteCache() as cache:
        for i in range(0, len(targets), batch_size):
            batch = targets[i : i + batch_size]
            conds = [
                f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {float(t['ra']):.6f}, {float(t['dec']):.6f}, 0.03333))"
                for t in batch
            ]
            adql = (
                "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, "
                "pmdec, pmdec_error, phot_g_mean_mag, bp_rp, radial_velocity, radial_velocity_error, "
                "ruwe, ipd_frac_multi_peak "
                "FROM gaiadr4.gaia_source "
                f"WHERE ({' OR '.join(conds)}) AND parallax > 3.5"
            )
            res = run_tap_query(adql, cache=cache, timeout=60.0)
            neighbors = res["rows"]

            for t in batch:
                sid1 = str(t["source_id"])
                ra1, dec1 = float(t["ra"]), float(t["dec"])
                plx1, plxe1 = float(t["parallax"]), float(t["parallax_error"])
                pmra1, pmdec1 = float(t["pmra"]), float(t["pmdec"])
                pm1 = math.hypot(pmra1, pmdec1)

                comps = []
                for nb in neighbors:
                    sid2 = str(nb["source_id"])
                    if sid2 == sid1:
                        continue
                    if nb["parallax"] is None or nb["pmra"] is None or nb["pmdec"] is None:
                        continue
                    sep = ang_sep_arcsec(ra1, dec1, float(nb["ra"]), float(nb["dec"]))
                    if sep > 120.0:
                        continue
                    plx2 = float(nb["parallax"])
                    plxe2 = float(nb["parallax_error"] or 0.5)
                    dplx_sig = abs(plx1 - plx2) / math.hypot(plxe1, plxe2)
                    if dplx_sig > 5.0 and abs(plx1 - plx2) > 0.8:
                        continue
                    dpm = math.hypot(pmra1 - float(nb["pmra"]), pmdec1 - float(nb["pmdec"]))
                    if dpm > max(5.0, 0.12 * pm1):
                        continue
                    if dpm > 12.0:
                        continue
                    sep_au = sep * (1000.0 / plx1)
                    comps.append({
                        "id1": sid1,
                        "sol1": t["solution_type"],
                        "p1a": t["period"],
                        "p1b": t["period2"],
                        "sig1": t["significance"],
                        "plx1": f"{plx1:.3f}",
                        "dist_pc": f"{1000.0/plx1:.1f}",
                        "g1": t["phot_g_mean_mag"],
                        "bprp1": t["bp_rp"],
                        "rv1": t["radial_velocity"],
                        "id2": sid2,
                        "sep_arcsec": f"{sep:.2f}",
                        "sep_au": f"{sep_au:.0f}",
                        "plx2": f"{plx2:.3f}",
                        "dplx_sig": f"{dplx_sig:.2f}",
                        "dpm_masyr": f"{dpm:.2f}",
                        "g2": f"{float(nb['phot_g_mean_mag']):.2f}" if nb["phot_g_mean_mag"] else "",
                        "bprp2": f"{float(nb['bp_rp']):.2f}" if nb["bp_rp"] else "",
                        "rv2": f"{float(nb['radial_velocity']):.2f}" if nb["radial_velocity"] else "",
                        "nss2": "",
                        "ruwe2": f"{float(nb['ruwe']):.2f}" if nb["ruwe"] else "",
                    })
                if comps:
                    for c in comps:
                        c["n_resolved_comps"] = len(comps)
                        matches.append(c)

        # Check NSS two_body_orbit for ALL matched comoving companions
        nss_comp_ids = sorted({m["id2"] for m in matches})
        nss_map = {}
        if nss_comp_ids:
            id_list = ",".join(nss_comp_ids)
            adql2 = (
                "SELECT source_id, solution_type, period, eccentricity, significance "
                f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({id_list})"
            )
            res2 = run_tap_query(adql2, cache=cache, timeout=60.0)
            for d in res2["rows"]:
                nss_map[str(d["source_id"])] = f"{d['solution_type']}(P={d['period']:.1f}d,sig={d['significance']:.1f})"
            adql3 = (
                "SELECT source_id, solution_type, period, period2, significance "
                f"FROM gaiadr4.nss_multiple_orbits WHERE source_id IN ({id_list})"
            )
            res3 = run_tap_query(adql3, cache=cache, timeout=60.0)
            for d in res3["rows"]:
                nss_map[str(d["source_id"])] = f"MULTI:{d['solution_type']}(P={d['period']:.1f}/{d['period2']:.1f}d)"
        for m in matches:
            m["sol2"] = nss_map.get(m["id2"], "")

    matches.sort(key=lambda x: (-x["n_resolved_comps"], -(1 if x["sol2"] else 0), float(x["dist_pc"])))
    if matches:
        with OUT_CSV.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(matches[0].keys()))
            w.writeheader()
            w.writerows(matches)
    print(f"Found {len(matches)} comoving companion links across {len({m['id1'] for m in matches})} systems!")
    for m in matches[:25]:
        print(
            f"  [{m['n_resolved_comps']} comp] {m['id1']} ({m['sol1']}, P={float(m['p1a']):.1f}/{float(m['p1b']):.1f}d, d={m['dist_pc']}pc, G={float(m['g1']):.1f}) "
            f"+ {m['id2']} (sep={m['sep_arcsec']}\"={m['sep_au']}AU, dpm={m['dpm_masyr']}, G={m['g2']}, NSS2={m['nss2']} {m['sol2']})"
        )


if __name__ == "__main__":
    main()
