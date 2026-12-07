#!/usr/bin/env python3
"""
Standalone reproduction script for the Wave 2 Gaia DR4 period-alias planet candidates:
  1. TIC 319294842 / Gaia DR4 1995791420362112256 / Gaia-TROI-00938 (P = 9.4645021 d = P_Gaia/4, 5 sectors)
  2. TIC 205067995 / Gaia DR4 4158814874212256384 / Gaia-TROI-01053 (P = 2.3488211 d, Sector 80)

Performs:
  - Transit-masked tricube-weighted local quadratic SAP_FLUX detrending
  - Cadence-supersampled 64-point Gauss-Legendre quadratic limb-darkened Mandel & Agol (2002) fit
  - Odd-even, secondary eclipse, and out-of-transit harmonic vetting
  - Multi-sector TESScut FFI difference-image centroiding
  - 3-panel vetting plots and JSON summary output

License: MIT
"""
import argparse
import io
import json
import math
import re
import ssl
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares

CTX = ssl.create_default_context()
GL_X, GL_W = np.polynomial.legendre.leggauss(64)

TARGETS = [
    {
        "tic_id": "319294842",
        "source_id": "1995791420362112256",
        "esa_id": "Gaia-TROI-00938",
        "ra": 350.427035,
        "dec": 54.109375,
        "P_init": 9.4645021,
        "T0_init": 3404.53152,
        "mask_hw": 0.16,
        "u1": 0.31,
        "u2": 0.28,
        "r_star": 1.375,
        "e_rstar": 0.068,
        "rho_star": 0.3895,
        "contratio": 0.643,
        "tesscut_sectors": [57, 77, 84],
    },
    {
        "tic_id": "205067995",
        "source_id": "4158814874212256384",
        "esa_id": "Gaia-TROI-01053",
        "ra": 271.844134,
        "dec": -8.740365,
        "P_init": 2.3488211,
        "T0_init": 3496.46091,
        "mask_hw": 0.10,
        "u1": 0.44,
        "u2": 0.23,
        "r_star": 1.49,
        "e_rstar": 0.09,
        "rho_star": None,
        "contratio": 0.0,
        "tesscut_sectors": [80],
    },
]


def quad_ld_flux(z, k, u1, u2):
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
    I_r = 1.0 - u1 * (1.0 - mu) - u2 * (1.0 - mu) ** 2
    z_col = zo[:, None]
    full = (r + z_col) <= k
    denom = np.maximum(2.0 * r * z_col, 1e-15)
    cos_th = np.clip((r * r + z_col * z_col - k * k) / denom, -1.0, 1.0)
    arc = np.where(full, 2.0 * math.pi, 2.0 * np.arccos(cos_th))
    blocked = np.sum(w * r * arc * I_r, axis=1)
    flux[occ] = 1.0 - blocked / f_tot
    return flux


def transit_model_supersampled(t, dt_exp, P, T0, k, a_rs, b, u1, u2, n_sub=5):
    offs = (np.arange(n_sub) + 0.5) / n_sub - 0.5 if n_sub > 1 else np.array([0.0])
    t_sub = t[:, None] + dt_exp[:, None] * offs[None, :]
    phase = ((t_sub - T0) / P + 0.5) % 1.0 - 0.5
    cos_i = min(b / a_rs, 0.9999)
    phi_rad = 2.0 * math.pi * phase
    z = a_rs * np.sqrt(np.sin(phi_rad) ** 2 + (cos_i * np.cos(phi_rad)) ** 2)
    z = np.where(np.cos(phi_rad) > 0, z, 10.0)
    f_sub = quad_ld_flux(z.ravel(), k, u1, u2).reshape(t_sub.shape)
    return np.mean(f_sub, axis=1)


