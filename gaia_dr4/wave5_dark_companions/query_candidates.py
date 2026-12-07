#!/usr/bin/env python3
"""
Gaia DR4 Wave 5: Systematic search for unflagged dark / compact companions
in gaiadr4.nss_two_body_orbit + gaiadr4.nss_masses + gaiadr4.gaia_source.
"""
import urllib.request
import urllib.parse
import json
import os
import math

OUTDIR = os.path.dirname(os.path.abspath(__file__))

def tap_query(adql, timeout=120):
    url = "https://gea.esac.esa.int/tap-server/tap/sync"
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": "json",
        "QUERY": adql
    }).encode("utf-8")
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    cols = [m["name"] for m in raw["metadata"]]
    rows = [dict(zip(cols, r)) for r in raw["data"]]
    return cols, rows

# Query 1: High-AMRF or High-M2 (M2 > 1.0 or AMRF > 0.65) in nss_two_body_orbit + nss_masses, d < 500 pc, NOT in bh_two_body_orbit
QUERY_1 = """
SELECT TOP 500
    n.source_id, n.solution_type, n.gof, n.significance, n.tuwe, n.astrometric_jitter,
    n.parallax, n.parallax_error, n.period, n.period_error,
    n.eccentricity, n.eccentricity_error, n.inclination, n.inclination_error,
    n.semi_major_axis, n.semi_major_axis_error,
    n.semi_amplitude_primary, n.semi_amplitude_primary_error, n.mass_function AS sb1_fm,
    n.flags AS nss_flags,
    m.m1, m.m1_lower, m.m1_upper, m.m2, m.m2_lower, m.m2_upper,
    m.fluxratio, m.fluxratio_lower, m.fluxratio_upper, m.m1_ref, m.flag AS mass_flag,
    g.ra, g.dec, g.phot_g_mean_mag, g.bp_rp,
    (g.phot_bp_mean_flux + g.phot_rp_mean_flux) / g.phot_g_mean_flux AS bp_rp_excess,
    g.ipd_frac_multi_peak, g.ipd_gof_harmonic_amplitude, g.ruwe, g.rv_assumed_sb2,
    (n.semi_major_axis / n.parallax) * POWER(m.m1, -1.0/3.0) * POWER(n.period / 365.25, -2.0/3.0) AS amrf,
    POWER(n.semi_major_axis / n.parallax, 3.0) / POWER(n.period / 365.25, 2.0) AS fm_astro,
    g.phot_g_mean_mag + 5.0 * LOG10(n.parallax / 100.0) AS abs_g_mag
FROM gaiadr4.nss_two_body_orbit AS n
JOIN gaiadr4.nss_masses AS m ON n.source_id = m.source_id
JOIN gaiadr4.gaia_source AS g ON n.source_id = g.source_id
LEFT OUTER JOIN gaiadr4.bh_two_body_orbit AS bh ON n.source_id = bh.source_id
WHERE bh.source_id IS NULL
  AND n.solution_type IN ('Orbital', 'AstroSpectroSB1')
  AND n.gof < 5.0
  AND n.significance > 20.0
  AND n.parallax > 2.0
  AND n.parallax / n.parallax_error > 15.0
  AND n.period > 50.0
  AND n.eccentricity < 0.9
  AND g.ipd_frac_multi_peak < 5
  AND m.m1 > 0.05
  AND (
      (n.semi_major_axis / n.parallax) * POWER(m.m1, -1.0/3.0) * POWER(n.period / 365.25, -2.0/3.0) > 0.65
      OR (m.m2 > 1.2 AND m.m2_lower > 1.0)
  )
ORDER BY amrf DESC
"""

