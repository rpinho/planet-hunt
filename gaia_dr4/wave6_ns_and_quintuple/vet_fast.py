#!/usr/bin/env python3
"""Ultra-fast Gaia DR4/DR3 TAP + SIMBAD sim-coo + VizieR asu-tsv vetter for the 4 clean finalists."""
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.gaia_kit.cache import SQLiteCache
from tools.gaia_kit.tap import run_tap_query

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
WORK = Path(__file__).resolve().parent

FINALISTS = {
    "A1_triple":  "6426914196162971648",
    "A1_binary":  "6426914196162971264",
    "B1_NS_77pc": "6706374111666408960",
    "B4_NS_275pc":"7785921009746688",
}


def fetch_url(url, timeout=15.0):
    req = urllib.request.Request(url, headers={"User-Agent": "gaia-kit-wave6/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", errors="replace")
    except Exception as e:
        return f"ERROR: {e}"


def simbad_cone(ra, dec, radius_arcsec=15):
    coord = urllib.parse.quote(f"{ra:.6f} {dec:+.6f}")
    url = f"https://simbad.cds.unistra.fr/simbad/sim-coo?output.format=ASCII&Coord={coord}&Radius={radius_arcsec}&Radius.unit=arcsec"
    txt = fetch_url(url)
    lines = [l for l in txt.splitlines() if l.strip() and not l.startswith("::")]
    return "\n".join(lines[:15])


def vizier_cone(cat, ra, dec, radius_arcsec=10):
    coord = urllib.parse.quote(f"{ra:.6f} {dec:+.6f}")
    url = f"https://vizier.cds.unistra.fr/viz-bin/asu-tsv?-source={urllib.parse.quote(cat)}&-c={coord}&-c.rs={radius_arcsec}&-out.max=5"
    txt = fetch_url(url)
    lines = [l for l in txt.splitlines() if l.strip() and not l.startswith("#")]
    return lines[:8]


def main():
    sids = list(FINALISTS.values())
    id_list = ",".join(sids)

    with SQLiteCache() as cache:
        gs = {str(r["source_id"]): r for r in run_tap_query(
            f"SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, "
            f"phot_g_mean_mag, phot_g_mean_flux, phot_bp_mean_flux, phot_rp_mean_flux, bp_rp, "
            f"radial_velocity, radial_velocity_error, rvs_spec_sig_to_noise, ruwe, "
            f"ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, astrometric_excess_noise "
            f"FROM gaiadr4.gaia_source WHERE source_id IN ({id_list})",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]}

        nss2 = {}
        for r in run_tap_query(
            f"SELECT source_id, solution_type, period, period_error, eccentricity, eccentricity_error, "
            f"inclination, inclination_error, significance, gof, tuwe, semi_amplitude_primary, "
            f"semi_amplitude_primary_error, mass_function, rv_n_good_obs_primary, astrometric_n_good_obs_al, "
            f"a_thiele_innes, b_thiele_innes, f_thiele_innes, g_thiele_innes, flags "
            f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({id_list})",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]:
            nss2.setdefault(str(r["source_id"]), []).append(r)

        nssm = {}
        for r in run_tap_query(
            f"SELECT source_id, solution_type, period, period_error, period2, period2_error, "
            f"eccentricity, eccentricity_error, eccentricity2, eccentricity2_error, "
            f"inclination, inclination_error, inclination2, inclination2_error, "
            f"semi_major_axis, semi_major_axis_error, semi_major_axis2, semi_major_axis2_error, "
            f"significance, gof, tuwe, astrometric_n_good_obs_al, flags "
            f"FROM gaiadr4.nss_multiple_orbits WHERE source_id IN ({id_list})",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]:
            nssm.setdefault(str(r["source_id"]), []).append(r)

        masses = {}
        for r in run_tap_query(
            f"SELECT source_id, m1, m1_lower, m1_upper, m2, m2_lower, m2_upper, "
            f"fluxratio, fluxratio_lower, fluxratio_upper, combination_method, m1_ref, flag "
            f"FROM gaiadr4.nss_masses WHERE source_id IN ({id_list})",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]:
            masses.setdefault(str(r["source_id"]), []).append(r)

        dr3_nss = {}
        for r in run_tap_query(
            f"SELECT source_id, nss_solution_type, period, eccentricity, significance "
            f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({id_list})",
            endpoint=GAIA_TAP, cache=cache, timeout=30.0
        )["rows"]:
            dr3_nss.setdefault(str(r["source_id"]), []).append(r)

        out = {}
        for label, sid in FINALISTS.items():
            g = gs[sid]
            ra, dec = g["ra"], g["dec"]
            c_exc = (g["phot_bp_mean_flux"] + g["phot_rp_mean_flux"]) / g["phot_g_mean_flux"]
            print(f"\n================ {label} ({sid}) ================")
            print(f"RA={ra:.6f}, Dec={dec:.6f}, plx={g['parallax']:.4f}±{g['parallax_error']:.4f} ({1000/g['parallax']:.2f} pc)")
            print(f"PM=({g['pmra']:.3f}, {g['pmdec']:.3f}) mas/yr, G={g['phot_g_mean_mag']:.3f}, BP-RP={g['bp_rp']:.3f}, C={c_exc:.4f}")
            print(f"RV={g['radial_velocity']}±{g['radial_velocity_error']} (RVS S/N={g['rvs_spec_sig_to_noise']}), RUWE={g['ruwe']}, IPD_mp={g['ipd_frac_multi_peak']}, IPD_amp={g['ipd_gof_harmonic_amplitude']}")
            print(f"DR3 NSS: {dr3_nss.get(sid, [])}")
            print(f"DR4 NSS2: {nss2.get(sid, [])}")
            print(f"DR4 NSSM: {nssm.get(sid, [])}")
            print(f"DR4 Masses: {masses.get(sid, [])}")

            sim = simbad_cone(ra, dec, 15)
            print(f"SIMBAD (<15\"): {sim[:300]}")
            viz = {}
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
                viz[cname] = vizier_cone(cat, ra, dec, rad)
                print(f"  {cname:8s}: {len(viz[cname])} lines | {viz[cname][-1][:120] if len(viz[cname]) > 3 else 'NONE'}")

            nbrs = run_tap_query(
                f"SELECT source_id, phot_g_mean_mag, bp_rp, parallax, pmra, pmdec, radial_velocity, "
                f"DISTANCE(ra, dec, {ra:.6f}, {dec:.6f})*3600.0 AS sep "
                f"FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.0056)) "
                f"AND source_id != {sid}",
                endpoint=GAIA_TAP, cache=cache, timeout=20.0
            )["rows"]
            print(f"  Gaia <20\" neighbors: {nbrs}")

            out[label] = {
                "source_id": sid, "gaia": g, "bp_rp_excess": c_exc,
                "dr3_nss": dr3_nss.get(sid, []), "dr4_nss2": nss2.get(sid, []),
                "dr4_nssm": nssm.get(sid, []), "dr4_masses": masses.get(sid, []),
                "simbad": sim, "vizier": viz, "gaia_neighbors_20arcsec": nbrs,
            }

    (WORK / "vet_4finalists.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nSaved {WORK / 'vet_4finalists.json'}")


if __name__ == "__main__":
    main()