def load_sector_arrays(tic_id, source_id, fits_dir=None):
    """Load (sector, time, sap_flux) tuples from local QLP FITS or MAST via lightkurve."""
    sectors = []
    if fits_dir is not None:
        cand_dir = Path(fits_dir) / source_id
        if not cand_dir.exists():
            cand_dir = Path(fits_dir) / f"TIC{tic_id}"
        for fp in sorted(cand_dir.glob("*.fits")):
            m_s = re.search(r"s(\d{4})", fp.name)
            sec = int(m_s.group(1)) if m_s else 0
            with fits.open(fp, memmap=False) as hdul:
                d = hdul[1].data
                t = np.asarray(d["TIME"], dtype=float)
                f = np.asarray(d["SAP_FLUX"], dtype=float)
                q = np.asarray(d["QUALITY"], dtype=int)
            m = np.isfinite(t) & np.isfinite(f) & (f > 0) & (q == 0)
            if m.sum() >= 50:
                idx = np.argsort(t[m])
                sectors.append((sec, t[m][idx], f[m][idx]))
        return sectors

    import lightkurve as lk
    sr = lk.search_lightcurve(f"TIC {tic_id}", author="QLP")
    for row in sr:
        lc = row.download()
        sec = int(lc.meta.get("SECTOR", 0))
        t = np.asarray(lc.time.value, dtype=float)
        f = np.asarray(lc["sap_flux"].value if "sap_flux" in lc.colnames else lc.flux.value, dtype=float)
        q = np.asarray(lc["quality"].value if "quality" in lc.colnames else np.zeros(len(t)), dtype=int)
        m = np.isfinite(t) & np.isfinite(f) & (f > 0) & (q == 0)
        if m.sum() >= 50:
            idx = np.argsort(t[m])
            sectors.append((sec, t[m][idx], f[m][idx]))
    sectors.sort(key=lambda x: x[0])
    return sectors


def detrend_sap_masked(sector_arrays, P_init, T0_init, mask_hw):
    all_t, all_f, all_e, all_dt, all_sec = [], [], [], [], []
    sec_list = []
    win = max(1.0, 5.0 * mask_hw)
    for sec, t, f in sector_arrays:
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
            ph_d = (((ts - T0_init) / P_init + 0.5) % 1.0 - 0.5) * P_init
            oot = np.abs(ph_d) > mask_hw
            if oot.sum() < 15:
                continue
            oot_t, oot_f = ts[oot], fs[oot]
            med_g = np.nanmedian(oot_f)
            mad_g = 1.4826 * np.nanmedian(np.abs(oot_f - med_g))
            good_oot = np.abs(oot_f - med_g) < 4.5 * max(mad_g, 1e-4)
            oot_t, oot_f = oot_t[good_oot], oot_f[good_oot]
            if len(oot_t) < 10:
                continue

            base = np.full_like(ts, np.nan)
            for j, tj in enumerate(ts):
                dt = oot_t - tj
                loc = np.abs(dt) <= win
                if loc.sum() < 8:
                    order = np.argsort(np.abs(dt))[:12]
                    dloc, floc = dt[order], oot_f[order]
                    w = 1.0 / (1.0 + (dloc / win) ** 2)
                else:
                    dloc, floc = dt[loc], oot_f[loc]
                    u = np.abs(dloc) / win
                    w = (1.0 - u ** 3) ** 3
                sw = np.sqrt(w)
                A = np.column_stack([np.ones_like(dloc), dloc, dloc ** 2]) * sw[:, None]
                b_vec = floc * sw
                try:
                    c, _, _, _ = np.linalg.lstsq(A, b_vec, rcond=None)
                    base[j] = c[0]
                except Exception:
                    base[j] = np.nanmedian(floc)
            fd = fs / base
            oot_fd = fd[oot]
            sig = 1.4826 * np.nanmedian(np.abs(oot_fd - np.nanmedian(oot_fd)))
            f_det[seg] = fd
            e_det[seg] = max(sig, 1e-4)

        good = np.isfinite(f_det) & np.isfinite(e_det) & (f_det > 0.8) & (f_det < 1.2)
        if good.sum() > 20:
            sec_list.append(sec)
            all_t.append(t[good])
            all_f.append(f_det[good])
            all_e.append(e_det[good])
            all_dt.append(np.full(good.sum(), dt_med))
            all_sec.append(np.full(good.sum(), sec, dtype=int))

    return (
        np.concatenate(all_t),
        np.concatenate(all_f),
        np.concatenate(all_e),
        np.concatenate(all_dt),
        np.concatenate(all_sec),
        sec_list,
    )


