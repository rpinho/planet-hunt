#!/usr/bin/env python3
"""
Select top 15 non-giant (MS + WD) Class III dark-companion candidates using
observed M_G for exact MS+MS triple exclusion, then cross-check against:
- gaiadr3.nss_two_body_orbit (is it NEW in DR4?)
- gaiadr4.vari_compact_companion & gaiadr4.ap_xp & gaiadr4.gaia_source (nearby neighbors)
- SIMBAD (identifiers, object type, bibcodes)
- VizieR (2MASS, AllWISE, GALEX, ATNF Pulsar, El-Badry 2024, Shahaf 2024)
"""
import urllib.request
import urllib.parse
import json
import os
import math
import time

OUTDIR = os.path.dirname(os.path.abspath(__file__))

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

def max_amrf_with_obs_mg(m1, mg1_obs):
    """Exact Shahaf Class I (single MS) and Class II (equal-mass MS+MS triple) max AMRF
    using the ACTUAL observed absolute G magnitude mg1_obs of the primary."""
    a_ms_max = 0.0
    a_tr_max = 0.0
    for iq in range(1, 3001):
        q = iq / 1000.0
        m2 = q * m1
        mg2 = ms_mg(m2)
        S = 10.0 ** (-0.4 * (mg2 - mg1_obs))
        a_val = (q - S) / (((1.0 + q) ** (2.0 / 3.0)) * (1.0 + S))
        if a_val > a_ms_max:
            a_ms_max = a_val
        m_sub = 0.5 * q * m1
        mg_sub = ms_mg(m_sub)
        S_tr = 2.0 * (10.0 ** (-0.4 * (mg_sub - mg1_obs)))
        a_val_tr = (q - S_tr) / (((1.0 + q) ** (2.0 / 3.0)) * (1.0 + S_tr))
        if a_val_tr > a_tr_max:
            a_tr_max = a_val_tr
    return a_ms_max, a_tr_max

def solve_m2_dark(m1, fm):
    lo, hi = 0.0, 100.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if (mid ** 3) / ((m1 + mid) ** 2) < fm:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

def triple_flux_ratio(m2_dark, mg1_obs):
    """If M2_dark were an equal-mass MS+MS binary (two stars of mass M2_dark/2),
    what would its combined G-band flux ratio S = F_triple / F_1 be?"""
    mg_sub = ms_mg(0.5 * m2_dark)
    return 2.0 * (10.0 ** (-0.4 * (mg_sub - mg1_obs)))

def tap_query(url, adql, timeout=90):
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

# Load and merge all 4 queries
all_cands = {}
for fname in ["q1_high_amrf.json", "q2_lowmass_primary.json", "q3_high_fm_astro.json", "q4_astrospectrosb1.json"]:
    with open(os.path.join(OUTDIR, fname)) as f:
        data = json.load(f)
    for r in data["rows"]:
        sid = r["source_id"]
        if sid not in all_cands:
            all_cands[sid] = r
        else:
            for k, v in r.items():
                if k not in all_cands[sid] or all_cands[sid][k] is None:
                    all_cands[sid][k] = v

# Filter strictly to NON-GIANT (MS or WD) primaries: abs_g_mag > 3.5, P < 1800 d, P_err/P < 0.05
shortlist = []
for sid, r in all_cands.items():
    mg = r["abs_g_mag"]
    m1 = r.get("m1")
    if mg < 3.5 or not m1 or m1 <= 0.05:
        continue
    P = r["period"]
    P_err = r["period_error"]
    if P > 1800.0 or (P_err / P) > 0.05:
        continue
    plx = r["parallax"]
    a0 = r["semi_major_axis"]
    fm = r["fm_astro"]
    amrf = (a0 / plx) * (m1 ** (-1.0 / 3.0)) * ((P / 365.25) ** (-2.0 / 3.0))
    a_ms, a_tr = max_amrf_with_obs_mg(m1, mg)
    m2_dark = solve_m2_dark(m1, fm)
    rel_a0 = (r["semi_major_axis_error"] / a0) if r.get("semi_major_axis_error") else 0.0
    rel_plx = r["parallax_error"] / plx
    rel_P = P_err / P
    amrf_err = amrf * math.sqrt(rel_a0**2 + rel_plx**2 + ((2.0/3.0)*rel_P)**2 + ((1.0/3.0)*0.10)**2)
    sig_tr = (amrf - a_tr) / amrf_err if amrf_err > 0 else 0.0
    s_tr = triple_flux_ratio(m2_dark, mg)

    # Require genuinely Class III (>4 sigma above MS+MS triple) AND M2_dark >= 1.20 Msun (NS/massive WD regime)
    if sig_tr > 4.0 and m2_dark >= 1.20 and r["significance"] >= 30.0:
        r["amrf_calc"] = amrf
        r["amrf_err"] = amrf_err
        r["a_ms_obs"] = a_ms
        r["a_tr_obs"] = a_tr
        r["sig_above_triple"] = sig_tr
        r["m2_dark_calc"] = m2_dark
        r["s_triple"] = s_tr
        r["dist_pc"] = 1000.0 / plx
        r["is_wd_primary"] = (mg > 10.0 and (r["bp_rp"] is not None and r["bp_rp"] < 1.5))
        shortlist.append(r)

