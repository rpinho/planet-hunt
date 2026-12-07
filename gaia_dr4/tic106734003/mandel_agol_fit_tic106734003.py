#!/usr/bin/env python3
"""
Transit-masked detrending and cadence-supersampled quadratic limb-darkened
Mandel & Agol (2002) fit for TIC 106734003 / Gaia DR4 5392615977420910336
(Gaia-TROI-01147) across TESS QLP Sectors 9, 10, 36, 63, 90, 99, and 100.

Usage:
    python3 mandel_agol_fit_tic106734003.py \
        --fits-dir ./qlp_fits \
        --out-dir ./output

Input FITS files should be the MAST HLSP QLP light curves for TIC 106734003
named `s<sector>.fits` (e.g., `s009.fits`, `s010.fits`, `s036.fits`,
`s063.fits`, `s090.fits`, `s099.fits`, `s100.fits`) or standard MAST QLP
filenames matching `*0106734003*.fits`.
"""

import argparse
import json
import math
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits
from scipy.optimize import least_squares

# Initial ephemeris from multi-sector QLP + Gaia DR4 alignment
P_INIT = 8.1434360
T0_INIT = 3758.74948
MASK_HW_DAYS = 0.18  # +-4.32 hr mask around transit center (T14 ~ 4.5 hr)

# Exact quadratic limb-darkened transit model (Mandel & Agol 2002) via 64-pt
# Gauss-Legendre radial quadrature (accurate to <1e-7 relative flux)
GL_X, GL_W = np.polynomial.legendre.leggauss(64)


def quad_ld_flux(z, k, u1, u2):
    """Exact relative flux for radius ratio k = Rp/R* at projected separation z."""
    z = np.asarray(z, dtype=float)
    flux = np.ones_like(z)
    occ = z < (1.0 + k)
    if not np.any(occ):
        return flux
    zo = z[occ]
    f_tot = math.pi * (1.0 - u1 / 3.0 - u2 / 6.0)

    r_min = np.maximum(0.0, zo - k)
    r_max = np.minimum(1.0, zo + k)
    half_span = 0.5 * (r_max - r_min)[:, None]
    mid = 0.5 * (r_max + r_min)[:, None]
    r = mid + half_span * GL_X[None, :]
    w = half_span * GL_W[None, :]

    mu = np.sqrt(np.maximum(0.0, 1.0 - r * r))
    i_r = 1.0 - u1 * (1.0 - mu) - u2 * (1.0 - mu) ** 2

    z_col = zo[:, None]
    full = (r + z_col) <= k
    denom = np.maximum(2.0 * r * z_col, 1e-15)
    cos_th = np.clip((r * r + z_col * z_col - k * k) / denom, -1.0, 1.0)
    arc = np.where(full, 2.0 * math.pi, 2.0 * np.arccos(cos_th))

    blocked = np.sum(w * r * arc * i_r, axis=1)
    flux[occ] = 1.0 - blocked / f_tot
    return flux


def transit_model_supersampled(t, dt_exp, P, T0, k, a_rs, b, u1, u2, n_sub=5):
    """Cadence-supersampled circular-orbit quadratic limb-darkened transit model."""
    if n_sub <= 1:
        offs = np.array([0.0])
    else:
        offs = (np.arange(n_sub) + 0.5) / n_sub - 0.5
    t_sub = t[:, None] + dt_exp[:, None] * offs[None, :]
    phase = ((t_sub - T0) / P + 0.5) % 1.0 - 0.5
    cos_i = b / a_rs
    phi_rad = 2.0 * math.pi * phase
    z = a_rs * np.sqrt(np.sin(phi_rad) ** 2 + (cos_i * np.cos(phi_rad)) ** 2)
    z = np.where(np.cos(phi_rad) > 0, z, 10.0)
    f_sub = quad_ld_flux(z.ravel(), k, u1, u2).reshape(t_sub.shape)
    return np.mean(f_sub, axis=1)