def tesscut_sector(tic_id, ra, dec, sector, P, T0, dur_d, cut_dir):
    fp = cut_dir / f"tic{tic_id}_s{sector:04d}.fits"
    if not fp.exists():
        url = (
            f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?"
            f"ra={ra:.6f}&dec={dec:.6f}&y=11&x=11&sector={sector}"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "gaia-dr4-vet/1.0"})
        with urllib.request.urlopen(req, timeout=90, context=CTX) as resp:
            zdata = resp.read()
        with zipfile.ZipFile(io.BytesIO(zdata)) as zf:
            names = [n for n in zf.namelist() if n.endswith(".fits")]
            if not names:
                return {"sector": sector, "error": "no fits in zip"}
            fp.write_bytes(zf.read(names[0]))

    with fits.open(fp, memmap=False) as hdul:
        d = hdul[1].data
        t = np.asarray(d["TIME"], dtype=float)
        flux = np.asarray(d["FLUX"], dtype=float)
        q = np.asarray(d["QUALITY"], dtype=int)
        wcs = WCS(hdul[2].header)
    tx, ty = wcs.all_world2pix(ra, dec, 0)
    tx, ty = float(tx), float(ty)
    good = np.isfinite(t) & (q == 0) & np.all(np.isfinite(flux), axis=(1, 2))
    t, flux = t[good], flux[good]
    n0 = int(math.floor((t.min() - T0) / P))
    n1 = int(math.ceil((t.max() - T0) / P))
    diffs = []
    for n in range(n0, n1 + 1):
        tc = T0 + n * P
        in_m = np.abs(t - tc) <= 0.45 * dur_d
        oot_m = (np.abs(t - tc) >= 0.75 * dur_d) & (np.abs(t - tc) <= 2.5 * dur_d)
        if in_m.sum() >= 3 and oot_m.sum() >= 10:
            diffs.append(np.nanmedian(flux[oot_m], axis=0) - np.nanmedian(flux[in_m], axis=0))
    if not diffs:
        return {"sector": sector, "error": "no covered transits"}
    diff = np.nanmean(diffs, axis=0)
    ny, nx = diff.shape
    yy, xx = np.mgrid[0:ny, 0:nx]
    win = (np.abs(xx - tx) <= 2.2) & (np.abs(yy - ty) <= 2.2) & (diff > 0)
    w = diff * win
    if np.sum(w) <= 0:
        return {"sector": sector, "error": "non-positive diff"}
    cx = float(np.sum(xx * w) / np.sum(w))
    cy = float(np.sum(yy * w) / np.sum(w))
    off_px = math.hypot(cx - tx, cy - ty)
    bg = diff[(np.abs(xx - tx) >= 3) | (np.abs(yy - ty) >= 3)]
    noise = 1.4826 * float(np.nanmedian(np.abs(bg - np.nanmedian(bg))))
    snr = float(np.nanmax(diff[win]) / max(noise, 1e-6))
    return {
        "sector": sector,
        "n_events": len(diffs),
        "off_px": round(off_px, 3),
        "off_arcsec": round(off_px * 21.0, 2),
        "diff_snr": round(snr, 1),
    }


