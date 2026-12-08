#!/usr/bin/env python3
"""Query CfA Harvard SIMBAD & VizieR mirrors + ESA Gaia DR4 astrophysical_parameters & crossmatches."""
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.gaia_kit.cache import SQLiteCache
from tools.gaia_kit.tap import run_tap_query

WORK = Path(__file__).resolve().parent
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

TARGETS = [
    ("A1_triple",  "6426914196162971648", 298.736494, -67.400582),
    ("A1_binary",  "6426914196162971264", 298.736008, -67.403872),
    ("B1_NS_77pc", "6706374111666408960", 272.037135, -48.855840),
    ("B4_NS_275pc","7785921009746688",     46.866399,   7.690658),
]


def fetch(url, timeout=15.0):
    req = urllib.request.Request(url, headers={"User-Agent": "gaia-kit-wave6/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def main():
    results = {}
    for name, sid, ra, dec in TARGETS:
        print(f"\n=== {name} ({sid}) ===", flush=True)
        entry = {"source_id": sid, "ra": ra, "dec": dec}

        # SIMBAD CfA
        q = (
            f"SELECT TOP 5 main_id, otype, nbref, sp_type "
            f"FROM basic WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.005))"
        )
        url = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync?request=doQuery&lang=adql&format=json&query=" + urllib.parse.quote(q)
        try:
            data = json.loads(fetch(url, 15.0))
            entry["simbad"] = data.get("data", [])
            print(f"  SIMBAD(CfA): {entry['simbad']}", flush=True)
        except Exception as e:
            entry["simbad_error"] = str(e)
            print(f"  SIMBAD(CfA) ERR: {e}", flush=True)

        # VizieR CfA
        coord = f"{ra:.6f} {dec:+.6f}"
        for cname, cat, rad in [
            ("WDS", "B/wds/wds", 30),
            ("MSC", "J/ApJS/235/6/comp", 30),
            ("EB21", "J/MNRAS/506/2269/catalog", 5),
            ("2MASS", "II/246/out", 5),
            ("AllWISE", "II/328/allwise", 5),
            ("GALEX", "II/335/galex_ais", 8),
            ("PS1", "II/349/ps1", 5),
            ("TIC", "IV/39/tic82", 5),
        ]:
            vurl = (
                f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"
                f"-source={urllib.parse.quote(cat)}&-c={urllib.parse.quote(coord)}&-c.rs={rad}&-out.max=3"
            )
            try:
                txt = fetch(vurl, 15.0)
                lines = [l for l in txt.splitlines() if l.strip() and not l.startswith("#")]
                entry[cname] = lines[:6]
                if len(lines) > 3:
                    print(f"  {cname:8s}: {lines[0][:90]} || {lines[3][:110]}", flush=True)
                else:
                    print(f"  {cname:8s}: NONE", flush=True)
            except Exception as e:
                entry[cname] = f"ERR: {e}"
                print(f"  {cname:8s} ERR: {e}", flush=True)

        results[name] = entry

    # Also query Gaia DR4 astrophysical_parameters & DR4 orbital nodes (pos_ascending_node!) for mutual inclination!
    sids = ",".join(t[1] for t in TARGETS)
    with SQLiteCache() as cache:
        ap = run_tap_query(
            f"SELECT source_id, teff_gspphot, logg_gspphot, mh_gspphot, ag_gspphot, ebpminrp_gspphot, "
            f"teff_gspspec, logg_gspspec, mh_gspspec, mass_flame, radius_flame, age_flame "
            f"FROM gaiadr4.astrophysical_parameters WHERE source_id IN ({sids})",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]
        print("\n=== Gaia DR4 astrophysical_parameters ===", flush=True)
        for r in ap:
            print(f"  {r}", flush=True)
        results["astrophysical_parameters"] = ap

        # Full orbital angles (inclination, pos_ascending_node, arg_periastron) for A1_triple & A1_binary
        nssm_ang = run_tap_query(
            "SELECT source_id, solution_type, period, period_error, period2, period2_error, "
            "eccentricity, eccentricity_error, eccentricity2, eccentricity2_error, "
            "inclination, inclination_error, inclination2, inclination2_error, "
            "pos_ascending_node, pos_ascending_node_error, pos_ascending_node2, pos_ascending_node2_error, "
            "arg_periastron, arg_periastron2, semi_major_axis, semi_major_axis_error, "
            "semi_major_axis2, semi_major_axis2_error, significance, t_periastron, t_periastron2 "
            "FROM gaiadr4.nss_multiple_orbits WHERE source_id = 6426914196162971648",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]
        nss2_ang = run_tap_query(
            "SELECT source_id, solution_type, period, period_error, eccentricity, eccentricity_error, "
            "inclination, inclination_error, pos_ascending_node, pos_ascending_node_error, "
            "arg_periastron, semi_major_axis, semi_major_axis_error, significance, gof, tuwe, "
            "semi_amplitude_primary, semi_amplitude_primary_error, center_of_mass_velocity, "
            "center_of_mass_velocity_error, t_periastron "
            f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({sids})",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]
        results["nssm_angles"] = nssm_ang
        results["nss2_angles"] = nss2_ang
        print("\n=== Full orbital angles ===", flush=True)
        print("  NSSM:", nssm_ang, flush=True)
        for r in nss2_ang:
            print("  NSS2:", r, flush=True)

    (WORK / "vet_cfa.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nSaved {WORK / 'vet_cfa.json'}", flush=True)


if __name__ == "__main__":
    main()
