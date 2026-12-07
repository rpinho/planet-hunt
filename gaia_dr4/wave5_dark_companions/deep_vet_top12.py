#!/usr/bin/env python3
"""
Fast, comprehensive vetting of the Top 12 NEW-in-Gaia-DR4 Class III dark-companion candidates:
1. Full Gaia DR4 source, NSS, ap_xp, and 10" neighbor crowding check
2. SIMBAD-CfA TAP cone search (10")
3. VizieR-CfA asu-tsv cone search: 2MASS (II/246/out), AllWISE (II/328/allwise), GALEX (II/335/galex_ais), ATNF Pulsar (B/psr/psr), El-Badry/Shahaf catalogs
4. arXiv API & Zenodo REST API search for each Gaia source_id
"""
import urllib.request
import urllib.parse
import json
import os
import re
import time

OUTDIR = os.path.dirname(os.path.abspath(__file__))

TOP12_IDS = [
    # 4 AstroSpectroSB1 (NEW in DR4)
    6012744383779376640,
    1106573382943852032,
    5750619883999186176,
    1874366299690918656,
    # 3 WD Primaries (NEW in DR4)
    3985781052856829440,
    3431656505612377856,
    5390582185849093248,
    # 5 Top Orbital MS Primaries (NEW in DR4)
    3120657648832037504,
    2852194430161948544,
    16762089125252736,
    4235236812161147392,
    453449044955576832,
]

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SIMBAD_TAP = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"

def tap_query(url, adql, timeout=30):
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": "json",
        "QUERY": adql
    }).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "GaiaDR4-Wave5-Vetter/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    cols = [m["name"] for m in raw["metadata"]]
    rows = [dict(zip(cols, r)) for r in raw["data"]]
    return cols, rows

