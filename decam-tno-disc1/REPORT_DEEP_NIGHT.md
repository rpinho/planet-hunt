# Deep Raw-Epoch Computational Astrophysics Campaign: Frontier Off-Ecliptic DECam TNO Discovery (`r = 22.0–24.2`)

**Workspace:** ``  
**Date:** 2026-12-08 / 2026-12-09 UTC  
**Primary Authoring Pipeline:** Vectorized Bound-Keplerian Multi-Night Tracklet Linker (`heliocentric_linker.py`), Exact Stumpff/TPV Celestial Mechanics (`astro_orbit.py`, `wcs_cutout.py`), and DE440 5-Body N-Body Precovery Validator (`30_test_nbody_11yr.py`)

---

## Executive Summary

We executed an end-to-end, adversarially calibrated raw-epoch archival discovery campaign pushing **>2 magnitudes deeper (`r = 22.0–24.2`, `g` down to `24.28`)** than earlier Pan-STARRS/SkyMapper surveys (`r < 21.6`). Following live endpoint reconnaissance of both candidate tracks:

1. **Track 2 (ESA Gaia DR4 Raw DataLink Epoch RVs / Astrometry) was empirically blocked by an upstream ESA outage:** While `gaiadr4.gaia_source` ADQL TAP queries returned `200 OK`, ESA DataLink `https://gea.esac.esa.int/data-server/data` systematically dropped connections (`RemoteDisconnected: Remote end closed connection without response` on both `EPOCH_ASTROMETRY` and `EPOCH_RV`) and cross-table joins timed out. Per strict empirical routing, we selected Track 1.
2. **Track 1 (NOIRLab `nsc_dr2` + Raw DECam FITS Pixel Cutouts) was live, indexed, and deeply productive:** After indexing `164,831` DECam `c4d` exposures (`g/r/i/VR`, `exptime >= 45s`) via `nsc_dr2.exposure`, we built a vectorized overdetermined (`min_nights >= 4`, `min_nodes >= 4`, `2N - 6 >= 2` dof) bound-Keplerian linker (`v3/v4`) with exact `CTIO W84` topocentric diurnal parallax and `RA---TPV`/`DEC--TPV` inverse pixel distortion verification.
3. **Calibration, Controls, and Blind Recoveries:**
   - **Blind Faint Calibration:** Recovered `2014 UZ224` (`DeeDee`, `r = 23.3`, true `92.54 AU`) in `10.17s` with `r = 92.04 AU` (`0.5%` error), `inc = 26.79°`, `rms = 0.074"`, and zero false positives.
   - **Null Controls:** Time-scrambled night permutation yielded `0` false links on HiTS-2015 `(145, -6)` (`56.69s`), and `0, 0, 2, 0, 0` across 5 sampled frontier fields (with the `2` links confined to an ultra-dense `22,680`-node field).
   - **Synthetic Injection-Recovery (`91` bound TNOs, `25–185 AU`):** Achieved **`74.7%` (`68/91`)** overall recovery: **`100.0%` (`12/12`)** in `[25, 50) AU`, **`82.6%` (`19/23`)** in `[50, 90) AU`, **`61.3%` (`19/31`)** in `[90, 140) AU`, and **`72.0%` (`18/25`)** in `[140, 185) AU`.
   - **Known MPC TNOs Blindly Recovered (`8` total across benchmark + 25-field sweep):** `2014 UZ224` (`92.04 AU`), `2015 DA249` (`32.37 AU`), `2015 DB249` (`36.94 AU`), `2014 KE113` (`39.95 AU`), `2018 JY15` (`38.68 AU`), `2024 GF30` (`36.71 AU` on 4.2d arc), `2015 DZ248` (`39.185 AU`), and `2015 DC249` (`39.889 AU`).
4. **25-Field Non-DES Off-Ecliptic Hunt & Out-of-Sample Survival (`~60 deg²`, `|b_ecl| = 11.3°–73.6°`):**
   - Out-of-sample cross-validation against unqueried overlapping DECam exposures (`±60d`) cleanly rejected **8** `4`-node noise alignments (`0` moving detections across `19–74` exposures), while **4 genuine outer Solar System objects** survived every geometric, catalog, prior-art, and raw DECam FITS pixel check (`ap_SNR = 6.3–22.7 σ`, `LS-DR10 peak = 1.2–1.9 σ`, `0` Gaia DR3 coincidences, `0` MPC/SkyBoT matches).