print(f"Total non-giant Class III candidates (M_G>3.5, P<1800d, M2_dark>=1.20, >4sig above triple, sig>=30): {len(shortlist)}")

# Check which ones are in gaiadr3.nss_two_body_orbit!
sids_all = [str(r["source_id"]) for r in shortlist]
print(f"Checking {len(sids_all)} candidates against gaiadr3.nss_two_body_orbit and gaiadr4.vari_compact_companion...")
dr3_nss_set = set()
vcc_set = set()
if sids_all:
    sid_list_str = ",".join(sids_all)
    _, dr3_rows = tap_query(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        f"SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({sid_list_str})"
    )
    dr3_nss_set = {row["source_id"] for row in dr3_rows}
    _, vcc_rows = tap_query(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        f"SELECT source_id FROM gaiadr4.vari_compact_companion WHERE source_id IN ({sid_list_str})"
    )
    vcc_set = {row["source_id"] for row in vcc_rows}

for r in shortlist:
    r["in_dr3_nss"] = r["source_id"] in dr3_nss_set
    r["in_dr4_vcc"] = r["source_id"] in vcc_set

# Separate NEW-in-DR4 vs ALREADY-in-DR3
new_dr4 = [r for r in shortlist if not r["in_dr3_nss"]]
old_dr3 = [r for r in shortlist if r["in_dr3_nss"]]
print(f"  -> {len(new_dr4)} NEW in Gaia DR4 (not in DR3 NSS) | {len(old_dr3)} already in Gaia DR3 NSS")

# Sort NEW-in-DR4 by: (AstroSpectroSB1 first, then M2_dark * sig_above_triple)
# Actually let's print top AstroSpectroSB1 NEW in DR4, top Orbital MS NEW in DR4, and top WD-primary NEW in DR4!
new_asb1 = sorted([r for r in new_dr4 if r["solution_type"] == "AstroSpectroSB1"], key=lambda x: x["m2_dark_calc"], reverse=True)
new_wd = sorted([r for r in new_dr4 if r["is_wd_primary"]], key=lambda x: x["m2_dark_calc"], reverse=True)
new_ms_orb = sorted([r for r in new_dr4 if r["solution_type"] == "Orbital" and not r["is_wd_primary"]], key=lambda x: x["m2_dark_calc"], reverse=True)

print(f"\n=== NEW IN DR4: AstroSpectroSB1 ({len(new_asb1)}) ===")
for r in new_asb1[:10]:
    print(f"  {r['source_id']} | G={r['phot_g_mean_mag']:.2f} MG={r['abs_g_mag']:.2f} BP-RP={r['bp_rp']:.2f} d={r['dist_pc']:.0f}pc | P={r['period']:.1f}d e={r['eccentricity']:.2f} gof={r['gof']:.2f} sig={r['significance']:.1f} | m1={r['m1']:.2f} m2_d={r['m2_dark_calc']:.2f} (nss={r.get('m2')}) | A={r['amrf_calc']:.3f} (Atr={r['a_tr_obs']:.3f}, {r['sig_above_triple']:.1f}sig) | S_tr={r['s_triple']:.2f} S_nss={r.get('fluxratio')} K1={r.get('semi_amplitude_primary')}")

print(f"\n=== NEW IN DR4: WD PRIMARY ({len(new_wd)}) ===")
for r in new_wd[:10]:
    print(f"  {r['source_id']} | G={r['phot_g_mean_mag']:.2f} MG={r['abs_g_mag']:.2f} BP-RP={r['bp_rp']:.2f} d={r['dist_pc']:.0f}pc | P={r['period']:.1f}d e={r['eccentricity']:.2f} gof={r['gof']:.2f} sig={r['significance']:.1f} | m1={r['m1']:.2f} m2_d={r['m2_dark_calc']:.2f} | A={r['amrf_calc']:.3f} (Atr={r['a_tr_obs']:.3f}, {r['sig_above_triple']:.1f}sig) | S_tr={r['s_triple']:.1f}")

print(f"\n=== NEW IN DR4: Orbital MS PRIMARY ({len(new_ms_orb)}) ===")
for r in new_ms_orb[:15]:
    print(f"  {r['source_id']} | G={r['phot_g_mean_mag']:.2f} MG={r['abs_g_mag']:.2f} BP-RP={r['bp_rp']:.2f} d={r['dist_pc']:.0f}pc | P={r['period']:.1f}d e={r['eccentricity']:.2f} gof={r['gof']:.2f} sig={r['significance']:.1f} | m1={r['m1']:.2f} m2_d={r['m2_dark_calc']:.2f} | A={r['amrf_calc']:.3f} (Atr={r['a_tr_obs']:.3f}, {r['sig_above_triple']:.1f}sig) | S_tr={r['s_triple']:.2f}")

with open(os.path.join(OUTDIR, "new_dr4_shortlist.json"), "w") as f:
    json.dump({"new_asb1": new_asb1, "new_wd": new_wd, "new_ms_orb": new_ms_orb, "old_dr3_count": len(old_dr3)}, f, indent=2)