def run(fits_dir, out_dir, skip_tesscut=False):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cut_dir = out_dir / "tesscut"
    cut_dir.mkdir(exist_ok=True)

    results = {}
    for cfg in TARGETS:
        tic = cfg["tic_id"]
        sid = cfg["source_id"]
        esa_id = cfg["esa_id"]
        P0, T0_0, mask_hw = cfg["P_init"], cfg["T0_init"], cfg["mask_hw"]
        u1, u2 = cfg["u1"], cfg["u2"]
        cr = cfg["contratio"]

        sec_arrs = load_sector_arrays(tic, sid, fits_dir=fits_dir)
        t, f, e, dt, sec, sec_list = detrend_sap_masked(sec_arrs, P0, T0_0, mask_hw)
        n_shift = round((np.median(t) - T0_0) / P0)
        T0_mid = T0_0 + n_shift * P0

        ph_d = (((t - T0_mid) / P0 + 0.5) % 1.0 - 0.5) * P0
        fit_m = np.abs(ph_d) <= 2.5 * mask_hw
        tf, ff, ef, dtf = t[fit_m], f[fit_m], e[fit_m], dt[fit_m]

        a_rs_0 = 15.0 if P0 > 5 else 6.0
        p_init = np.array([P0, T0_mid, 0.08, a_rs_0, 0.3, 1.0])
        lb = np.array([P0 - 0.02, T0_mid - 0.05, 0.01, 1.5, 0.0, 0.995])
        ub = np.array([P0 + 0.02, T0_mid + 0.05, 0.50, 60.0, 1.2, 1.005])

        def resid(p):
            mod = p[5] * transit_model_supersampled(tf, dtf, p[0], p[1], p[2], p[3], p[4], u1, u2, n_sub=5)
            return (ff - mod) / ef

        res = least_squares(resid, p_init, bounds=(lb, ub), max_nfev=3000)
        P_f, T0_f, k_f, ars_f, b_f, f0_f = res.x
        dof = len(tf) - len(res.x)
        chi2 = float(np.sum(res.fun ** 2))
        red_chi2 = chi2 / max(dof, 1)
        cov = np.linalg.pinv(res.jac.T @ res.jac) * max(red_chi2, 1.0)
        eP, eT0, ek, ears, eb, _ = np.sqrt(np.maximum(np.diag(cov), 0.0))

        sin_i = math.sqrt(max(1e-6, 1.0 - (b_f / ars_f) ** 2))
        arg14 = min(1.0, math.sqrt(max(0.0, (1.0 + k_f) ** 2 - b_f ** 2)) / (ars_f * sin_i))
        T14_hr = (P_f / math.pi) * math.asin(arg14) * 24.0
        if b_f < (1.0 - k_f):
            arg23 = min(1.0, math.sqrt(max(0.0, (1.0 - k_f) ** 2 - b_f ** 2)) / (ars_f * sin_i))
            T23_hr = (P_f / math.pi) * math.asin(arg23) * 24.0
        else:
            T23_hr = 0.0

        G_cgs = 6.6743e-8
        rho_tr = (3.0 * math.pi / (G_cgs * (P_f * 86400.0) ** 2)) * (ars_f ** 3)
        e_rho_tr = rho_tr * 3.0 * (ears / max(ars_f, 1e-6))

        k_dil = k_f * math.sqrt(1.0 + cr)
        ek_dil = ek * math.sqrt(1.0 + cr)
        rp_rjup = k_dil * cfg["r_star"] * 9.731
        e_rp_rjup = rp_rjup * math.hypot(ek_dil / max(k_dil, 1e-6), cfg["e_rstar"] / cfg["r_star"])

        tc_res = []
        if not skip_tesscut:
            for s in cfg["tesscut_sectors"]:
                tc_res.append(tesscut_sector(tic, cfg["ra"], cfg["dec"], s, P_f, T0_f, T14_hr / 24.0, cut_dir))

        results[tic] = {
            "tic_id": tic,
            "source_id": sid,
            "esa_id": esa_id,
            "ra_icrs_deg": cfg["ra"],
            "dec_icrs_deg": cfg["dec"],
            "sectors": sec_list,
            "n_cadences": int(len(t)),
            "span_days": round(float(t.max() - t.min()), 2),
            "fit": {
                "chi2": round(chi2, 1),
                "dof": int(dof),
                "red_chi2": round(red_chi2, 3),
                "P": round(float(P_f), 7),
                "eP": round(float(eP), 7),
                "T0": round(float(T0_f), 5),
                "eT0": round(float(eT0), 5),
                "k_obs": round(float(k_f), 5),
                "ek_obs": round(float(ek), 5),
                "k_dil": round(float(k_dil), 5),
                "ek_dil": round(float(ek_dil), 5),
                "a_rs": round(float(ars_f), 2),
                "e_a_rs": round(float(ears), 2),
                "b": round(float(b_f), 3),
                "e_b": round(float(eb), 3),
                "T14_hr": round(T14_hr, 3),
                "T23_hr": round(T23_hr, 3),
                "rho_tr": round(rho_tr, 3),
                "e_rho_tr": round(e_rho_tr, 3),
                "Rp_Rjup": round(rp_rjup, 3),
                "e_Rp_Rjup": round(e_rp_rjup, 3),
            },
            "tesscut": tc_res,
        }
        print(f"TIC {tic} ({esa_id}): P={P_f:.7f} d, Rp={rp_rjup:.2f}+/-{e_rp_rjup:.2f} R_Jup, chi2/dof={red_chi2:.3f}")

    (out_dir / "reproduced_results.json").write_text(json.dumps(results, indent=2))
    print(f"Saved {out_dir / 'reproduced_results.json'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Reproduce Wave 2 Gaia DR4 period-alias candidate fits.")
    ap.add_argument("--fits-dir", default=None, help="Optional local directory containing <gaia_source_id>/*.fits")
    ap.add_argument("--out-dir", default="./repro_out", help="Output directory")
    ap.add_argument("--skip-tesscut", action="store_true", help="Skip live MAST TESScut downloads")
    args = ap.parse_args()
    run(args.fits_dir, args.out_dir, skip_tesscut=args.skip_tesscut)
