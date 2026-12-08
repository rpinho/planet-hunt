#!/usr/bin/env python3
"""Deep physical analysis + alias Zenodo check for our 2 Wave 6 discoveries."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.gaia_kit.cache import SQLiteCache
from tools.gaia_kit.tap import run_tap_query

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
WORK = Path(__file__).resolve().parent

SIDS = "6426914196162971648,6426914196162971264,7785921009746688"


def mutual_inclination(i1_deg, om1_deg, i2_deg, om2_deg):
    i1, o1, i2, o2 = map(math.radians, (i1_deg, om1_deg, i2_deg, om2_deg))
    c = math.cos(i1) * math.cos(i2) + math.sin(i1) * math.sin(i2) * math.cos(o1 - o2)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def main():
    with SQLiteCache() as cache:
        # 1. Full orbital angles
        nssm = run_tap_query(
            "SELECT source_id, solution_type, period, period_error, period2, period2_error, "
            "eccentricity, eccentricity_error, eccentricity2, eccentricity2_error, "
            "inclination, inclination_error, inclination2, inclination2_error, "
            "pos_ascending_node, pos_ascending_node_error, pos_ascending_node2, pos_ascending_node2_error, "
            "arg_periastron, arg_periastron2, semi_major_axis, semi_major_axis_error, "
            "semi_major_axis2, semi_major_axis2_error, significance, t_periastron, t_periastron2, "
            "astrometric_n_good_obs_al, parallax, parallax_error "
            "FROM gaiadr4.nss_multiple_orbits WHERE source_id = 6426914196162971648",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]

        nss2 = run_tap_query(
            "SELECT source_id, solution_type, period, period_error, eccentricity, eccentricity_error, "
            "inclination, inclination_error, pos_ascending_node, pos_ascending_node_error, "
            "arg_periastron, semi_major_axis, semi_major_axis_error, significance, gof, tuwe, "
            "semi_amplitude_primary, semi_amplitude_primary_error, center_of_mass_velocity, "
            "center_of_mass_velocity_error, t_periastron, rv_n_good_obs_primary, astrometric_n_good_obs_al, "
            "parallax, parallax_error "
            f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({SIDS})",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]

        # 2. Check astrophysical_parameters columns
        ap_cols = [r["column_name"] for r in run_tap_query(
            "SELECT column_name FROM tap_schema.columns WHERE table_name = 'gaiadr4.astrophysical_parameters' "
            "AND (column_name LIKE 'teff_%' OR column_name LIKE 'logg_%' OR column_name LIKE 'mh_%' "
            "OR column_name LIKE 'ag_%' OR column_name LIKE 'mass_%' OR column_name LIKE 'radius_%' "
            "OR column_name LIKE 'lum_%' OR column_name LIKE 'age_%')",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]]
        want = [c for c in ["teff_gspphot", "logg_gspphot", "mh_gspphot", "ag_gspphot",
                            "teff_gspspec", "logg_gspspec", "mh_gspspec",
                            "mass_flame", "radius_flame", "lum_flame", "age_flame"] if c in ap_cols]
        ap = run_tap_query(
            f"SELECT source_id, {', '.join(want)} FROM gaiadr4.astrophysical_parameters WHERE source_id IN ({SIDS})",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"] if want else []

        # 3. Check if 7785921009746688 has any wide comoving companions within 5 arcmin!
        b4_comp = run_tap_query(
            "SELECT source_id, phot_g_mean_mag, bp_rp, parallax, parallax_error, pmra, pmdec, "
            "DISTANCE(ra, dec, 46.866399, 7.690658)*3600.0 AS sep "
            "FROM gaiadr4.gaia_source "
            "WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 46.866399, 7.690658, 0.0833)) "
            "AND source_id != 7785921009746688 AND parallax > 2.5 AND parallax < 5.0 "
            "AND SQRT(POWER(pmra - 6.271, 2) + POWER(pmdec + 6.575, 2)) < 5.0",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]

        # 4. Check if A1 (LDS 690) has any 6th comoving companion within 10 arcmin!
        a1_comp = run_tap_query(
            "SELECT source_id, phot_g_mean_mag, bp_rp, parallax, parallax_error, pmra, pmdec, radial_velocity, "
            "DISTANCE(ra, dec, 298.736494, -67.400582)*3600.0 AS sep "
            "FROM gaiadr4.gaia_source "
            "WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 298.736494, -67.400582, 0.1667)) "
            "AND source_id NOT IN (6426914196162971648, 6426914196162971264) "
            "AND parallax > 14.0 AND parallax < 20.0 "
            "AND SQRT(POWER(pmra + 38.952, 2) + POWER(pmdec - 121.478, 2)) < 15.0",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]

    print("=== NSSM (6426914196162971648) ===")
    print(json.dumps(nssm, indent=2))
    print("\n=== NSS2 ===")
    print(json.dumps(nss2, indent=2))
    print("\n=== ASTROPHYSICAL PARAMETERS ===")
    print(json.dumps(ap, indent=2))
    print("\n=== B4 wide comoving companions (<5') ===", b4_comp)
    print("=== A1 wide comoving companions (<10') ===", a1_comp)

    # Physical derivations
    print("\n================ PHYSICAL DERIVATIONS ================")
    m = nssm[0]
    phi_A = mutual_inclination(m["inclination"], m["pos_ascending_node"], m["inclination2"], m["pos_ascending_node2"])
    # Note: astrometric Omega has 180-deg ambiguity unless broken by RV!
    phi_A_alt = mutual_inclination(m["inclination"], m["pos_ascending_node"], m["inclination2"], (m["pos_ascending_node2"] + 180.0) % 360.0)
    print(f"A1_triple (6426914196162971648): i_out={m['inclination']:.2f}±{m['inclination_error']:.2f}, Om_out={m['pos_ascending_node']:.2f}±{m['pos_ascending_node_error']:.2f}")
    print(f"                                 i_in ={m['inclination2']:.2f}±{m['inclination2_error']:.2f}, Om_in ={m['pos_ascending_node2']:.2f}±{m['pos_ascending_node2_error']:.2f}")
    print(f"  3D Mutual inclination Phi(A_in, A_out) = {phi_A:.2f} deg (or {phi_A_alt:.2f} deg with 180-deg Omega flip)")

    # Mardling & Aarseth (2001) stability for A1_triple
    # Inner mass M1+M2 = 0.503 + 0.180 = 0.683 M_sun, outer M3 >= 0.115 M_sun
    P_in_yr = m["period2"] / 365.25
    P_out_yr = m["period"] / 365.25
    a_in_au = (0.683 * P_in_yr**2)**(1/3)
    a_out_au = ((0.683 + 0.115) * P_out_yr**2)**(1/3)
    q_out = 0.115 / 0.683
    e_out = m["eccentricity"]
    rp_out_over_a_in = a_out_au * (1.0 - e_out) / a_in_au
    ma01_crit = 2.8 * ((1.0 + q_out) * (1.0 + e_out) / math.sqrt(1.0 - e_out))**(2/5) * (1.0 - 0.3 * math.radians(phi_A) / math.pi)
    print(f"  a_in = {a_in_au:.3f} AU, a_out = {a_out_au:.3f} AU, P_out/P_in = {m['period']/m['period2']:.2f}")
    print(f"  R_p,out / a_in = {rp_out_over_a_in:.2f} vs Mardling & Aarseth (2001) critical ratio = {ma01_crit:.2f} -> {'STABLE' if rp_out_over_a_in > ma01_crit else 'UNSTABLE'}")

    # B4 (7785921009746688) mass function & astrometric verification
    b4 = [r for r in nss2 if str(r["source_id"]) == "7785921009746688"][0]
    P_s = b4["period"] * 86400.0
    K1_ms = b4["semi_amplitude_primary"] * 1000.0
    e = b4["eccentricity"]
    G_SI = 6.67430e-11
    Msun = 1.98847e30
    fM = (P_s * K1_ms**3 * (1.0 - e**2)**1.5) / (2.0 * math.pi * G_SI) / Msun
    sini = math.sin(math.radians(b4["inclination"]))
    # Solve M2^3 sin^3 i / (M1 + M2)^2 = fM for M1 = 1.121
    M1 = 1.1211568
    # Binary search for M2
    lo, hi = 0.1, 10.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        val = (mid**3 * sini**3) / (M1 + mid)**2
        if val < fM:
            lo = mid
        else:
            hi = mid
    M2_from_rv_i = 0.5 * (lo + hi)
    a_tot_au = ((M1 + M2_from_rv_i) * (b4["period"]/365.25)**2)**(1/3)
    a1_au = a_tot_au * M2_from_rv_i / (M1 + M2_from_rv_i)
    a1_mas = a1_au * b4["parallax"]
    a0_mas = b4["semi_major_axis"]
    print(f"\nB4_NS_275pc (7785921009746688):")
    print(f"  P = {b4['period']:.3f} ± {b4['period_error']:.3f} d, e = {e:.4f} ± {b4['eccentricity_error']:.4f}")
    print(f"  K1 = {b4['semi_amplitude_primary']:.3f} ± {b4['semi_amplitude_primary_error']:.3f} km/s, i = {b4['inclination']:.3f} ± {b4['inclination_error']:.3f} deg")
    print(f"  Spectroscopic mass function f(M) = {fM:.4f} M_sun")
    print(f"  Direct M2 from (f(M), i, M1=1.121) = {M2_from_rv_i:.4f} M_sun (Gaia nss_masses M2 = 1.3947 [1.336, 1.452] M_sun)")
    print(f"  a_tot = {a_tot_au:.3f} AU, a_1 = {a1_au:.3f} AU = {a1_mas:.3f} mas vs measured photocenter a_0 = {a0_mas:.3f} ± {b4['semi_major_axis_error']:.3f} mas")
    print(f"  Ratio a_0 / a_1 = {a0_mas / a1_mas:.4f} (1.000 = completely dark companion; implied l/(1+l) = {1.0 - a0_mas/a1_mas:.4f} if q={M2_from_rv_i/M1:.3f})")

    out = {"nssm": nssm, "nss2": nss2, "ap": ap, "b4_comp": b4_comp, "a1_comp": a1_comp}
    (WORK / "physics_details.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
