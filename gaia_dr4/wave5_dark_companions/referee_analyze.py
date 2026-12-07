import os
#!/usr/bin/env python3
"""
Clean-room orbital math, Thiele-Innes -> Campbell inversion, AMRF, M2 Monte Carlo,
RV-vs-astrometry flux ratio S, Riello C*, DR3 vs DR4 comparison, and AP/variability audit.
"""
import json
import math
import random

AU_KM = 149597870.7
DAY_S = 86400.0
YR_D = 365.25

def thiele_innes_to_campbell(A, B, F, G):
    """Exact inversion of Thiele-Innes (A, B, F, G) to Campbell (a0, i_deg, omega_deg, Omega_deg)."""
    u = 0.5 * (A*A + B*B + F*F + G*G)
    v = A*G - B*F
    disc = max(0.0, u*u - v*v)
    a0 = math.sqrt(u + math.sqrt(disc))
    # omega + Omega and omega - Omega
    wpO = math.atan2(B - F, A + G)
    wmO = math.atan2(-B - F, A - G)
    omega = 0.5 * (wpO + wmO)
    Omega = 0.5 * (wpO - wmO)
    # Convention: Omega in [0, pi) for pure astrometric (unless RV breaks degeneracy)
    # Let's compute cos(i) = v / a0^2
    cos_i = max(-1.0, min(1.0, v / (a0 * a0)))
    i_rad = math.acos(cos_i)
    return a0, math.degrees(i_rad), math.degrees(omega) % 360.0, math.degrees(Omega) % 360.0

def solve_m2(fm, m1):
    """Solve M2^3 / (M1 + M2)^2 = fm for M2 > 0 via guaranteed-convergent bisection."""
    if fm <= 0:
        return 0.0
    lo, hi = 1e-6, 100.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        val = (mid**3) / ((m1 + mid)**2)
        if val < fm:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

def riello_cstar(bp_rp, excess_factor):
    """Riello et al. (2021) corrected BP/RP excess factor C*."""
    if bp_rp is None or excess_factor is None:
        return None
    c = bp_rp
    if c < 0.5:
        poly = 1.154360 + 0.033772*c + 0.032277*c**2
    elif c < 4.0:
        poly = 1.162004 + 0.011464*c + 0.049255*c**2 - 0.005879*c**3
    else:
        poly = 1.057572 + 0.140537*c
    return excess_factor - poly