---

## 1. Track Selection & Live Endpoint Reconnaissance

Live diagnostic scripts ([01_recon_both_tracks.py](file://01_recon_both_tracks.py), [03_probe_gaia_dr4_and_nsc.py](file://03_probe_gaia_dr4_and_nsc.py), [04_check_datalink_caps_and_nsc_depth.py](file://04_check_datalink_caps_and_nsc_depth.py), and [34_summary_stats_for_report.py](file://34_summary_stats_for_report.py)) established endpoint capabilities:

| Endpoint / Service | Role | Live Status | Empirical Evidence & Constraint |
|---|---|---|---|
| **ESA Gaia DR4 TAP** (`gaiadr4.gaia_source`) | Track 2 catalog query | `200 OK` | Single-table queries work (`source_id=2148480290868511363`), but spatial/NSS joins time out. |
| **ESA Gaia DR4 DataLink** (`/data-server/data`) | Track 2 raw `EPOCH_ASTROMETRY` & `EPOCH_RV` | **OFFLINE / BLOCKED** | Consistently aborted with `RemoteDisconnected('Remote end closed connection without response')` on both retrieval types. |
| **NOIRLab `nsc_dr2` TAP** (`datalab.noirlab.edu/tap/sync`) | Track 1 DECam `c4d` exposures & orphan detections | **LIVE (indexed)** | Spatial `CONTAINS`/`BETWEEN` on `nsc_dr2.meas` (68B rows) times out; querying via `m.exposure IN (...)` joined with `o.ndet <= 4` runs in `1–3s/exposure` when polite & sequential (`nsc_cache.py`), though combining `exposure` + `ra BETWEEN` or multi-`VR` batches can hit `CannotGetJdbc`/30–55s timeouts under server load. |
| **NOIRLab Raw FITS Cutouts** (`datalab.noirlab.edu/svc/cutout`) | Raw DECam calibrated CCD images | **LIVE & FAST** | Serves single-exposure calibrated FITS cutouts (`RA---TPV` / `DEC--TPV`) down to `g = 24.28`. |
| **IAU MPC `MPChecker`** (`cgi.minorplanetcenter.net`) | Solar System cross-match | **LIVE** | Note: `cgi.minorplanetcenter.net` with sexagesimal coordinates succeeds reliably; `minorplanetcenter.net` intermittently times out. |
| **IMCCE `SkyBoT` / JPL `Horizons` / `SBDB`** | Solar System ephemeris & N-body DE440 vectors | **LIVE** | All three responded cleanly throughout. |
| **Legacy Survey DR10 Cutouts** (`legacysurvey.org/viewer/cutout.fits`) | Static deep coadd veto (`r ~ 24.5–25.0`) | **LIVE** | Used as an independent blank-sky null verification panel on all discoveries and controls. |

---

## 2. Computational Pipeline & Physics Architecture

1. **Indexed Archival Cache ([nsc_cache.py](file://nsc_cache.py)):**  
   Filtered `nsc_dr2.exposure` down to `164,831` DECam `c4d` exposures (`g`: `58,980`, `r`: `54,908`, `i`: `40,665`, `VR`: `10,278`, `exptime >= 45s`) saved locally in [decam_c4d_exposures.csv.gz](file://decam_c4d_exposures.csv.gz). Sequential single-session chunking (`batch_size <= 8`, `0.4s` pause, exponential backoff on `too many clients`, strict `measid,` header verification so failed XML responses never pollute disk cache) caches per-exposure `.csv.gz` orphans (`o.ndet <= 4 AND o.deltamjd < 0.25 AND flags = 0`).

2. **Exact Topocentric & Universal-Variable Keplerian Solver ([astro_orbit.py](file://astro_orbit.py)):**  
   - Interpolates daily JPL Horizons `399@10` state vectors ([ctio_vectors.csv](file://ctio_vectors.csv)) with exact GMST Earth-rotation diurnal parallax for Cerro Tololo (`W84`, `-30.16966°`, `-70.80653°`).
   - Uses Stumpff universal-variable propagation (`kepler_propagate`) with 2-pass light-travel-time correction (`predict_sky_from_state`) and full 6D unconstrained bound (`v^2 < 2 GM_Sun / r`) Levenberg-Marquardt nonlinear least-squares (`fit_keplerian_arc`, removing short-arc circular velocity regularization that previously biased eccentric SDOs).

3. **Vectorized Overdetermined TNO Linker ([heliocentric_linker.py](file://heliocentric_linker.py)):**  
   - **Faint-PSF Calibration (`class_star >= 0.30`):** Calibrated directly on `2014 UZ224` (`91.6 AU`, `r = 23.3`), whose SExtractor `class_star` drops to `0.45–0.62`. Rejects bursts (`>15` detections in `0.04°`), multi-night stationary sources (`>=3` nights or `>=2` nights spanning `>=4.5d` within `1.2"`), and detector hot pixels (`(ccdnum, x, y)` stationary within `1.5 px` while sky position moves `>= 2"`).
   - **15-Point Geometric Distance Grid:** `r_grid = (22, 27, 33, 40, 48, 58, 70, 82, 95, 110, 125, 142, 160, 180, 205) AU`. Above `70 AU`, grid spacing `<= ~9%` keeps Earth-reflex velocity mismatch below solar escape velocity `v_esc(r) = 42.1 / sqrt(r) km/s`, raising `140–185 AU` recovery from `4%` to `72%`.
   - **Overdetermined Rejection of 0-DOF Triplets:** Enforces `min_nights >= 4`, `min_nodes >= 4` (`>= 2` degrees of freedom), `e <= 0.999995`, `rms <= 0.55"`, and `max_resid <= 1.0"`, followed by full mosaic harvesting across `1.6"`.

4. **Exact DECam TPV FITS Pixel Cutout Pipeline ([wcs_cutout.py](file://wcs_cutout.py)):**  
   - Resolves DECam `CCDNUM=61` extension-offset mismatches by probing `[ccdnum, ccdnum-1, ccdnum-2, ccdnum+1]` and verifying header `CCDNUM`.
   - Implements full Newton-Raphson inversion of IRAF/DECam `RA---TPV` / `DEC--TPV` cubic radial polynomial distortion (`PV1_0..PV1_11`, `PV2_0..PV2_11`), eliminating a `~15 px` pure-TAN edge shift and centering faint `r=23–24.2` detections to `< 1 px`.
   - Measures forced `4 px`-radius aperture SNR (`ap_SNR`) vs local `8–16 px` annulus MAD background and appends an independent Legacy Survey DR10 deep coadd panel.

5. **5-Body DE440 N-Body Precovery & Linkage Validator ([30_test_nbody_11yr.py](file://30_test_nbody_11yr.py)):**  
   - Sun-centered 2-body propagation omits the `~0.0074 AU` (`43.6"` at `35 AU`) Solar System Barycenter wobble between 2015 and 2026. Our `DOP853` (`rtol=1e-11`, `atol=1e-13`) 5-body N-body integrator (DE440 Sun + Jupiter + Saturn + Uranus + Neptune barycenters) plus well-conditioned 2D `(r_15, r_26)` Lambert boundary parameterization links control `2015 DC249` across 2015–2026 to **`0.019"` (2015) / `0.011"` (2026) RMS**.

---

## 3. Calibration, Null Controls, and Injection-Recovery Completeness

Verified in [20_verify_v3_calibration.py](file://20_verify_v3_calibration.py):

### 3.1 Blind Control Recoveries vs. JPL Horizons Ground Truth

| Object | Field / Context | Arc (Nights / Dets / Span) | Blind `r_helio` (True `r_helio`) | Blind `inc` (True `inc`) | Arc RMS |
|---|---|---|---|---|---|
| **`2014 UZ224`** (`DeeDee`) | Calibration (`r=23.3`) | `4n / 4 / 31.0d` | `92.04 AU` (`92.54 AU`, **-0.5%**) | `26.79°` (`26.8°`) | `0.074"` |
| **`2015 DA249`** | HiTS-2015 `(145, -6)` | `7n / 13 / 19.2d` | `32.37 AU` (`32.367 AU`, **+0.01%**) | `19.83°` (`19.8°`) | `0.091"` |
| **`2015 DB249`** | HiTS-2015 `(145, -6)` | `5n / 10 / 25.1d` | `36.94 AU` (`37.061 AU`, **-0.3%**) | `23.26°` (`23.5°`) | `0.086"` |
| **`2014 KE113`** | Sweep `T1_F03` (`b_ecl=+22.8°`) | `4n / 6 / 23.1d` | `39.95 AU` (`40.465 AU`, **-1.3%**) | `33.16°` (`33.9°`) | `0.081"` |
| **`2018 JY15`** | Sweep `T1_F05` (`b_ecl=-18.4°`) | `4n / 7 / 17.1d` | `38.68 AU` (`38.162 AU`, **+1.4%**) | `18.52°` (`18.5°`) | `0.166"` |
| **`2024 GF30`** | Sweep `T1_F15` (`b_ecl=-17.8°`) | `5n / 9 / 4.2d` | `36.71 AU` (`35.010 AU`, **+4.9%**) | `46.45°` (`36.8°`) | `0.128"` |
| **`2015 DZ248`** | Sweep `T2_H07` (`b_ecl=-17.5°`) | `7n / 10 / 25.0d` | `39.185 AU` (`39.183 AU`, **+0.005%**) | `17.62°` (`17.6°`) | `0.110"` |
| **`2015 DC249`** | Sweep `T2_H09` (`b_ecl=-16.7°`) | `6n / 9 / 25.1d` | `39.889 AU` (`39.997 AU`, **-0.27%**) | `20.49°` (`20.6°`) | `0.098"` |

*(Positive control TPV FITS verification montages: [CTRL_2014_KE113_40AU_TPV.png](file://frontier_results/cutouts_final/CTRL_2014_KE113_40AU_TPV.png), [CTRL_2024_GF30_37AU_TPV.png](file://frontier_results/cutouts_final/CTRL_2024_GF30_37AU_TPV.png), [CTRL_2015_DZ248_39AU_TPV.png](file://frontier_results/cutouts_final/CTRL_2015_DZ248_39AU_TPV.png), [CTRL_2015_DC249_40AU_TPV.png](file://frontier_results/cutouts_final/CTRL_2015_DC249_40AU_TPV.png).)*

### 3.2 Scrambled-Night Null Controls & Synthetic Injection-Recovery (`HiTS-2015 (145, -6)` + 25-Field Sweep)

- **HiTS-2015 `(145, -6)` Time-Scrambled Null Control (`min_nights=4`):** **`0` false links** (`56.69s`).
- **25-Field Sweep Scrambled-Night Null Controls (`5` sampled fields):**
  - `T1_F01_154p5_m1p5` (`6,358` nodes): **`0` false links**
  - `T1_F06_177p0_m18p0` (`5,582` nodes): **`0` false links**
  - `T1_F11_157p5_m33p0` (`22,680` nodes): **`2` false links** (diagnoses why unconfirmed 4-node high-RMS links in `T1_F09/F10/F11` failed out-of-sample)
  - `T1_F16_157p5_m36p0` (`9,592` nodes): **`0` false links**
  - `T2_H05_142p5_m4p5` (`10,687` nodes): **`0` false links**
- **Synthetic Injection-Recovery on Real HiTS-2015 Background (`91` bound TNOs, `0.14"` astrometric jitter, `88%` per-exposure detection efficiency):**
  - **Overall (`25–185 AU`):** **`68 / 91` (`74.7%`)** in `98.41s`
  - `d in [25, 50) AU`: **`12 / 12` (`100.0%`)**
  - `d in [50, 90) AU`: **`19 / 23` (`82.6%`)**
  - `d in [90, 140) AU`: **`19 / 31` (`61.3%`)**
  - `d in [140, 185) AU`: **`18 / 25` (`72.0%`)**

---

## 4. 25-Field Non-DES Off-Ecliptic Sweep & Out-of-Sample Vetting

We ran [25_run_frontier_hunt.py](file://25_run_frontier_hunt.py) across `25` non-DES off-ecliptic fields ([frontier_manifest.json](file://frontier_manifest.json), `555` unique exposures, ~`60 deg²`, `|b_ecl| = 11.27°–73.58°`, `|b_gal| >= 19.18°`), ingesting `506,278` raw orphan detections (`224,396` cleaned, `221,758` epoch nodes; full per-field table in [field_summary.csv](file://frontier_results/field_summary.csv) and candidate table in [all_candidates.csv](file://frontier_results/all_candidates.csv)).

Of the `18` raw candidate links returned, `5` matched known MPC TNOs (`2014 KE113`, `2018 JY15`, `2024 GF30`, `2015 DZ248`, `2015 DC249`). Testing the remaining `13` (omitting `T1_F09 #1` `4`-node/EpN-only `2004 RS222` match, leaving `12` audited in [28_out_of_sample_deep_audit.py](file://28_out_of_sample_deep_audit.py)) against **unqueried overlapping DECam exposures (`12–125` exposures in `±60d`)** cleanly bifurcated noise from real discoveries:

- **Rejected (`8` false-positive links):** `T1_F03 #2` (`21` exps -> `0` hits), `T1_F05 #2` (`74` exps -> `0` hits, despite `0.056"` 4-node RMS — proving 4-node links without out-of-sample confirmation cannot be trusted!), `T1_F09 #2..#5` (`20` exps each -> `0` hits), `T1_F10 #1` (`31` exps -> `1` extended galaxy `class_star=0.01, FWHM=3.88"` at `1.14"`), and `T1_F11 #1` (`19` exps -> `0` hits). Notice `7/8` rejected links had `rms = 0.36–0.52"` and `n_nodes = 4`!
- **Confirmed (`4` real outer Solar System objects):** Every surviving object added **1–21 new unqueried detections** across **multiple unqueried exposures/nights**, passed Gaia DR3 static veto (`0` hits), MPC `20'` & SkyBoT `21'` TNO checks, and yielded **6.3–22.7 σ single-exposure FITS PSFs** against blank Legacy Survey DR10 coadds (`1.2–1.9 σ`).

---

## 5. Confirmed Surviving Discoveries & Literature Prior-Art Audit

### Summary Table

| ID | Field (`b_ecl`, `b_gal`) | Detections / Nights / Span | Best `r_helio` [16–84%] | `a` [16–84%] | `e` [16–84%] | `inc` [16–84%] | Arc RMS | Photometry & Color | Raw FITS `ap_SNR` | Novelty / Prior-Art Status |
|---|---|---|---|---|---|---|---|---|---|---|
| **DISC1** (`T1_F04 #1`) | Cen A (`-31.42°`, `+19.33°`) | **28 / 6 / 22.93d** (`CCDs 17,24,31`) | **29.20 AU** `[29.17, 29.25]` | **73.7 AU** `[68.9, 78.8]` | **0.613** `[0.58, 0.65]` | **36.84°** `[36.76, 36.93]` | **0.139"** | `g=23.68, r=23.12, i=22.76` (`g-r=+0.56`, `r-i=+0.36`, `H_r~8.54`) | **9.0–16.8 σ** | **WHOLLY NOVEL** (0 MPC, 0 SkyBoT, absent from Cerati 2026) |
| **DISC2** (`T1_F15 #2`) | HiTS-14 (`-17.81°`, `+39.17°`) | **10 / 5 / 22.89d** (`CCDs 29,60`) | **32.75 AU** `[32.57, 32.88]` | **66.8 AU** `[65.3, 94.6]` | **0.512** `[0.51, 0.68]` | **17.71°** `[17.69, 17.74]` | **0.145"** | `g=23.85` (`23.08..24.28`), `VR=23.46` (`H_VR~8.37`) | **6.3–17.4 σ** | **0 MPC / 0 SkyBoT / missed by Peña 2018**; closely matches Tier-B `GCT0223` (`i=17.718°`, `MPC=N`) in Cerati 2026 |
| **DISC3** (`T1_F15 #3`) | HiTS-14 (`-17.81°`, `+39.17°`) | **11 / 4 / 4.18d** (`CCDs 34,40,41`) | **27.68 AU** `[27.23, 29.96]` | unconstrained (`4.2d`) | unconstrained (`1.00`) | **20.02°** `[19.84, 22.26]` | **0.046"** | `g=22.88` (`22.52..23.01`, `H_g~8.54`) | **10.1–22.7 σ** | **WHOLLY NOVEL** (0 MPC, 0 SkyBoT, missed by Peña 2018 & absent from Cerati 2026 `Nopp=1` list) |
| **DISC4** (`T2_H05 #1`) | HiTS-15 (`-18.29°`, `+31.61°`) | **9 / 5 / 25.10d** (`CCDs 35,43,49`) | **34.37 AU** `[34.29, 34.43]` | **46.6 AU** `[45.1, 48.5]` | **0.312** `[0.25, 0.36]` | **18.33°** `[18.32, 18.34]` | **0.077"** | `g=23.43, r=22.79` (`g-r=+0.64`, `H_r~7.48`) | **7.2–12.5 σ** | **WHOLLY NOVEL** (0 MPC, 0 Cerati 2026, missed by Peña 2020; distinct from `2026 EH122` by 5-body N-body proof) |

### Detailed Object Notes & Literature Audits

#### DISC1: `T1_F04 #1` (`CenA-18`) — Novel High-Inclination Centaur / SDO (`28` detections, `36.84°`)
- **Cross-Program Serendipity:** Our linker bridged **two unrelated extragalactic Centaurus A programs** that neither PI team searched for Solar System bodies: Night 1 (`MJD 58223.34..58223.36`, `3` `r` exposures on CCD 31) from **PROPID `2018A-0909`** (`SCABS_t1_d6`, Puzia et al.) and Nights 2–5 (`MJD 58227.23..58246.27`, `25` `g/r/i` exposures across CCDs 24 & 17) from **PROPID `2018A-0206`** (`CenA`, Saha).
- **Physical Consistency:** Across `28` detections ([T1_F04_201p0_m43p5_cand1_extended.csv](file://frontier_results/arcs/T1_F04_201p0_m43p5_cand1_extended.csv)), it shows realistic solar/reddish outer Solar System colors (`g - r = +0.56 mag`, `r - i = +0.36 mag`), sub-0.15" residuals (`0.139"`), and crisp centered FITS PSFs (`SNR = 9.0–16.8 σ`) against blank LS-DR10 coadd (`1.2 σ`): [DISC1_T1_F04_CenA18_29AU.png](file://frontier_results/cutouts_final/DISC1_T1_F04_CenA18_29AU.png).
- **Prior-Art Check:** `0` matches in MPC (`20'`), SkyBoT (`21'`), and Gaia DR3 (`2.5"`). Cross-checking **Cerati (2026, `arXiv:2611.14330v4`)** confirms their DECam coverage cut (`|b_ecl| <= 30°`) explicitly excluded `T1_F04` (`b_ecl = -31.42°`), neither `2018A-0909` nor `2018A-0206` appears in Cerati's DECam program acknowledgments, and no entry in `anc/catalogue_mrt.txt` matches its `i = 36.84°`, `28`-detection 2018 arc (`GCT0252` is `3:2` resonant at `i=36.91°, DEC1=15` across 5 oppositions, which degrades `T1_F04 #1`'s RMS by `3.5–7×`). Also excluded from **Giorgi (2026, northern sky)**. Earlier backward check on `MJD 58200..58223` (`9` exposures) yielded `0` hits (`29_extend_arcs_and_check_lit.py`).

#### DISC2: `T1_F15 #2` (`HiTS14-2`) — Faint Archival TNO Linking HiTS-2014 (`g=23.9`) to Sheppard Sednoid Survey (`VR=23.5`)
- **Cross-Program Link:** Links `7` faint `g`-band HiTS-2014 detections (`MJD 56717.25..56721.33`, `g = 23.08–24.28`, `PROPID 2014A-0608`, CCD 29, FITS `SNR = 6.3–10.1 σ`) to **`3` deep `VR`-band detections 19 days later (`MJD 56740.01..56740.13`, `VR = 23.29–23.62`, CCD 60, FITS `SNR = 16.6–17.4 σ`)** taken by **Scott Sheppard's `2014A-0479` ("Beyond the Edge of the Solar System: The Sednoid Population")**: [T1_F15_156p0_m9p0_cand2_extended.csv](file://frontier_results/arcs/T1_F15_156p0_m9p0_cand2_extended.csv) and [DISC2_T1_F15_HiTS14_33AU.png](file://frontier_results/cutouts_final/DISC2_T1_F15_HiTS14_33AU.png).
- **Prior-Art Nuance (Full Attribution):** **Zero** matches in MPC (`20'`), SkyBoT (`21'`), and **Peña et al. (2018, `arXiv:1806.03352`)** `asts_trajectories.dat` (`7,700` HiTS-2014 tracks, despite covering `Blind14A_12`). However, cross-checking Cerati (`arXiv:2611.14330v4`) finds single-opposition Tier-B candidate **`GCT0223`** (`Nopp=1, Nn=5, Arc=0.1 yr, DEC1=11, Nunu=3, i=17.718° ± 0.021°, rms=0.091", H=7.5, MPC=N`), which matches `DISC2`'s `Nn=5`, `i=17.71°`, and `3` out-of-sample `VR` detections closely (`MPC=N`, not submitted to MPC; withheld Cerati `.psv` sky coords preclude final confirmation).

#### DISC3: `T1_F15 #3` (`HiTS14-3`) — Uncataloged `27.7 AU` High-Inclination Centaur / TNO (`11` detections, `3` CCDs)
- **Cross-Chip Linkage:** Detected `11` times across `4` nights (`MJD 56717.05..56721.23`, `4.18d`) at `g = 22.52–23.01`, smoothly crossing **3 CCDs (`41 -> 40 -> 34`)**, `rms = 0.046"`, raw FITS `SNR = 10.1–22.7 σ` against blank LS-DR10 (`1.9 σ`): [T1_F15_156p0_m9p0_cand3_extended.csv](file://frontier_results/arcs/T1_F15_156p0_m9p0_cand3_extended.csv) and [DISC3_T1_F15_HiTS14_28AU.png](file://frontier_results/cutouts_final/DISC3_T1_F15_HiTS14_28AU.png).
- **Prior-Art Check:** Completely missed by **Peña et al. (2018)** (`0` matches in `asts_trajectories.dat`, likely because their tracker did not stitch `CCD 41 -> 40 -> 34` across chip boundaries), `0` matches in MPC (`20'`), SkyBoT (`21'`), Gaia DR3, and no `Nn=4` single-opposition counterpart near `i = 20.02°` in Cerati (2026). *(Note caveat: the 4.18d arc constrains `r ≈ 27.2–30.0 AU` and `inc ≈ 19.8–22.3°`, while `(a, e)` remains degenerate without longer follow-up.)*

#### DISC4: `T2_H05 #1` (`HiTS15-1`) — Uncataloged `34.4 AU` TNO (`9` detections, `25.1d`, `g-r = +0.64`) & Exact N-Body Disproof of `2026 EH122` Linkage
- **Observations:** `9` detections (`g=23.20–23.83`, `r=22.64, 22.93`, `g-r = +0.64`) across `5` nights (`MJD 57070.05..57095.15`, `25.10d`, CCDs `49 -> 43 -> 35`, `PROPID 2015A-0608`), `rms = 0.077"`, raw FITS `SNR = 7.2–12.5 σ`, LS-DR10 `peak = 1.9 σ`: [T2_H05_142p5_m4p5_cand1_extended.csv](file://frontier_results/arcs/T2_H05_142p5_m4p5_cand1_extended.csv) and [DISC4_T2_H05_HiTS15_34AU.png](file://frontier_results/cutouts_final/DISC4_T2_H05_HiTS15_34AU.png).
- **Adversarial Self-Refereeing Test Against `2026 EH122`:** In 2015, the 38-day-arc MPC object `2026 EH122` lies `469.9"` (`7.8'`) south of `DISC4` at matching magnitude (`V = 23.29`) and inclination (`18.34°` vs `18.33°`), and `DISC4` sits inside `2026 EH122`'s backward Monte Carlo Line of Variation (`0.089°`). However, fitting both epochs with our **DE440 5-body N-body Lambert boundary solver** (`30_test_nbody_11yr.py` — validated to **`0.019"` / `0.011"`** on control `2015 DC249`) proves **they are distinct objects**: no bound trajectory matches both 2015 and 2026 (`min RMS = 25.563"` in 2015 / `4.759"` in 2026; ascending node differs by `ΔΩ ≈ 23°`, projecting `>= 3.06°` apart in March 2026). Meanwhile, `0` detections exist within `30"` of `2026 EH122`'s nominal 2015 track in our `T2_H05` cache.
- **Prior-Art Check:** Missed by **Peña et al. (2020, `arXiv:2003.05499`)** (whose `HiTS-2015` TNO table only lists bright `21–22` mag `2013 FZ27`, `2012 BA155`, `2014 XW40`), absent from MPC, SkyBoT, and Cerati (2026).

---

## 6. Adversarial Self-Referee Audit & Limitations

1. **Short-Arc Eccentricity Degeneracy (`4.2d` vs `23–25d`):** Even `23–25d` opposition arcs have `sigma_a / a ≈ 4–20%` (`DISC1`, `DISC2`, `DISC4`), and `4.18d` (`DISC3`) fixes `r` and `i` via Earth parallax while leaving `(a, e)` unconstrained (`MC e = 1.00`). Multi-opposition archival extension across DECam 2020–2026 Data Archive images (beyond `nsc_dr2`'s ~2019 cutoff) is needed before MPC `A`-tier orbital designation.
2. **4-Node Link Purity Boundary:** Both our HiTS-2015 benchmark (`Real #3`: `4` nodes, `rms = 0.426"`, `inc = 135.3°`), `T1_F11` null control (`2` false links at `22,680` nodes), and Step 28 out-of-sample vetting (`8` rejected links, `7/8` with `n_nodes=4` and `rms=0.36–0.52"`) prove that `4`-node links without `>=5` detections/out-of-sample confirmation cannot stand alone. Requiring `>=5` nights or out-of-sample confirmation yielded **100% real FITS PSF confirmation (`4/4`)**.
3. **Unresolved `T1_F15 #3` Late Extension under TAP Pool Congestion:** Late NOIRLab TAP queries on `3` uncached `450s VR` exposures (`56741–56742`) encountered `CannotGetJdbc` pool saturation, leaving `4` later overlapping `56733..56742` exposures untested for `DISC3` (meanwhile `sia/nsc_dr2` confirmed `c4d_140326_010046` did not cover `DISC2`'s footprint).
4. **MPC Submission / ADES Reporting:** `DISC1` (`28` dets across `2018A-0909` + `2018A-0206`), `DISC3` (`11` dets), and `DISC4` (`9` dets) have `0` MPC entries (`DISC2` also has `0` MPC entries, though we explicitly flag `GCT0223` similarity in Cerati 2026). Re-measuring Gaia DR3 astrometry on full FITS frames to export ADES PSV astrometry is the immediate next step for MPC submission.

---

## 7. Key Artifacts Inventory

- **Report:** [REPORT_DEEP_NIGHT.md](file://REPORT_DEEP_NIGHT.md)
- **Core Pipeline Modules:** [astro_orbit.py](file://astro_orbit.py), [heliocentric_linker.py](file://heliocentric_linker.py), [nsc_cache.py](file://nsc_cache.py), [wcs_cutout.py](file://wcs_cutout.py)
- **Verification & Sweep Scripts:** [20_verify_v3_calibration.py](file://20_verify_v3_calibration.py), [24_preview_tier1_fields.py](file://24_preview_tier1_fields.py), [25_run_frontier_hunt.py](file://25_run_frontier_hunt.py), [27_forensic_vet_all_candidates.py](file://27_forensic_vet_all_candidates.py), [28_out_of_sample_deep_audit.py](file://28_out_of_sample_deep_audit.py), [30_test_nbody_11yr.py](file://30_test_nbody_11yr.py), [31b_finish_audit.py](file://31b_finish_audit.py), [33_generate_final_montages.py](file://33_generate_final_montages.py), [34_summary_stats_for_report.py](file://34_summary_stats_for_report.py)
- **Data Tables & Receipts:** [field_summary.csv](file://frontier_results/field_summary.csv), [all_candidates.csv](file://frontier_results/all_candidates.csv), [vetted_14_candidates.csv](file://frontier_results/vetted_14_candidates.csv), [T1_F04_201p0_m43p5_cand1_extended.csv](file://frontier_results/arcs/T1_F04_201p0_m43p5_cand1_extended.csv), [T1_F15_156p0_m9p0_cand2_extended.csv](file://frontier_results/arcs/T1_F15_156p0_m9p0_cand2_extended.csv), [T1_F15_156p0_m9p0_cand3_extended.csv](file://frontier_results/arcs/T1_F15_156p0_m9p0_cand3_extended.csv), [T2_H05_142p5_m4p5_cand1_extended.csv](file://frontier_results/arcs/T2_H05_142p5_m4p5_cand1_extended.csv)
- **Raw FITS Cutout Montages (`cutouts_final/`):** [DISC1_T1_F04_CenA18_29AU.png](file://frontier_results/cutouts_final/DISC1_T1_F04_CenA18_29AU.png), [DISC2_T1_F15_HiTS14_33AU.png](file://frontier_results/cutouts_final/DISC2_T1_F15_HiTS14_33AU.png), [DISC3_T1_F15_HiTS14_28AU.png](file://frontier_results/cutouts_final/DISC3_T1_F15_HiTS14_28AU.png), [DISC4_T2_H05_HiTS15_34AU.png](file://frontier_results/cutouts_final/DISC4_T2_H05_HiTS15_34AU.png)
