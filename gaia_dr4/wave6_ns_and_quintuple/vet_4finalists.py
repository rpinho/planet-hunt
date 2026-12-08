#!/usr/bin/env python3
"""Fast, step-logged multi-catalog vetter for the 4 clean Wave 6 finalist sources."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.gaia_kit.cache import SQLiteCache
from tools.gaia_kit.tap import run_tap_query

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SIMBAD_TAP = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"
VIZIER_TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
WORK = Path(__file__).resolve().parent

FINALISTS = {
    "A1_triple":  "6426914196162971648",
    "A1_binary":  "6426914196162971264",
    "B1_NS_77pc": "6706374111666408960",
    "B4_NS_275pc":"7785921009746688",
}


def q(adql, endpoint, cache, timeout=15.0):
    try:
        return run_tap_query(adql, endpoint=endpoint, cache=cache, timeout=timeout, retries=0)["rows"]
    except Exception as e:
        return [{"_error": str(e)}]


def main():
    sids = list(FINALISTS.values())
    id_list = ",".join(sids)

    with SQLiteCache() as cache:
        print("1. Querying Gaia DR4 gaia_source + NSS + masses + astrophysical_parameters...", flush=True)
        gs_rows = q(
            f"SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, "
            f"phot_g_mean_mag, phot_g_mean_flux, phot_bp_mean_flux, phot_rp_mean_flux, bp_rp, "
            f"radial_velocity, radial_velocity_error, rvs_spec_sig_to_noise, ruwe, "
            f"ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, astrometric_excess_noise "
            f"FROM gaiadr4.gaia_source WHERE source_id IN ({id_list})",
            GAIA_TAP, cache, 25.0,
        )
        gs_map = {str(r["source_id"]): r for r in gs_rows if "source_id" in r}
        print(f"   gaia_source rows: {len(gs_map)}", flush=True)

        nss2_rows = q(
            f"SELECT source_id, solution_type, period, period_error, eccentricity, eccentricity_error, "
            f"inclination, inclination_error, significance, gof, tuwe, semi_amplitude_primary, "
            f"semi_amplitude_primary_error, mass_function, rv_n_good_obs_primary, astrometric_n_good_obs_al, "
            f"a_thiele_innes, b_thiele_innes, f_thiele_innes, g_thiele_innes, flags "
            f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({id_list})",
            GAIA_TAP, cache, 25.0,
        )
        nss2_map = {}
        for r in nss2_rows:
            if "source_id" in r:
                nss2_map.setdefault(str(r["source_id"]), []).append(r)

        nssm_rows = q(
            f"SELECT source_id, solution_type, period, period_error, period2, period2_error, "
            f"eccentricity, eccentricity_error, eccentricity2, eccentricity2_error, "
            f"inclination, inclination_error, inclination2, inclination2_error, "
            f"semi_major_axis, semi_major_axis_error, semi_major_axis2, semi_major_axis2_error, "
            f"significance, gof, tuwe, astrometric_n_good_obs_al, flags "
            f"FROM gaiadr4.nss_multiple_orbits WHERE source_id IN ({id_list})",
            GAIA_TAP, cache, 25.0,
        )
        nssm_map = {}
        for r in nssm_rows:
            if "source_id" in r:
                nssm_map.setdefault(str(r["source_id"]), []).append(r)

        mass_rows = q(
            f"SELECT source_id, m1, m1_lower, m1_upper, m2, m2_lower, m2_upper, "
            f"fluxratio, fluxratio_lower, fluxratio_upper, combination_method, m1_ref, flag "
            f"FROM gaiadr4.nss_masses WHERE source_id IN ({id_list})",
            GAIA_TAP, cache, 25.0,
        )
        mass_map = {str(r["source_id"]): r for r in mass_rows if "source_id" in r}
        print(f"   nss2={len(nss2_rows)}, nssm={len(nssm_rows)}, masses={len(mass_rows)}", flush=True)

        # Also check DR3 NSS for comparison!
        dr3_nss = q(
            f"SELECT source_id, nss_solution_type, period, eccentricity, significance "
            f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({id_list})",
            GAIA_TAP, cache, 25.0,
        )
        dr3_map = {str(r["source_id"]): r for r in dr3_nss if "source_id" in r}
        print(f"   dr3_nss={len(dr3_map)}", flush=True)

        out = {}
        for label, sid in FINALISTS.items():
            g = gs_map.get(sid, {})
            ra, dec = g.get("ra"), g.get("dec")
            entry = {
                "label": label,
                "source_id": sid,
                "gaia": g,
                "nss_two_body": nss2_map.get(sid, []),
                "nss_multiple": nssm_map.get(sid, []),
                "nss_masses": mass_map.get(sid),
                "dr3_nss": dr3_map.get(sid),
            }
            if g.get("phot_g_mean_flux") and g.get("phot_bp_mean_flux") and g.get("phot_rp_mean_flux"):
                entry["bp_rp_excess"] = (g["phot_bp_mean_flux"] + g["phot_rp_mean_flux"]) / g["phot_g_mean_flux"]

            print(f"\n--- Vetting {label} ({sid}) RA={ra:.5f} Dec={dec:.5f} ---", flush=True)
            entry["simbad"] = q(
                f"SELECT TOP 5 main_id, otype, nbref, sp_type, DISTANCE(ra, dec, {ra:.6f}, {dec:.6f})*3600.0 AS sep "
                f"FROM basic WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.0042)) ORDER BY sep ASC",
                SIMBAD_TAP, cache, 15.0,
            )
            print(f"   SIMBAD: {entry['simbad']}", flush=True)

            entry["gaia_neighbors_20arcsec"] = q(
                f"SELECT source_id, phot_g_mean_mag, bp_rp, parallax, parallax_error, pmra, pmdec, radial_velocity, "
                f"DISTANCE(ra, dec, {ra:.6f}, {dec:.6f})*3600.0 AS sep "
                f"FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.0056)) "
                f"AND source_id != {sid}",
                GAIA_TAP, cache, 15.0,
            )
            print(f"   Gaia <20\" neighbors: {len(entry['gaia_neighbors_20arcsec'])}", flush=True)

            for vname, vquery in [
                ("wds", f'SELECT TOP 5 WDS, Comp, sep1, sep2, mag1, mag2, DISTANCE(RAJ2000, DEJ2000, {ra:.6f}, {dec:.6f})*3600.0 AS sep FROM "B/wds/wds" WHERE 1=CONTAINS(POINT(\'ICRS\', RAJ2000, DEJ2000), CIRCLE(\'ICRS\', {ra:.6f}, {dec:.6f}, 0.0083))'),
                ("msc", f'SELECT TOP 5 WDS, Comp, Ncomp, DISTANCE(RAJ2000, DEJ2000, {ra:.6f}, {dec:.6f})*3600.0 AS sep FROM "J/ApJS/235/6/comp" WHERE 1=CONTAINS(POINT(\'ICRS\', RAJ2000, DEJ2000), CIRCLE(\'ICRS\', {ra:.6f}, {dec:.6f}, 0.0083))'),
                ("twomass", f'SELECT TOP 2 _2MASS, Jmag, e_Jmag, Hmag, e_Hmag, Kmag, e_Kmag FROM "II/246/out" WHERE 1=CONTAINS(POINT(\'ICRS\', RAJ2000, DEJ2000), CIRCLE(\'ICRS\', {ra:.6f}, {dec:.6f}, 0.0014))'),
                ("allwise", f'SELECT TOP 2 AllWISE, W1mag, e_W1mag, W2mag, e_W2mag, W3mag, W4mag FROM "II/328/allwise" WHERE 1=CONTAINS(POINT(\'ICRS\', RAJ2000, DEJ2000), CIRCLE(\'ICRS\', {ra:.6f}, {dec:.6f}, 0.0014))'),
                ("galex", f'SELECT TOP 2 FUVmag, e_FUVmag, NUVmag, e_NUVmag FROM "II/335/galex_ais" WHERE 1=CONTAINS(POINT(\'ICRS\', RAJ2000, DEJ2000), CIRCLE(\'ICRS\', {ra:.6f}, {dec:.6f}, 0.0022))'),
                ("ps1", f'SELECT TOP 2 objID, gmag, rmag, imag, zmag, ymag FROM "II/349/ps1" WHERE 1=CONTAINS(POINT(\'ICRS\', RAJ2000, DEJ2000), CIRCLE(\'ICRS\', {ra:.6f}, {dec:.6f}, 0.0014))'),
            ]:
                entry[vname] = q(vquery, VIZIER_TAP, cache, 15.0)
                print(f"   {vname:8s}: {entry[vname]}", flush=True)

            out[label] = entry

    (WORK / "vet_4finalists.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nSaved {WORK / 'vet_4finalists.json'}", flush=True)


if __name__ == "__main__":
    main()