def main():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "referee_gaia_raw.json")) as f:
        data = json.load(f)

    nss_by_id = {str(r["source_id"]): r for r in data["nss_two_body_orbit"]}
    gs_by_id = {str(r["source_id"]): r for r in data["gaia_source_dr4"]}
    dr3_by_id = {str(r["source_id"]): r for r in data["gaia_source_dr3"]}
    mass_by_id = {str(r["source_id"]): r for r in data["gaiadr4.nss_masses"]}
    ap_rvs_by_id = {str(r["source_id"]): r for r in data.get("gaiadr4.ap_rvs", [])}
    ap_xp_by_id = {str(r["source_id"]): r for r in data.get("gaiadr4.ap_xp", [])}
    ap_class_by_id = {str(r["source_id"]): r for r in data.get("gaiadr4.ap_class", [])}
    ap_em_by_id = {str(r["source_id"]): r for r in data.get("gaiadr4.ap_emission", [])}
    vrot_by_id = {str(r["source_id"]): r for r in data.get("gaiadr4.vari_rotation_modulation", [])}
    vrv_by_id = {str(r["source_id"]): r for r in data.get("gaiadr4.vari_rad_vel_statistics", [])}

    for sid in ["5750619883999186176", "3120657648832037504", "5390582185849093248"]:
        print("\n" + "="*80)
        print(f"CANDIDATE: Gaia DR4 {sid}")
        print("="*80)
        n = nss_by_id[sid]
        g = gs_by_id[sid]
        g3 = dr3_by_id.get(sid, {})
        m = mass_by_id.get(sid, {})

        # 1. Thiele-Innes -> Campbell
        A, B, F, G_ti = n["a_thiele_innes"], n["b_thiele_innes"], n["f_thiele_innes"], n["g_thiele_innes"]
        print(f"Solution type: {n['solution_type']} | flags={n['flags']} (bits={[k for k in range(64) if (int(n['flags'] or 0)&(1<<k))]})")
        print(f"GOF={n['gof']:.3f} | sig={n['significance']:.2f} | jitter={n['astrometric_jitter']}±{n['astrometric_jitter_error']} mas")
        print(f"N_AL good/tot: {n.get('astrometric_n_good_obs_al')}/{n.get('astrometric_n_obs_al')} | N_RV good/tot: {n.get('rv_n_good_obs')}/{n.get('rv_n_obs')}")
        print(f"P = {n['period']:.4f} ± {n['period_error']:.4f} d | e = {n['eccentricity']:.4f} ± {n['eccentricity_error']:.4f}")
        if A is not None:
            a0_calc, i_calc, w_calc, O_calc = thiele_innes_to_campbell(A, B, F, G_ti)
            print(f"Thiele-Innes: A={A:.5f}, B={B:.5f}, F={F:.5f}, G={G_ti:.5f}")
            print(f"Campbell (recomputed from TI): a0={a0_calc:.5f} mas, i={i_calc:.2f} deg, omega={w_calc:.2f} deg, Omega={O_calc:.2f} deg")
        else:
            print("Thiele-Innes: None (Campbell elements fitted directly by AstroSpectroSB1)")
        print(f"Campbell (DR4 table columns):  a0={n.get('semi_major_axis')}±{n.get('semi_major_axis_error')} mas, i={n.get('inclination')}±{n.get('inclination_error')} deg, omega={n.get('arg_periastron')}, Omega={n.get('long_asc_node', n.get('node_angle'))}")
        print(f"RV obs cols: { {k: v for k, v in n.items() if 'rv' in k and v is not None} }")
        print(f"Parallax (NSS): {n['parallax']:.4f} ± {n['parallax_error']:.4f} mas (SNR={n['parallax']/n['parallax_error']:.1f}, d={1000/n['parallax']:.2f} pc)")
        print(f"Parallax (DR4 gaia_source): {g['parallax']} ± {g['parallax_error']} mas | RUWE={g['ruwe']}")
        print(f"Parallax (DR3 gaia_source): {g3.get('parallax')} ± {g3.get('parallax_error')} mas | RUWE_DR3={g3.get('ruwe')}")
        print(f"PM (DR4): pmra={g['pmra']}±{g['pmra_error']}, pmdec={g['pmdec']}±{g['pmdec_error']} mas/yr | l={g['l']:.3f}, b={g['b']:.3f}")
        print(f"Photometry: G={g['phot_g_mean_mag']:.4f}, BP-RP={g['bp_rp']:.4f}, M_G(NSS plx)={g['phot_g_mean_mag']+5*math.log10(n['parallax']/100):.3f}")
        bprp_ex = g.get('phot_bp_rp_excess_factor', g3.get('phot_bp_rp_excess_factor'))
        cstar = riello_cstar(g.get('bp_rp'), bprp_ex)
        print(f"Quality/Blend: ipd_multi_peak={g.get('ipd_frac_multi_peak')}, ipd_harm_amp={g.get('ipd_gof_harmonic_amplitude')}, ipd_odd_win={g.get('ipd_frac_odd_win')}, dup={g.get('duplicated_source')}")
        print(f"               bp_rp_excess(DR3/4)={bprp_ex} (Riello C*={cstar}), aen={g.get('astrometric_excess_noise')} (sig={g.get('astrometric_excess_noise_sig')})")
        print(f"               rv={g.get('radial_velocity')}±{g.get('radial_velocity_error')}, vbroad={g.get('vbroad')}±{g.get('vbroad_error')}, grvs={g.get('grvs_mag')}")

        # 2. Mass function, AMRF, M2 Monte Carlo
        plx, e_plx = n["parallax"], n["parallax_error"]
        a0, e_a0 = n["semi_major_axis"], n["semi_major_axis_error"]
        P, e_P = n["period"], n["period_error"]
        alpha0_au = a0 / plx
        fm = (alpha0_au**3) / ((P / YR_D)**2)
        print(f"\nAstrometric photocenter: alpha0 = {alpha0_au:.5f} AU | f_M = {fm:.5f} Msun")
        print(f"DR4 nss_masses: m1={m.get('m1')} [{m.get('m1_lower')}, {m.get('m1_upper')}], m2={m.get('m2')} [{m.get('m2_lower')}, {m.get('m2_upper')}], fluxratio={m.get('fluxratio')}±{m.get('fluxratio_error')}")

        # RV vs Astrometry check for AstroSpectroSB1
        if n["solution_type"] == "AstroSpectroSB1":
            K1 = n["semi_amplitude_primary"]
            e_K1 = n["semi_amplitude_primary_error"]
            ecc = n["eccentricity"]
            e_ecc = n["eccentricity_error"]
            inc_rad = math.radians(n["inclination"])
            e_inc_rad = math.radians(n["inclination_error"])
            a1_sini_au = (K1 * P * DAY_S * math.sqrt(1 - ecc**2)) / (2 * math.pi * AU_KM)
            a1_au = a1_sini_au / math.sin(inc_rad)
            # Photocenter vs primary orbit: alpha0 / a1 = (q - S) / (q * (1 + S))
            # Wait: a1 = a * M2/(M1+M2) = a * q/(1+q); alpha0 = a * (q/(1+q) - S/(1+S)) = a * (q - S)/((1+q)*(1+S))
            # So alpha0 / a1 = (q - S) / (q * (1 + S))  =>  S = q * (1 - alpha0/a1) / (1 + q * alpha0/a1)
            ratio = alpha0_au / a1_au
            # Spectroscopic mass function f_M_spec = (P * K1^3 * (1-e^2)^(3/2)) / (2*pi*G)
            G_MSUN = 1.3271244e11  # km^3 / s^2
            fm_spec = (P * DAY_S * (K1**3) * ((1 - ecc**2)**1.5)) / (2 * math.pi * G_MSUN)
            fm_spec_true = fm_spec / (math.sin(inc_rad)**3)
            print(f"\n[AstroSpectroSB1 RV-vs-Astrometry Independent Check]")
            print(f"  K1 = {K1:.4f} ± {e_K1:.4f} km/s | c_TI={n.get('c_thiele_innes')}, h_TI={n.get('h_thiele_innes')}")
            print(f"  a1*sin(i) = {a1_sini_au:.5f} AU | sin(i) = {math.sin(inc_rad):.5f} -> a1 = {a1_au:.5f} AU")
            print(f"  alpha0    = {alpha0_au:.5f} AU | alpha0 / a1 = {ratio:.5f}")
            print(f"  f_M(astro) = {fm:.5f} Msun | f_M(spec)/sin^3(i) = {fm_spec_true:.5f} Msun")
            # MC for S assuming q = 1.30/0.85 = 1.53
            q_nom = 1.30 / 0.85
            S_nom = q_nom * (1 - ratio) / (1 + q_nom * ratio)
            rng = random.Random(42)
            S_samples = []
            for _ in range(50000):
                a0_s = rng.gauss(a0, e_a0)
                plx_s = rng.gauss(plx, e_plx)
                K1_s = rng.gauss(K1, e_K1)
                P_s = rng.gauss(P, e_P)
                ec_s = max(0.0, min(0.99, rng.gauss(ecc, e_ecc)))
                inc_s = rng.gauss(inc_rad, e_inc_rad)
                if plx_s <= 0 or abs(math.sin(inc_s)) < 0.05:
                    continue
                al_s = a0_s / plx_s
                a1_s = (K1_s * P_s * DAY_S * math.sqrt(1 - ec_s**2)) / (2 * math.pi * AU_KM * abs(math.sin(inc_s)))
                r_s = al_s / a1_s
                S_samples.append(q_nom * (1 - r_s) / (1 + q_nom * r_s))
            S_samples.sort()
            S_med = S_samples[len(S_samples)//2]
            S_lo = S_samples[int(0.1587*len(S_samples))]
            S_hi = S_samples[int(0.8413*len(S_samples))]
            S_99 = S_samples[int(0.997*len(S_samples))]
            print(f"  Derived optical flux ratio S = F2/F1 = {S_nom:.4f} (MC: {S_med:.4f} [{S_lo:.4f}, {S_hi:.4f}], 3-sigma upper < {S_99:.4f})")

        # 3. Monte Carlo for M2 and AMRF across M1 priors + parallax zero-point sensitivity
        print("\n[Monte Carlo M2 & AMRF Propagation (50,000 draws)]")
        if sid == "5750619883999186176":
            m1_cases = [("ap_rvs (0.85±0.04)", 0.850, 0.040), ("nss_masses (0.815±0.05)", 0.815, 0.050), ("ap_xp (1.05±0.05)", 1.050, 0.050)]
        elif sid == "3120657648832037504":
            m1_cases = [("nss_masses (0.52±0.05)", 0.521, 0.050), ("ap_rvs (0.614±0.036)", 0.614, 0.036), ("ap_xp (0.688±0.05)", 0.688, 0.050), ("HIGH-EXT F/G test (1.00±0.10)", 1.00, 0.10)]
        else:
            m1_cases = [("GF21 H-WD (0.437±0.067)", 0.437, 0.067), ("Standard WD (0.60±0.08)", 0.600, 0.080)]

        rng = random.Random(123)
        for label, m1_mu, m1_sig in m1_cases:
            for zp_label, zp in [("nominal plx", 0.0), ("plx+0.03 mas ZP", 0.03)]:
                m2s, amrfs, fms = [], [], []
                for _ in range(30000):
                    a0_s = rng.gauss(a0, e_a0)
                    plx_s = rng.gauss(plx + zp, e_plx)
                    P_s = rng.gauss(P, e_P)
                    m1_s = max(0.15, rng.gauss(m1_mu, m1_sig))
                    if plx_s <= 0.1 or a0_s <= 0 or P_s <= 1:
                        continue
                    fm_s = ((a0_s / plx_s)**3) / ((P_s / YR_D)**2)
                    amrf_s = (a0_s / plx_s) * (m1_s**(-1.0/3.0)) * ((P_s / YR_D)**(-2.0/3.0))
                    fms.append(fm_s)
                    amrfs.append(amrf_s)
                    m2s.append(solve_m2(fm_s, m1_s))
                m2s.sort(); amrfs.sort(); fms.sort()
                n_s = len(m2s)
                print(f"  {label:30s} ({zp_label:15s}): fM={fms[n_s//2]:.4f} [{fms[int(0.1587*n_s)]:.4f},{fms[int(0.8413*n_s)]:.4f}] | A={amrfs[n_s//2]:.3f}±{(amrfs[int(0.8413*n_s)]-amrfs[int(0.1587*n_s)])/2:.3f} | M2={m2s[n_s//2]:.3f} [{m2s[int(0.1587*n_s)]:.3f},{m2s[int(0.8413*n_s)]:.3f}] (2sig_lo={m2s[int(0.0228*n_s)]:.3f})")

        # 4. AP & Variability tables
        print("\n[Astrophysical Parameters & Variability]")
        if sid in ap_rvs_by_id:
            r = ap_rvs_by_id[sid]
            keys = [k for k in r if any(w in k for w in ["teff","logg","mh","fe_h","mass","radius","lum","age","flag"]) and r[k] is not None]
            print("  ap_rvs:", {k: r[k] for k in keys[:18]})
        if sid in ap_xp_by_id:
            r = ap_xp_by_id[sid]
            keys = [k for k in r if any(w in k for w in ["teff","logg","mh","ag","ebp","dist","mass","radius","lib"]) and r[k] is not None]
            print("  ap_xp:", {k: r[k] for k in keys[:20]})
        if sid in ap_class_by_id:
            r = ap_class_by_id[sid]
            print("  ap_class:", {k: r[k] for k in ["classlabel_dsc_joint","classlabel_oa","classlabel_uca","classprob_dsc_combmod_star","classprob_dsc_combmod_binarystar","classprob_dsc_combmod_whitedwarf"] if k in r and r[k] is not None})
        if sid in ap_em_by_id:
            r = ap_em_by_id[sid]
            print("  ap_emission:", {k: v for k, v in r.items() if v is not None and k != "source_id" and not isinstance(v, list)})
        if sid in vrot_by_id:
            r = vrot_by_id[sid]
            print("  vari_rotation_modulation:", {k: v for k, v in r.items() if v is not None and k != "source_id" and not isinstance(v, list)})
        if sid in vrv_by_id:
            r = vrv_by_id[sid]
            print("  vari_rad_vel_statistics:", {k: v for k, v in r.items() if v is not None and k != "source_id"})
        if g3:
            print("  DR3 gspphot:", {k: g3.get(k) for k in ["teff_gspphot","logg_gspphot","mh_gspphot","ag_gspphot","ebpminrp_gspphot","distance_gspphot"]})
        print("  NSS non-null TI/Campbell keys:", {k: n[k] for k in n if any(w in k for w in ["thiele","semi_major","incl","periastron","node","asc"]) and n[k] is not None})

if __name__ == "__main__":
    main()