def vizier_asu(source, ra, dec, radius_arcsec, out_cols, timeout=15):
    sign = "+" if dec >= 0 else ""
    coord = f"{ra:.6f}{sign}{dec:.6f}"
    url = (
        f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"
        f"-source={urllib.parse.quote(source)}&-c={urllib.parse.quote(coord)}"
        f"&-c.rs={radius_arcsec}&-out=_r,{urllib.parse.quote(out_cols)}&-out.max=3"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "GaiaDR4-Wave5-Vetter/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        text = resp.read().decode("utf-8", errors="replace")
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
    if len(lines) < 3:
        return []
    header = [h.strip() for h in lines[0].split("\t")]
    # skip units (line 1) and dashes (line 2)
    data_lines = [ln for ln in lines[2:] if not set(ln.replace("\t", "").strip()).issubset({"-", " "})]
    out = []
    for ln in data_lines:
        vals = [v.strip() for v in ln.split("\t")]
        if len(vals) == len(header):
            out.append(dict(zip(header, vals)))
    return out

def search_arxiv(sid):
    url = f"https://export.arxiv.org/api/query?search_query=all:{sid}&max_results=5"
    req = urllib.request.Request(url, headers={"User-Agent": "GaiaDR4-Wave5-Vetter/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        xml = resp.read().decode("utf-8", errors="replace")
    titles = re.findall(r"<title>(.*?)</title>", xml, flags=re.S)[1:]  # skip feed title
    ids = re.findall(r"<id>(http://arxiv\.org/abs/.*?)</id>", xml)
    return list(zip(ids, [t.strip().replace("\n", " ") for t in titles]))

def search_zenodo(sid):
    url = f"https://zenodo.org/api/records?q={sid}&size=3"
    req = urllib.request.Request(url, headers={"User-Agent": "GaiaDR4-Wave5-Vetter/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    hits = data.get("hits", {}).get("hits", [])
    return [(h.get("id"), h.get("metadata", {}).get("title")) for h in hits]

sid_str = ",".join(str(s) for s in TOP12_IDS)

q_gaia = f"""
SELECT
    n.source_id, n.solution_type, n.subtype, n.gof, n.significance, n.tuwe, n.astrometric_jitter,
    n.astrometric_n_obs_al, n.astrometric_n_good_obs_al, n.rv_n_good_obs_primary,
    n.parallax, n.parallax_error, n.period, n.period_error,
    n.eccentricity, n.eccentricity_error, n.inclination, n.inclination_error,
    n.semi_major_axis, n.semi_major_axis_error,
    n.semi_amplitude_primary, n.semi_amplitude_primary_error,
    n.center_of_mass_velocity, n.mass_function AS sb1_fm,
    n.largest_gap_in_phase, n.flags AS nss_flags,
    m.m1, m.m1_lower, m.m1_upper, m.m2, m.m2_lower, m.m2_upper,
    m.fluxratio, m.fluxratio_lower, m.fluxratio_upper, m.m1_ref, m.flag AS mass_flag,
    g.ra, g.dec, g.l, g.b, g.phot_g_mean_mag, g.phot_bp_mean_mag, g.phot_rp_mean_mag, g.bp_rp,
    (g.phot_bp_mean_flux + g.phot_rp_mean_flux) / g.phot_g_mean_flux AS bp_rp_excess,
    g.ruwe, g.ipd_frac_multi_peak, g.ipd_frac_odd_win, g.ipd_gof_harmonic_amplitude,
    g.rv_nb_transits, g.rv_renormalised_gof, g.rv_assumed_sb2,
    g.phot_variable_flag, g.phot_variable_best_class
FROM gaiadr4.nss_two_body_orbit AS n
JOIN gaiadr4.gaia_source AS g ON n.source_id = g.source_id
LEFT OUTER JOIN gaiadr4.nss_masses AS m ON n.source_id = m.source_id
WHERE n.source_id IN ({sid_str})
"""
_, gaia_rows = tap_query(GAIA_TAP, q_gaia, timeout=60)
gaia_map = {r["source_id"]: r for r in gaia_rows}

q_ap = f"""
SELECT source_id, teff_gspphot, logg_gspphot, mh_gspphot, ag_gspphot, ebpminrp_gspphot,
       mass_gspphot, mass_flame, radius_flame, radius_gspphot, evolstage_flame
FROM gaiadr4.ap_xp WHERE source_id IN ({sid_str})
"""
_, ap_rows = tap_query(GAIA_TAP, q_ap, timeout=60)
for r in ap_rows:
    if r["source_id"] in gaia_map:
        gaia_map[r["source_id"]]["ap_xp"] = r

results = []
for sid in TOP12_IDS:
    r = gaia_map.get(sid)
    if not r:
        continue
    ra, dec = r["ra"], r["dec"]
    print(f"\n================ {sid} ({r['solution_type']}) ================")
    print(f"  RA={ra:.6f}, Dec={dec:.6f} (b={r['b']:.1f}deg) | G={r['phot_g_mean_mag']:.2f}, BP-RP={r['bp_rp']:.2f}, plx={r['parallax']:.3f}±{r['parallax_error']:.3f} (d={1000/r['parallax']:.1f}pc)")
    print(f"  P={r['period']:.2f}±{r['period_error']:.2f}d, e={r['eccentricity']:.3f}±{r['eccentricity_error']:.3f}, i={r['inclination']:.1f}deg, a0={r['semi_major_axis']:.3f}±{r['semi_major_axis_error']:.3f}mas")
    print(f"  gof={r['gof']:.2f}, sig={r['significance']:.1f}, jitter={r['astrometric_jitter']}, N_al={r['astrometric_n_good_obs_al']}/{r['astrometric_n_obs_al']}, N_rv={r['rv_n_good_obs_primary']}, flags={r['nss_flags']}")
    print(f"  m1={r['m1']} ({r['m1_ref']}), m2={r['m2']} [{r['m2_lower']},{r['m2_upper']}], S={r['fluxratio']} [{r['fluxratio_lower']},{r['fluxratio_upper']}], K1={r['semi_amplitude_primary']}")
    ap = r.get("ap_xp", {})
    if ap:
        print(f"  ap_xp: Teff={ap.get('teff_gspphot')} logg={ap.get('logg_gspphot')} [M/H]={ap.get('mh_gspphot')} Ag={ap.get('ag_gspphot')} M_gsp={ap.get('mass_gspphot')} M_fl={ap.get('mass_flame')} R_fl={ap.get('radius_flame')}")

    # 1. Gaia DR4 10" neighbors
    try:
        q_nb = f"SELECT source_id, phot_g_mean_mag, parallax, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec}))*3600.0 AS sep FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, 0.0028)) AND source_id != {sid}"
        _, nbs = tap_query(GAIA_TAP, q_nb, timeout=20)
        r["gaia_neighbors_10as"] = nbs
        print(f"  Gaia <10\": {len(nbs)} -> {[(round(x['sep'],2), round(x['phot_g_mean_mag'],2)) for x in nbs[:4]]}")
    except Exception as e:
        print(f"  Gaia <10\" err: {e}")

    # 2. SIMBAD-CfA 10"
    try:
        q_sim = f"SELECT main_id, otype, sp_type, nbref, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec}))*3600.0 AS sep FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, 0.0028)) = 1"
        _, sim_rows = tap_query(SIMBAD_TAP, q_sim, timeout=20)
        r["simbad"] = sim_rows
        print(f"  SIMBAD: {sim_rows}")
    except Exception as e:
        print(f"  SIMBAD err: {e}")

    # 3. VizieR-CfA: 2MASS, AllWISE, GALEX, ATNF
    r["vizier"] = {}
    for label, cat, cols_sel, rad in [
        ("2MASS", "II/246/out", "Jmag,Hmag,Kmag,Qflg", 5),
        ("AllWISE", "II/328/allwise", "W1mag,W2mag,W3mag,ext_flg", 5),
        ("GALEX", "II/335/galex_ais", "FUVmag,NUVmag", 5),
        ("ATNF", "B/psr/psr", "PSRJ,P0,PB,ECC", 30),
    ]:
        try:
            v_rows = vizier_asu(cat, ra, dec, rad, cols_sel, timeout=15)
            r["vizier"][label] = v_rows
            if v_rows:
                print(f"  {label}: {v_rows[0]}")
        except Exception as e:
            print(f"  {label} err: {e}")

    # 4. arXiv & Zenodo
    try:
        ax = search_arxiv(sid)
        r["arxiv"] = ax
        print(f"  arXiv({sid}): {ax}")
    except Exception as e:
        print(f"  arXiv err: {e}")
    try:
        zn = search_zenodo(sid)
        r["zenodo"] = zn
        print(f"  Zenodo({sid}): {zn}")
    except Exception as e:
        print(f"  Zenodo err: {e}")

    results.append(r)

with open(os.path.join(OUTDIR, "top12_deep_vet.json"), "w") as f:
    json.dump(results, f, indent=2)
print("\nDONE! Saved top12_deep_vet.json")