def calc_durations(P, k, a_rs, b):
    """Exact circular-orbit T14 (hr), T23 (hr), and transit stellar density (g/cm^3)."""
    cos_i = b / a_rs
    sin_i = math.sqrt(max(0.0, 1.0 - cos_i ** 2))
    arg14 = math.sqrt(max(0.0, (1.0 + k) ** 2 - b ** 2)) / (a_rs * sin_i)
    arg23 = math.sqrt(max(0.0, (1.0 - k) ** 2 - b ** 2)) / (a_rs * sin_i)
    t14 = (P / math.pi) * math.asin(min(1.0, arg14)) * 24.0
    t23 = (P / math.pi) * math.asin(min(1.0, arg23)) * 24.0
    g_cgs = 6.67430e-8
    rho_tr = (3.0 * math.pi / (g_cgs * (P * 86400.0) ** 2)) * (a_rs ** 3)
    return t14, t23, rho_tr


def bin_lc(x_hr, y_ppt, err_ppt, edges):
    """Inverse-variance weighted binning."""
    bx, by, be = [], [], []
    for a, b_e in zip(edges[:-1], edges[1:]):
        m = (x_hr >= a) & (x_hr < b_e)
        if np.sum(m) >= 3:
            w = 1.0 / (err_ppt[m] ** 2)
            bx.append(0.5 * (a + b_e))
            by.append(np.sum(w * y_ppt[m]) / np.sum(w))
            be.append(1.0 / math.sqrt(np.sum(w)))
    return np.array(bx), np.array(by), np.array(be)


def infer_sector(fp: Path, hdr) -> int:
    if "SECTOR" in hdr:
        return int(hdr["SECTOR"])
    m = re.search(r"s0*(\d+)", fp.stem, re.IGNORECASE)
    if m:
        return int(m.group(1))
    raise ValueError(f"Could not determine TESS sector for {fp.name}")