# Query 2: Low-mass M/K dwarf primaries (abs_g_mag > 6.5 or m1 < 0.65) with massive dark companions (m2 > 0.55 & amrf > 0.70)
QUERY_2 = """
SELECT TOP 500
    n.source_id, n.solution_type, n.gof, n.significance, n.tuwe, n.astrometric_jitter,
    n.parallax, n.parallax_error, n.period, n.period_error,
    n.eccentricity, n.eccentricity_error, n.inclination, n.inclination_error,
    n.semi_major_axis, n.semi_major_axis_error,
    n.semi_amplitude_primary, n.semi_amplitude_primary_error, n.mass_function AS sb1_fm,
    n.flags AS nss_flags,
    m.m1, m.m1_lower, m.m1_upper, m.m2, m.m2_lower, m.m2_upper,
    m.fluxratio, m.fluxratio_lower, m.fluxratio_upper, m.m1_ref, m.flag AS mass_flag,
    g.ra, g.dec, g.phot_g_mean_mag, g.bp_rp,
    (g.phot_bp_mean_flux + g.phot_rp_mean_flux) / g.phot_g_mean_flux AS bp_rp_excess,
    g.ipd_frac_multi_peak, g.ipd_gof_harmonic_amplitude, g.ruwe, g.rv_assumed_sb2,
    (n.semi_major_axis / n.parallax) * POWER(m.m1, -1.0/3.0) * POWER(n.period / 365.25, -2.0/3.0) AS amrf,
    POWER(n.semi_major_axis / n.parallax, 3.0) / POWER(n.period / 365.25, 2.0) AS fm_astro,
    g.phot_g_mean_mag + 5.0 * LOG10(n.parallax / 100.0) AS abs_g_mag
FROM gaiadr4.nss_two_body_orbit AS n
JOIN gaiadr4.nss_masses AS m ON n.source_id = m.source_id
JOIN gaiadr4.gaia_source AS g ON n.source_id = g.source_id
LEFT OUTER JOIN gaiadr4.bh_two_body_orbit AS bh ON n.source_id = bh.source_id
WHERE bh.source_id IS NULL
  AND n.solution_type IN ('Orbital', 'AstroSpectroSB1')
  AND n.gof < 5.0
  AND n.significance > 20.0
  AND n.parallax > 2.0
  AND n.parallax / n.parallax_error > 15.0
  AND n.period > 50.0
  AND n.eccentricity < 0.9
  AND g.ipd_frac_multi_peak < 5
  AND m.m1 < 0.65 AND m.m1 > 0.05
  AND m.m2 > 0.55
  AND (n.semi_major_axis / n.parallax) * POWER(m.m1, -1.0/3.0) * POWER(n.period / 365.25, -2.0/3.0) > 0.70
ORDER BY m.m2 DESC
"""

# Query 3: High astrometric mass function (fm_astro > 0.25 Msun) WITHOUT requiring nss_masses (catches unflagged/unmodeled dark companions!)
QUERY_3 = """
SELECT TOP 500
    n.source_id, n.solution_type, n.gof, n.significance, n.tuwe, n.astrometric_jitter,
    n.parallax, n.parallax_error, n.period, n.period_error,
    n.eccentricity, n.eccentricity_error, n.inclination, n.inclination_error,
    n.semi_major_axis, n.semi_major_axis_error,
    n.semi_amplitude_primary, n.semi_amplitude_primary_error, n.mass_function AS sb1_fm,
    n.flags AS nss_flags,
    m.m1, m.m2, m.m2_lower, m.m2_upper, m.fluxratio, m.flag AS mass_flag,
    g.ra, g.dec, g.phot_g_mean_mag, g.bp_rp,
    (g.phot_bp_mean_flux + g.phot_rp_mean_flux) / g.phot_g_mean_flux AS bp_rp_excess,
    g.ipd_frac_multi_peak, g.ipd_gof_harmonic_amplitude, g.ruwe, g.rv_assumed_sb2,
    POWER(n.semi_major_axis / n.parallax, 3.0) / POWER(n.period / 365.25, 2.0) AS fm_astro,
    g.phot_g_mean_mag + 5.0 * LOG10(n.parallax / 100.0) AS abs_g_mag
FROM gaiadr4.nss_two_body_orbit AS n
JOIN gaiadr4.gaia_source AS g ON n.source_id = g.source_id
LEFT OUTER JOIN gaiadr4.nss_masses AS m ON n.source_id = m.source_id
LEFT OUTER JOIN gaiadr4.bh_two_body_orbit AS bh ON n.source_id = bh.source_id
WHERE bh.source_id IS NULL
  AND n.solution_type IN ('Orbital', 'AstroSpectroSB1')
  AND n.gof < 5.0
  AND n.significance > 20.0
  AND n.parallax > 2.0
  AND n.parallax / n.parallax_error > 15.0
  AND n.period > 50.0
  AND n.eccentricity < 0.9
  AND g.ipd_frac_multi_peak < 5
  AND POWER(n.semi_major_axis / n.parallax, 3.0) / POWER(n.period / 365.25, 2.0) > 0.25
ORDER BY fm_astro DESC
"""

for name, q in [("q1_high_amrf", QUERY_1), ("q2_lowmass_primary", QUERY_2), ("q3_high_fm_astro", QUERY_3)]:
    print(f"Running {name}...")
    try:
        cols, rows = tap_query(q)
        outpath = os.path.join(OUTDIR, f"{name}.json")
        with open(outpath, "w") as f:
            json.dump({"query": q.strip(), "count": len(rows), "rows": rows}, f, indent=2)
        print(f"  -> {len(rows)} rows saved to {outpath}")
        if rows:
            for r in rows[:5]:
                print(f"     id={r['source_id']} type={r['solution_type']} G={r['phot_g_mean_mag']:.2f} MG={r['abs_g_mag']:.2f} BP-RP={r['bp_rp']} plx={r['parallax']:.2f} P={r['period']:.1f} e={r['eccentricity']:.2f} gof={r['gof']:.2f} sig={r['significance']:.1f} m1={r.get('m1')} m2={r.get('m2')} amrf={r.get('amrf')} fm={r['fm_astro']:.3f}")
    except Exception as e:
        print(f"  -> ERROR in {name}: {e}")
