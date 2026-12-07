#!/usr/bin/env python3
"""
Fetch AstroSpectroSB1 high-AMRF / high-M2 candidates and run comprehensive
AMRF, Shahaf Class III (triple exclusion), C* photometric excess, and CMD vetting
across all 4 queries.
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

QUERY_4 = """
SELECT TOP 500
    n.source_id, n.solution_type, n.gof, n.significance, n.tuwe, n.astrometric_jitter,
    n.astrometric_n_good_obs_al, n.rv_n_good_obs_primary,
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
  AND n.solution_type = 'AstroSpectroSB1'
  AND n.gof < 5.0
  AND n.significance > 20.0
  AND n.parallax > 2.0
  AND n.parallax / n.parallax_error > 15.0
  AND n.period > 50.0
  AND n.eccentricity < 0.9
  AND g.ipd_frac_multi_peak < 5
  AND m.m1 > 0.05
  AND (
      (n.semi_major_axis / n.parallax) * POWER(m.m1, -1.0/3.0) * POWER(n.period / 365.25, -2.0/3.0) > 0.55
      OR (m.m2 > 1.0 AND m.m2_lower > 0.9)
  )
ORDER BY amrf DESC
"""

print("Running q4_astrospectrosb1...")
cols, rows4 = tap_query(QUERY_4)
with open(os.path.join(OUTDIR, "q4_astrospectrosb1.json"), "w") as f:
    json.dump({"query": QUERY_4.strip(), "count": len(rows4), "rows": rows4}, f, indent=2)
print(f"  -> {len(rows4)} rows saved.")

# Riello et al. 2021 C* corrected BP/RP excess factor
def riello_c_star(bp_rp, excess):
    if bp_rp is None or excess is None:
        return None
    if bp_rp < 0.5:
        poly = 1.154360 + 0.033772 * bp_rp + 0.032277 * (bp_rp ** 2)
    elif bp_rp < 4.0:
        poly = 1.162004 + 0.011464 * bp_rp + 0.049255 * (bp_rp ** 2) - 0.005879 * (bp_rp ** 3)
    else:
        poly = 1.057572 + 0.140537 * bp_rp
    return excess - poly

# Pecaut & Mamajek (2013) empirical MS Mass -> M_G table (approximate)
MS_GRID = [
    (0.08, 16.5), (0.10, 14.5), (0.15, 12.6), (0.20, 11.6), (0.30, 10.5),
    (0.40, 9.6), (0.50, 8.7), (0.60, 7.8), (0.70, 6.9), (0.80, 6.0),
    (0.90, 5.2), (1.00, 4.65), (1.10, 4.1), (1.20, 3.6), (1.40, 2.8),
    (1.60, 2.2), (2.00, 1.3), (2.50, 0.5)
]

def ms_mg(mass):
    if mass <= MS_GRID[0][0]:
        return MS_GRID[0][1]
    if mass >= MS_GRID[-1][0]:
        return MS_GRID[-1][1]
    for i in range(len(MS_GRID) - 1):
        m0, g0 = MS_GRID[i]
        m1, g1 = MS_GRID[i + 1]
        if m0 <= mass <= m1:
            t = (mass - m0) / (m1 - m0)
            return g0 + t * (g1 - g0)
    return 4.65

def max_amrf_ms_and_triple(m1):
    """Compute Shahaf et al. (2019) A_MS(m1) and A_triple(m1) in Gaia G-band."""
    mg1 = ms_mg(m1)
    a_ms_max = 0.0
    a_tr_max = 0.0
    # Single MS companion: 0 < q <= 1
    for iq in range(1, 1001):
        q = iq / 1000.0
        m2 = q * m1
        mg2 = ms_mg(m2)
        S = 10.0 ** (-0.4 * (mg2 - mg1))
        a_val = (q - S) / (((1.0 + q) ** (2.0 / 3.0)) * (1.0 + S))
        if a_val > a_ms_max:
            a_ms_max = a_val
    # Hierarchical triple: equal-mass MS+MS binary of total mass M2 = q * M1 (each star M2/2 <= M1 -> q <= 2)
    for iq in range(1, 2001):
        q = iq / 1000.0
        m_sub = 0.5 * q * m1
        mg_sub = ms_mg(m_sub)
        S_tr = 2.0 * (10.0 ** (-0.4 * (mg_sub - mg1)))
        a_val = (q - S_tr) / (((1.0 + q) ** (2.0 / 3.0)) * (1.0 + S_tr))
        if a_val > a_tr_max:
            a_tr_max = a_val
    return a_ms_max, a_tr_max

def solve_m2_dark(m1, fm):
    """Solve M2^3 / (M1 + M2)^2 = fm for M2 > 0 via Newton/bisection."""
    lo, hi = 0.0, 100.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        val = (mid ** 3) / ((m1 + mid) ** 2)
        if val < fm:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

# Merge all candidates by source_id
all_cands = {}
for fname in ["q1_high_amrf.json", "q2_lowmass_primary.json", "q3_high_fm_astro.json", "q4_astrospectrosb1.json"]:
    with open(os.path.join(OUTDIR, fname)) as f:
        data = json.load(f)
    for r in data["rows"]:
        sid = r["source_id"]
        if sid not in all_cands:
            all_cands[sid] = r
            all_cands[sid]["_sources"] = [fname]
        else:
            all_cands[sid]["_sources"].append(fname)
            # fill in any missing fields
            for k, v in r.items():
                if k not in all_cands[sid] or all_cands[sid][k] is None:
                    all_cands[sid][k] = v

print(f"\nTotal unique candidates across all 4 queries: {len(all_cands)}")

# Compute derived physics metrics & filter for clean, high-confidence Class III candidates
vetted = []
for sid, r in all_cands.items():
    m1 = r.get("m1")
    fm = r["fm_astro"]
    plx = r["parallax"]
    plx_err = r["parallax_error"]
    a0 = r["semi_major_axis"]
    a0_err = r["semi_major_axis_error"]
    P = r["period"]
    P_err = r["period_error"]
    
    # Recompute AMRF if m1 is available
    if m1 and m1 > 0:
        amrf = (a0 / plx) * (m1 ** (-1.0 / 3.0)) * ((P / 365.25) ** (-2.0 / 3.0))
        a_ms, a_tr = max_amrf_ms_and_triple(m1)
        m2_dark = solve_m2_dark(m1, fm)
        # Approximate fractional error on AMRF (assuming 10% error on M1)
        rel_a0 = (a0_err / a0) if (a0_err and a0) else 0.0
        rel_plx = (plx_err / plx) if (plx_err and plx) else 0.0
        rel_P = (P_err / P) if (P_err and P) else 0.0
        rel_amrf = math.sqrt(rel_a0**2 + rel_plx**2 + ((2.0/3.0)*rel_P)**2 + ((1.0/3.0)*0.10)**2)
        amrf_err = amrf * rel_amrf
        sigma_above_triple = (amrf - a_tr) / amrf_err if amrf_err > 0 else 0.0
    else:
        amrf = None
        a_ms, a_tr = None, None
        m2_dark = None
        amrf_err = None
        sigma_above_triple = -99.0

    c_star = riello_c_star(r.get("bp_rp"), r.get("bp_rp_excess"))
    r["amrf_calc"] = amrf
    r["amrf_err"] = amrf_err
    r["a_ms_max"] = a_ms
    r["a_tr_max"] = a_tr
    r["sigma_above_triple"] = sigma_above_triple
    r["m2_dark_calc"] = m2_dark
    r["c_star"] = c_star
    r["dist_pc"] = 1000.0 / plx
    vetted.append(r)

# Print top AstroSpectroSB1 candidates!
asb1 = [r for r in vetted if r["solution_type"] == "AstroSpectroSB1"]
asb1.sort(key=lambda x: (x["amrf_calc"] or 0), reverse=True)
print(f"\n=== TOP 15 AstroSpectroSB1 CANDIDATES (out of {len(asb1)}) ===")
for r in asb1[:15]:
    print(f"  {r['source_id']} | G={r['phot_g_mean_mag']:.2f} MG={r['abs_g_mag']:.2f} BP-RP={r['bp_rp']:.2f} d={r['dist_pc']:.0f}pc | P={r['period']:.1f}±{r['period_error']:.1f}d e={r['eccentricity']:.2f} gof={r['gof']:.2f} sig={r['significance']:.1f} | m1={r['m1']:.2f} m2_nss={r.get('m2')} m2_dark={r['m2_dark_calc']:.2f} | A={r['amrf_calc']:.3f}±{r['amrf_err']:.3f} (Atr={r['a_tr_max']:.3f}, {r['sigma_above_triple']:.1f}sig) | C*={r['c_star']:.3f} S={r.get('fluxratio')} K1={r.get('semi_amplitude_primary'):.1f}")

# Print top Class III Orbital candidates with P < 1800 d (well-covered by DR4 66-month baseline!), clean C*, high significance, M2_dark > 1.0 Msun!
clean_c3 = [
    r for r in vetted
    if r["amrf_calc"] is not None
    and r["sigma_above_triple"] > 3.0
    and r["period"] < 1800.0
    and (r["period_error"] / r["period"]) < 0.05
    and (r["c_star"] is None or abs(r["c_star"]) < 0.10)
    and r["m2_dark_calc"] > 1.0
    and r["significance"] > 30.0
]
clean_c3.sort(key=lambda x: (x["m2_dark_calc"], x["sigma_above_triple"]), reverse=True)
print(f"\n=== TOP 20 CLEAN CLASS III (P < 1800d, |C*|<0.10, >3sig above triple, M2_dark > 1.0 Msun, sig > 30) (out of {len(clean_c3)}) ===")
for r in clean_c3[:20]:
    print(f"  {r['source_id']} ({r['solution_type'][:5]}) | G={r['phot_g_mean_mag']:.2f} MG={r['abs_g_mag']:.2f} BP-RP={r['bp_rp']:.2f} d={r['dist_pc']:.0f}pc | P={r['period']:.1f}±{r['period_error']:.1f}d e={r['eccentricity']:.2f} gof={r['gof']:.2f} sig={r['significance']:.1f} | m1={r['m1']:.2f} m2_dark={r['m2_dark_calc']:.2f} | A={r['amrf_calc']:.3f}±{r['amrf_err']:.3f} (Atr={r['a_tr_max']:.3f}, {r['sigma_above_triple']:.1f}sig) | C*={r['c_star']:.3f} fm={r['fm_astro']:.3f} flag={r.get('mass_flag')}")

# Also check WD primaries (abs_g_mag > 10 and bp_rp < 1.5)!
wd_prim = [r for r in vetted if r["abs_g_mag"] > 10.0 and r["bp_rp"] is not None and r["bp_rp"] < 1.5]
wd_prim.sort(key=lambda x: x["fm_astro"], reverse=True)
print(f"\n=== WHITE DWARF PRIMARY CANDIDATES ({len(wd_prim)}) ===")
for r in wd_prim[:10]:
    print(f"  {r['source_id']} ({r['solution_type']}) | G={r['phot_g_mean_mag']:.2f} MG={r['abs_g_mag']:.2f} BP-RP={r['bp_rp']:.2f} d={r['dist_pc']:.0f}pc | P={r['period']:.1f}±{r['period_error']:.1f}d e={r['eccentricity']:.2f} gof={r['gof']:.2f} sig={r['significance']:.1f} | m1={r.get('m1')} m2_dark={r.get('m2_dark_calc')} | fm={r['fm_astro']:.3f} C*={r['c_star']}")
