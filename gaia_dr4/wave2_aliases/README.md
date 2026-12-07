# Gaia DR4 Period-Alias Exoplanet Candidates — Wave 2 Release Bundle

**Author:** Ricardo Pinho (Independent Researcher)  
**Date:** 2026-12-07  
**Status:** Unvalidated planet candidates (pending ground-based RV mass measurement and high-resolution imaging)

## Overview

This bundle contains the transit-modeling results, pixel-level TESS FFI centroid vetting receipts, Gaia DR4 radial-velocity mass upper limits, prior-art verification receipts, and standalone reproduction script for **two novel, previously unclaimed Gaia DR4 `vari_planetary_transit` exoplanet candidates** recovered from TESS Quick-Look Pipeline (QLP) photometry via **period-alias recovery**:

1. **`TIC 319294842` / `Gaia DR4 1995791420362112256` (`Gaia-TROI-00938`)** — **Warm Jupiter candidate (`HOLDS`)**  
   - **True TESS Period:** `P = 9.4645021 ± 0.0000229 d` (**exact `P_Gaia / 4`** vs Gaia DR4 catalog period `37.864445 d`)  
   - **TESS Baseline:** 5 sectors (`S17, S24, S57, S77, S84`; 29,618 cadences; 1,844.1 d / 5.05 yr)  
   - **Planet Radius:** `Rp = 1.310 ± 0.091 R_Jup` (dilution-corrected, `R* = 1.375 R☉`)  
   - **Gaia DR4 RV 3σ Mass Cap (`N_robust = 51/52`):** `M_c < 42.6 M_Jup` (error-subtracted; `< 69.2 M_Jup` conservative)  
   - **Localization:** 3-sector TESScut FFI difference-image centroiding excludes the `18.54"` `G = 12.98` neighbor at **`20.0σ`** (double-locked by Gaia DR4's `~0.1"` localization on `1995791420362112256`)

2. **`TIC 205067995` / `Gaia DR4 4158814874212256384` (`Gaia-TROI-01053`)** — **Hot Jupiter candidate & Prime TESS Cycle 9 Sector 118 DDT Target (`HOLDS WITH CAVEATS`)**  
   - **True TESS Period:** `P = 2.3488211 ± 0.0001930 d` (vs Gaia DR4 sparse-sampling alias `0.890837 d`)  
   - **TESS Baseline:** Sector 80 (7,405 cadences; 26.38 d; 9/9 transits)  
   - **Planet Radius:** `Rp = 1.36–1.61 R_Jup` (`1.36 ± 0.10 R_Jup` at Gaia DR3 GSP-Phot `R* = 1.49 R☉`; `1.51 R_Jup` at reddening-corrected 2MASS+Gaia `R* = 1.66 R☉`; `1.61 R_Jup` under cooler `4626 K` model)  
   - **Gaia DR4 RV 3σ Mass Cap (`N_robust = 38`):** `M_c < 22.2 M_Jup` (error-subtracted; `< 27.8 M_Jup` conservative; excludes all M-dwarfs `>= 80 M_Jup` at `> 6σ`)  
   - **Cycle 9 DDT Window:** Falls deep on silicon in **TESS Sector 118 (`Cam 1, CCD 4`, ~June 2027)** — high-priority Cycle 9 DDT target for 20-s/2-min cadence.

---

## Summary Parameters

| Parameter | `TIC 319294842` (`Gaia-TROI-00938`) | `TIC 205067995` (`Gaia-TROI-01053`) |
| --- | --- | --- |
| **Gaia DR4 Source ID** | `1995791420362112256` | `4158814874212256384` |
| **ICRS RA, Dec (deg)** | `350.427035, +54.109375` | `271.844134, -8.740365` (`l = 20.08°, b = +5.67°`) |
| **Magnitudes (`T` / `V` / `G`)** | `12.27 / 12.92 / 12.76` | `11.68 / 13.38 / 12.54` |
| **Gaia DR4 Catalog Period (d)** | `37.864445` (`4 × P_true`) | `0.890837` (sparse-sampling alias) |
| **Recovered TESS Period `P` (d)** | **`9.4645021 ± 0.0000229`** | **`2.3488211 ± 0.0001930`** |
| **Mid-Transit `T0` (BTJD)** | `3404.53152 ± 0.00246` | `3496.46091 ± 0.00073` |
| **Dilution-Corrected `Rp/R*`** | `0.09791 ± 0.00443` (`cr = 0.643`) | `0.09374 ± 0.00292` (`cr = 0.000`) |
| **Dilution-Corrected Depth (ppm)** | `9,587` (`5,836` observed) | `8,788` |
| **Duration `T14` / `T23` (hr)** | `4.80 / 3.45` | `2.51 / 1.54` |
| **Impact Parameter `b` & `a/R*`** | `b = 0.723 ± 0.128`, `a/R* = 12.05 ± 2.29` | `b = 0.771 ± 0.052`, `a/R* = 5.62 ± 0.52` |
| **Transit Density `ρ_tr` (g/cm³)** | `0.369 ± 0.210` (matches TIC `0.390` to `0.10σ`) | `0.608 ± 0.170` (DR3 `~0.31–0.65`) |
| **Planet Radius `Rp` (`R_Jup`)** | **`1.310 ± 0.091`** | **`1.36–1.61`** |
| **Fit Quality (`χ²/dof`)** | `2865.9 / 2942 = 0.974` | `2664.9 / 2541 = 1.049` |
| **Local-Linear Odd–Even** | **`+0.18σ`** (`5630 ± 292` vs `5560 ± 252 ppm`) | **`-0.03σ`** (`8211 ± 251` vs `8223 ± 274 ppm`) |
| **Secondary @ `φ = 0.50`** | `+112 ± 149 ppm (+0.75σ)` | `+458 ± 292 ppm (+1.57σ)` (after `β = 1.53` red-noise scaling) |
| **Gaia DR4 RVs (`all_source_rvs`)** | `N = 51/52`, `p = 0.738`, `uwe_rob = 0.938` | `N = 38`, `p = 0.247`, `uwe = 1.073` |
| **3σ Companion Mass Cap (`M_c`)** | **`< 42.6 M_Jup`** (`< 69.2` conservative) | **`< 22.2 M_Jup`** (`< 27.8` conservative) |
| **TESScut Centroid Localization** | `0.93"` vector mean (`20.0σ` neighbor excl.) | `0.38"` (`0.018 px`, `SNR = 30.6`; local-OOT `2.16"`) |
| **Future TESS Visibility** | Cycle 10: `S122, S123` (~Sep–Nov 2027), `S129` | **Cycle 9 DDT: `S118` (~Jun 2027)**; Cycle 10: `S132` |

---

## Prior-Art Verification (2026-12-07)

Both targets have **zero prior TESS, community, or citizen-hunter cataloging** at their verified ICRS coordinates:
- **ExoFOP-TESS (live):** `0` TOIs, `0` CTOIs, `0` notes, `0` spectroscopy, `0` imaging.
- **NASA Exoplanet Archive (`pscomppars` 60"):** `0` confirmed planets.
- **CfA VizieR (30" cone):** `0` hits in VSX, Prša et al. (2022) TESS-EB, Gaia DR3 EB, ASAS-SN, and Guerrero et al. (2021) TOI catalogs.
- **Binnenfeld et al. (2026, `arXiv:2612.03385v1`):** `0` hits.
- **Zenodo & GitHub (Dec 2026 Gaia DR4 community catalogs):** `0` candidate claims (both targets were evaluated only at Gaia's wrong 4×/alias periods in public screening tables and left unclaimed).

---

## Files Included

- `README.md` — This summary document.
- `ZENODO_METADATA.md` — Zenodo deposit metadata.
- `reproduce_wave2_aliases.py` — Standalone transit-masked quadratic limb-darkened Mandel & Agol (2002) fitting, odd–even/secondary vetting, TESScut FFI difference-image centroiding, and 3-panel plotting script (MIT License).
- `transit_vetting_results.json` — Transit fit parameters, vetting diagnostics, TESScut offsets, and VizieR receipts.
- `gaia_centroid_receipts.json` — Gaia DR3 25" neighbor cones and 3-sector TESScut sky-frame offset vectors.
- `referee_audit_receipts.json` — Independent adversarial audit receipts (Gaia DR4 `all_source_rvs`, exact $\chi^2_{N-1}$ 3σ RV caps, `β = 1.53` red-noise floor, 2MASS+Gaia reddening audit, `20.0σ` neighbor exclusion, and `tess-point` Cycle 9/10 visibility).
- `tic319294842_transit_vetting.png` — 3-panel transit-masked Mandel–Agol vetting figure for `TIC 319294842`.
- `tic205067995_transit_vetting.png` — 3-panel transit-masked Mandel–Agol vetting figure for `TIC 205067995`.

## Reproduction

```bash
python3 reproduce_wave2_aliases.py --out-dir ./repro_out
```

If local TESS QLP FITS files are available under `<fits_dir>/<gaia_source_id>/*.fits`, pass `--fits-dir <fits_dir>`. Otherwise, the script fetches QLP light curves directly from MAST via `lightkurve`.

## License & AI-Assistance Disclosure

- **Data & Documentation:** Creative Commons Attribution 4.0 International (CC-BY-4.0).
- **Software (`reproduce_wave2_aliases.py`):** MIT License.
- **AI-Assistance Disclosure:** AI coding and research assistants were used to assist with data-processing scripts, transit fitting, adversarial verification, and documentation drafting; the human author directed the investigation, verified all quantitative outputs, and takes full responsibility for the scientific content.