def main():
    parser = argparse.ArgumentParser(description="Mandel-Agol fit for TIC 106734003")
    parser.add_argument("--fits-dir", type=Path, required=True, help="Directory with QLP FITS files")
    parser.add_argument("--out-dir", type=Path, default=Path("."), help="Output directory for JSON and PNG")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    fits_files = sorted(args.fits_dir.glob("*.fits"))
    if not fits_files:
        raise SystemExit(f"No .fits files found in {args.fits_dir}")

    # 1. Load QLP SAP_FLUX across all sectors and apply transit-masked detrending
    all_t, all_f, all_e, all_dt, all_sec = [], [], [], [], []
    per_sector_stats = []

    for fp in fits_files:
        with fits.open(fp, memmap=False) as hdul:
            sec = infer_sector(fp, hdul[0].header)
            d = hdul[1].data
            t = np.asarray(d["TIME"], dtype=float)
            f = np.asarray(d["SAP_FLUX"], dtype=float)
            q = np.asarray(d["QUALITY"], dtype=int)
        m = np.isfinite(t) & np.isfinite(f) & (f > 0) & (q == 0)
        t, f = t[m], f[m]
        idx = np.argsort(t)
        t, f = t[idx], f[idx]

        dt_med = float(np.median(np.diff(t)))
        gaps = np.where(np.diff(t) > 0.4)[0] + 1
        segs = np.split(np.arange(len(t)), gaps)

        f_det = np.full_like(f, np.nan)
        e_det = np.full_like(f, np.nan)

        for seg in segs:
            if len(seg) < 20:
                continue
            ts = t[seg]
            fs = f[seg] / np.nanmedian(f[seg])
            ph_d = (((ts - T0_INIT) / P_INIT + 0.5) % 1.0 - 0.5) * P_INIT
            in_tr = np.abs(ph_d) <= MASK_HW_DAYS
            oot = ~in_tr
            if np.sum(oot) < 15:
                continue

            oot_t = ts[oot]
            oot_f = fs[oot]
            med_global = np.nanmedian(oot_f)
            mad_global = 1.4826 * np.nanmedian(np.abs(oot_f - med_global))
            good_oot = np.abs(oot_f - med_global) < 6.0 * max(mad_global, 1e-4)
            oot_t = oot_t[good_oot]
            oot_f = oot_f[good_oot]

            base = np.empty_like(ts)
            win = 1.25  # 2.5-day full window (>> T14 = 0.19 d)
            for j, tj in enumerate(ts):
                loc = np.abs(oot_t - tj) <= win
                if np.sum(loc) >= 10:
                    dt_loc = oot_t[loc] - tj
                    y_loc = oot_f[loc]
                    w_loc = (1.0 - (np.abs(dt_loc) / win) ** 3) ** 3
                    X = np.column_stack([np.ones_like(dt_loc), dt_loc, dt_loc ** 2])
                    WX = X * w_loc[:, None]
                    try:
                        c = np.linalg.solve(X.T @ WX + 1e-9 * np.eye(3), WX.T @ y_loc)
                        base[j] = c[0]
                    except np.linalg.LinAlgError:
                        base[j] = np.median(y_loc)
                elif np.sum(loc) >= 3:
                    base[j] = np.median(oot_f[loc])
                else:
                    base[j] = np.nan

            norm = fs / base
            oot_norm = norm[oot & np.isfinite(norm)]
            sig = 1.4826 * float(np.nanmedian(np.abs(oot_norm - 1.0)))
            bad = oot & (np.abs(norm - 1.0) > 6.0 * sig)
            norm[bad] = np.nan
            f_det[seg] = norm
            e_det[seg] = sig

        ok = np.isfinite(f_det) & np.isfinite(e_det) & (e_det > 0)
        all_t.append(t[ok])
        all_f.append(f_det[ok])
        all_e.append(e_det[ok])
        all_dt.append(np.full(np.sum(ok), dt_med))
        all_sec.append(np.full(np.sum(ok), sec, dtype=int))
        per_sector_stats.append({
            "sector": sec,
            "n_pts": int(np.sum(ok)),
            "dt_s": round(dt_med * 86400, 1),
            "oot_rms_ppm": round(float(np.nanmedian(e_det[ok])) * 1e6, 1),
        })
        print(f"S{sec:03d}: {np.sum(ok):5d} pts, cadence={dt_med*86400:6.1f}s, OOT_RMS={np.nanmedian(e_det[ok])*1e6:6.1f} ppm")

    t = np.concatenate(all_t)
    f = np.concatenate(all_f)
    e = np.concatenate(all_e)
    dt = np.concatenate(all_dt)

    # 2. Fit quadratic limb-darkened Mandel-Agol model (+-0.5 d window)
    ph_d0 = (((t - T0_INIT) / P_INIT + 0.5) % 1.0 - 0.5) * P_INIT
    fit_m = np.abs(ph_d0) <= 0.5
    tf, ff, ef, dtf = t[fit_m], f[fit_m], e[fit_m], dt[fit_m]

    # Claret (2017) TESS-band quadratic LD for Teff=5968 K, logg=4.31, [M/H]=+0.06
    u1_fix, u2_fix = 0.28, 0.29

    def resid_ma(params):
        P, T0, k, a_rs, b, base = params
        mod = base * transit_model_supersampled(tf, dtf, P, T0, k, a_rs, b, u1_fix, u2_fix, n_sub=5)
        return (ff - mod) / ef

    p0 = [P_INIT, T0_INIT, 0.078, 14.5, 0.35, 1.0]
    bounds = (
        [P_INIT - 0.002, T0_INIT - 0.05, 0.03, 5.0, 0.0, 0.998],
        [P_INIT + 0.002, T0_INIT + 0.05, 0.20, 30.0, 0.95, 1.002],
    )

    res = least_squares(resid_ma, p0, bounds=bounds, xtol=1e-10, ftol=1e-10)
    P_f, T0_f, k_f, ars_f, b_f, base_f = res.x
    chi2 = float(np.sum(res.fun ** 2))
    dof = len(tf) - len(res.x)
    red_chi2 = chi2 / dof

    J = res.jac
    cov = np.linalg.pinv(J.T @ J) * red_chi2
    perr = np.sqrt(np.diag(cov))

    # Density-prior check (a/R* = 14.70 +/- 0.65)
    def resid_ma_prior(params):
        P, T0, k, a_rs, b, base = params
        mod = base * transit_model_supersampled(tf, dtf, P, T0, k, a_rs, b, u1_fix, u2_fix, n_sub=5)
        r_data = (ff - mod) / ef
        r_prior = np.array([(a_rs - 14.70) / 0.65])
        return np.concatenate([r_data, r_prior])

    res_pr = least_squares(resid_ma_prior, res.x, bounds=bounds, xtol=1e-10, ftol=1e-10)
    _, _, k_p, ars_p, b_p, _ = res_pr.x
    J_p = res_pr.jac
    red_chi2_p = float(np.sum(res_pr.fun ** 2)) / (len(tf) + 1 - len(res_pr.x))
    cov_p = np.linalg.pinv(J_p.T @ J_p) * red_chi2_p
    perr_p = np.sqrt(np.diag(cov_p))

    # Limb-darkening systematic sensitivity (u1, u2 +/- 0.05)
    ld_k_vals = []
    for du1, du2 in [(-0.05, 0.0), (0.05, 0.0), (0.0, -0.05), (0.0, 0.05)]:
        def r_ld(params):
            P, T0, k, a_rs, b, base = params
            mod = base * transit_model_supersampled(tf, dtf, P, T0, k, a_rs, b, u1_fix + du1, u2_fix + du2, n_sub=5)
            return (ff - mod) / ef
        rl = least_squares(r_ld, res.x, bounds=bounds)
        ld_k_vals.append(rl.x[2])
    ld_k_sys = float(np.max(np.abs(np.array(ld_k_vals) - k_f)))

    t14_f, t23_f, rho_f = calc_durations(P_f, k_f, ars_f, b_f)
    rng = np.random.default_rng(42)
    draws = rng.multivariate_normal(res.x, cov, size=2000)
    t14_d, t23_d, rho_d = [], [], []
    for d_p in draws:
        if d_p[2] > 0 and d_p[3] > 2 and 0 <= d_p[4] < 0.98:
            a1, a2, a3 = calc_durations(d_p[0], d_p[2], d_p[3], d_p[4])
            t14_d.append(a1)
            t23_d.append(a2)
            rho_d.append(a3)
    t14_err = float(np.std(t14_d))
    t23_err = float(np.std(t23_d))
    rho_err = float(np.std(rho_d))

    # Dilution correction (TIC v8.2 contratio = 0.03665)
    contratio = 0.03665
    k_err_tot = math.hypot(perr[2], ld_k_sys)
    k_corr = k_f * math.sqrt(1.0 + contratio)
    k_corr_err = k_err_tot * math.sqrt(1.0 + contratio)
    dep_obs_ppm = (k_f ** 2) * 1e6
    dep_obs_err_ppm = 2.0 * k_f * k_err_tot * 1e6
    dep_corr_ppm = (k_corr ** 2) * 1e6
    dep_corr_err_ppm = 2.0 * k_corr * k_corr_err * 1e6

    rsun_to_rjup = 9.73116
    rp_tic = k_corr * 1.167 * rsun_to_rjup
    rp_tic_err = rp_tic * math.hypot(k_corr_err / k_corr, 0.056 / 1.167)
    rp_dr4 = k_corr * 1.214 * rsun_to_rjup
    rp_dr4_err = rp_dr4 * math.hypot(k_corr_err / k_corr, 0.030 / 1.214)

    # Secondary eclipse check at phase 0.50
    ph_all = ((t - T0_f) / P_f + 0.5) % 1.0 - 0.5
    ph_hr = ph_all * P_f * 24.0
    sec_dphi = (((t - T0_f) / P_f) % 1.0) - 0.5
    sec_hr = sec_dphi * P_f * 24.0
    in_sec = np.abs(sec_hr) <= 0.45 * t14_f
    oot_sec = (np.abs(sec_hr) > 0.7 * t14_f) & (np.abs(sec_hr) < 2.5 * t14_f)
    w_in = 1.0 / (e[in_sec] ** 2)
    w_oot = 1.0 / (e[oot_sec] ** 2)
    m_in = np.sum(w_in * f[in_sec]) / np.sum(w_in)
    m_oot = np.sum(w_oot * f[oot_sec]) / np.sum(w_oot)
    sec_dep_ppm = (m_oot - m_in) * 1e6
    sec_err_ppm = math.sqrt(1.0 / np.sum(w_in) + 1.0 / np.sum(w_oot)) * 1e6
    sec_snr = sec_dep_ppm / sec_err_ppm

    # Gaia DR4 epoch alignment
    tref_gaia_btjd = 2792.48416 - 1802.5
    n_cyc = round((T0_f - tref_gaia_btjd) / P_f)
    dt_gaia_min = (tref_gaia_btjd - (T0_f - n_cyc * P_f)) * 24.0 * 60.0

    out_json = {
        "source_id": "5392615977420910336",
        "tic_id": "106734003",
        "gaia_candidate_id": "Gaia-TROI-01147",
        "ra_deg": 160.602495,
        "dec_deg": -40.575822,
        "sectors": per_sector_stats,
        "ld_u1_u2": [u1_fix, u2_fix],
        "contratio": contratio,
        "free_fit": {
            "chi2": round(chi2, 2),
            "dof": dof,
            "red_chi2": round(red_chi2, 4),
            "P_days": round(P_f, 7),
            "P_err_days": round(float(perr[0]), 7),
            "T0_btjd": round(T0_f, 5),
            "T0_bjd_tdb": round(T0_f + 2457000.0, 5),
            "T0_err_days": round(float(perr[1]), 5),
            "k_obs": round(k_f, 5),
            "k_stat_err": round(float(perr[2]), 5),
            "k_ld_sys": round(ld_k_sys, 5),
            "k_corr": round(k_corr, 5),
            "k_corr_err": round(k_corr_err, 5),
            "depth_obs_ppm": round(dep_obs_ppm, 1),
            "depth_obs_err_ppm": round(dep_obs_err_ppm, 1),
            "depth_corr_ppm": round(dep_corr_ppm, 1),
            "depth_corr_err_ppm": round(dep_corr_err_ppm, 1),
            "a_over_rstar": round(ars_f, 3),
            "a_over_rstar_err": round(float(perr[3]), 3),
            "b": round(b_f, 3),
            "b_err": round(float(perr[4]), 3),
            "T14_hr": round(t14_f, 3),
            "T14_err_hr": round(t14_err, 3),
            "T23_hr": round(t23_f, 3),
            "T23_err_hr": round(t23_err, 3),
            "rho_transit_cgs": round(rho_f, 3),
            "rho_transit_err_cgs": round(rho_err, 3),
            "Rp_rjup_tic": round(rp_tic, 3),
            "Rp_rjup_tic_err": round(rp_tic_err, 3),
            "Rp_rjup_dr4": round(rp_dr4, 3),
            "Rp_rjup_dr4_err": round(rp_dr4_err, 3),
            "snr": round(dep_obs_ppm / dep_obs_err_ppm, 1),
            "secondary_0p5_ppm": round(sec_dep_ppm, 1),
            "secondary_0p5_err_ppm": round(sec_err_ppm, 1),
            "secondary_0p5_snr": round(sec_snr, 2),
            "gaia_epoch_residual_min": round(dt_gaia_min, 2),
        },
        "density_prior_fit": {
            "a_over_rstar": round(ars_p, 3),
            "a_over_rstar_err": round(float(perr_p[3]), 3),
            "b": round(b_p, 3),
            "b_err": round(float(perr_p[4]), 3),
            "k_obs": round(k_p, 5),
            "k_err": round(float(perr_p[2]), 5),
        },
    }
    json_path = args.out_dir / "mandel_agol_fit_tic106734003.json"
    json_path.write_text(json.dumps(out_json, indent=2))
    print(f"Wrote {json_path}")

    # 3. Generate 3-panel diagnostic figure
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 9.5), gridspec_kw={"height_ratios": [3.0, 1.3, 1.7]}, sharex=False)
    plt.subplots_adjust(hspace=0.32)

    ax1 = axes[0]
    pm = np.abs(ph_hr) <= 6.0
    x1, y1, e1 = ph_hr[pm], (f[pm] - 1.0) * 1e3, e[pm] * 1e3
    mod1_pts = (base_f * transit_model_supersampled(t[pm], dt[pm], P_f, T0_f, k_f, ars_f, b_f, u1_fix, u2_fix, n_sub=5) - 1.0) * 1e3

    x_grid = np.linspace(-6.0, 6.0, 600)
    t_grid = T0_f + x_grid / 24.0
    y_grid = (base_f * transit_model_supersampled(t_grid, np.full_like(t_grid, 200.0 / 86400.0), P_f, T0_f, k_f, ars_f, b_f, u1_fix, u2_fix, n_sub=3) - 1.0) * 1e3

    edges1 = np.linspace(-6.0, 6.0, 49)
    bx1, by1, be1 = bin_lc(x1, y1, e1, edges1)

    ax1.scatter(x1, y1, s=4, alpha=0.14, color="#7f8c8d", edgecolors="none", label="Transit-masked QLP SAP (7 sectors, 18 transits)")
    ax1.errorbar(bx1, by1, yerr=be1, fmt="o", ms=4.5, color="#1b365d", ecolor="#1b365d", elinewidth=1.0, capsize=2, zorder=4, label="15-min weighted bins")
    ax1.plot(x_grid, y_grid, color="#c0392b", lw=2.2, zorder=5, label=f"Mandel-Agol fit ($R_p/R_*={k_f:.4f}$, $b={b_f:.2f}$, $T_{{14}}={t14_f:.2f}$ h)")
    ax1.axhline(0.0, color="#95a5a6", ls="--", lw=0.8)
    ax1.set_xlim(-6.0, 6.0)
    ax1.set_ylim(-10.5, 4.5)
    ax1.set_ylabel("Relative Flux (ppt)", fontsize=11)
    ax1.set_title(f"TIC 106734003 / Gaia DR4 5392615977420910336 (Gaia-TROI-01147) — $P={P_f:.6f}$ d, $R_p={rp_tic:.2f}\\,R_{{\\rm Jup}}$", fontsize=12, fontweight="bold")
    ax1.legend(loc="lower right", fontsize=8.5, framealpha=0.92)
    ax1.grid(True, alpha=0.25)

    ax2 = axes[1]
    res1 = y1 - mod1_pts
    bxr, byr, ber = bin_lc(x1, res1, e1, edges1)
    ax2.scatter(x1, res1, s=4, alpha=0.14, color="#7f8c8d", edgecolors="none")
    ax2.errorbar(bxr, byr, yerr=ber, fmt="o", ms=4.0, color="#1b365d", ecolor="#1b365d", elinewidth=1.0, capsize=2, zorder=4)
    ax2.axhline(0.0, color="#c0392b", ls="-", lw=1.0)
    ax2.set_xlim(-6.0, 6.0)
    ax2.set_ylim(-4.0, 4.0)
    ax2.set_ylabel("Residual (ppt)", fontsize=11)
    ax2.set_xlabel("Time from Mid-Transit (hours)", fontsize=10.5)
    ax2.text(0.015, 0.82, f"15-min binned residual RMS = {np.std(byr):.2f} ppt  |  $\\chi^2_\\nu = {red_chi2:.2f}$", transform=ax2.transAxes, fontsize=9, bbox=dict(boxstyle="round,pad=0.25", fc="white", alpha=0.85))
    ax2.grid(True, alpha=0.25)

    ax3 = axes[2]
    sm = np.abs(sec_hr) <= 6.0
    x3, y3, e3 = sec_hr[sm], (f[sm] - 1.0) * 1e3, e[sm] * 1e3
    bx3, by3, be3 = bin_lc(x3, y3, e3, edges1)
    ax3.scatter(x3, y3, s=4, alpha=0.14, color="#7f8c8d", edgecolors="none")
    ax3.errorbar(bx3, by3, yerr=be3, fmt="o", ms=4.5, color="#2c3e50", ecolor="#2c3e50", elinewidth=1.0, capsize=2, zorder=4, label="15-min weighted bins around $\\phi=0.50$")
    ax3.axhline(0.0, color="#95a5a6", ls="--", lw=0.9)
    ax3.axvspan(-0.5 * t14_f, 0.5 * t14_f, color="#f39c12", alpha=0.12, label=f"Secondary window ($\\delta_{{0.5}}={sec_dep_ppm:+.0f}\\pm{sec_err_ppm:.0f}$ ppm, ${sec_snr:+.2f}\\sigma$)")
    ax3.set_xlim(-6.0, 6.0)
    ax3.set_ylim(-5.0, 5.0)
    ax3.set_ylabel("Relative Flux (ppt)", fontsize=11)
    ax3.set_xlabel("Time from Phase 0.50 (hours)", fontsize=10.5)
    ax3.legend(loc="lower right", fontsize=8.5, framealpha=0.92)
    ax3.grid(True, alpha=0.25)

    fig_path = args.out_dir / "tic106734003_transit_vetting.png"
    fig.savefig(fig_path, dpi=180, bbox_inches="tight")
    print(f"Wrote {fig_path}")


if __name__ == "__main__":
    main()
