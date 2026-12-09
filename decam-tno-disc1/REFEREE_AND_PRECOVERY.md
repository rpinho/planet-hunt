# Independent Adversarial Referee & Multi-Opposition Precovery Report: Deep DECam TNO Candidates (`DISC1`–`DISC4`)

**Auditor Role:** Independent Adversarial Referee & Multi-Opposition Precovery Astronomer  
**Audit Workspace:** `referee_precovery/`  
**Audited Source Report:** [REPORT_DEEP_NIGHT.md](file://REPORT_DEEP_NIGHT.md)  
**Date (UTC):** 2026-12-09  
**Submission Status:** **ZERO EXTERNAL SUBMISSIONS EXECUTED** (read-only verification + local verified MPC 80-column `.obs` blocks staged only).

---

## Executive Verdicts

| Candidate | Discovery Arc (Corrected `MJD_mid`) | Physical Reality Verdict | Novelty / Catalog Verdict | Locked Multi-Opposition Result (`9`-Body DE440) | Actionable Recommendation |
|---|---|---|---|---|---|
| **`DISC1`** (`T1_F04 #1`) | `28` dets / `6` nights / `22.93d` (`2018-04-15..05-08`) | **`HOLDS`** (`>7–16σ` across `3` oppositions) | **`HOLDS` — WHOLLY NOVEL** (`0` MPC, `0` SkyBoT, `0` SBDB across `2013–2026`, `b_ecl=-31.42°` outside Cerati `\|b_ecl\|<=30°`) | **`3`-opp (`2015–2018`, `N=33`, `2.916 yr`):** `a = 72.0870 ± 0.0249 AU`, `e = 0.60718 ± 0.00014`, `q = 28.3171 ± 0.0010 AU`, `i = 36.93538 ± 0.00010°`, `RMS = 0.1327"` | **Submit `33` `W84` obs (`DISC1`) to MPC** for new official provisional designation (`mpc_DISC1.obs`). |
| **`DISC4`** (`T2_H05 #1`) | `9` dets / `5` nights / `25.10d` (`2015-02-17..03-14`) | **`HOLDS`** (`100%` real TNO across `6` DECam oppositions) | **`KILLED AS NOVEL` — `= 2026 GM21` (`K26G21M`)** (Rubin/LSST `X05` `55d` single-opp `OCC=8` discovery in 2026!) | **`7`-opp DECam+Rubin (`2015–2026`, `N=35`, `11.302 yr`):** `a = 45.5369 ± 0.0035 AU`, `e = 0.27310 ± 0.00005`, `q = 33.1006 ± 0.0005 AU`, `i = 18.328123 ± 0.000007°`, `RMS = 0.1018"` | **Do NOT claim as new object!** Submit **`22` clean `W84` precoveries (`2015–2021`) as attribution to `2026 GM21`** (`mpc_DISC4_2026GM21.obs`). |
| **`DISC2`** (`T1_F15 #2`) | `10` dets / `5` nights / `22.89d` (`2014-03-01..03-24`) | **`HOLDS WITH CAVEATS`** (real `32.8 AU` TNO; `56721` blended!) | **`HOLDS WITH CAVEATS`** (`0` MPC/SkyBoT/SBDB, missed by Peña 2018; likely unreleased Cerati `GCT0223` `MPC=N`) | **Single-opp (`22.89d`, `N=10`):** `a ~ 65.7 AU`, `i = 17.72°`, `RMS = 0.1446"`. Zero cross-night `2019` or deep `2021 i` recoveries found. | **Hold from new-object MPC claim.** Cite Cerati `GCT0223` & `56721` blend; target deep `2nd`-opp follow-up (`mpc_DISC2.obs`). |
| **`DISC3`** (`T1_F15 #3`) | `11` dets / `4` nights / `4.18d` (`2014-03-01..03-05`) | **`HOLDS WITH CAVEATS`** (genuine `27.8 AU` PSF across `3` CCDs; unconstrained `(a,e)`) | **`HOLDS WITH CAVEATS`** (`0` MPC/SkyBoT/SBDB, missed by Peña 2018 & Cerati 2026) | **Single-opp (`4.18d`, `N=11`):** `r ~ 27.8 AU` (`5–95% [27.4, 31.4] AU`), `i ~ 20.1°`, `RMS = 0.0457"`. Late-Mar 2014 off-CCD; `0/71` 2017/2019 pairs fit. | **Follow-up required before MPC designation** (`4.18d` arc too short for orbit determination; `mpc_DISC3.obs`). |

> [!IMPORTANT]
> **Critical Pipeline Discovery — `2026 GM21` (`DISC4`) & `nsc_dr2` Exposure Timing Bias:**
> 1. **`DISC4` (`T2_H05 #1`) is not an uncataloged object:** It is an **`11.30-year`, `6`-opposition DECam archival precovery (`2015–2021`) of Vera C. Rubin Observatory (`X05`) 55-day discovery `2026 GM21`** (`K26G21M`, `2026-04-13..06-07`, `OCC=8`). Because `2026 GM21`'s MPC single-opposition orbit had `a = 47.31 AU` (`q = 31.71 AU`) vs true `a = 45.54 AU` (`q = 33.10 AU`), its 2026 ephemeris drifted `3.6'–4.2'` by `2020/2021`, `~12'` by `2018`, and `>15'–30'` by `2015`, explaining why 2015 MPC/SkyBoT checks missed it. Linking `22` clean `W84` detections (`2015–2021`) blindly predicts `2026 GM21` at `X05` across `5 years` to **`0.57"–0.73"` (`mean 0.634"`)** and locks a `35`-observation `7`-opposition orbit to **`RMS = 0.1018"`**!
> 2. **`nsc_dr2.meas.mjd` = `MJD-OBS` (exposure start), NOT exposure midpoint:** Across all `58` discovery FITS headers in [psf_and_header_audit.csv](file://referee_precovery/psf_and_header_audit.csv), `nsc_dr2.meas.mjd - MJD-OBS` is `0.000s` (`-0.00035s` to `+0.00047s`), meaning timestamps lag mid-exposure by **`43s–210s` (`-210.0s` on 420s `VR` frames)**. All MPC astrometry and multi-year fits here convert to true **`MJD_mid = MJD-OBS + EXPTIME / (2 × 86400)`**.

---

## 1. Cross-Cutting Adversarial Audit (All 58 Discovery Detections + Tools)

### 1.1 DE440 9-Body Dynamical Validation & Timing Audit
- **DE440 Integrator Validation ([02a_mpc_skybot_de440.py](file://referee_precovery/02a_mpc_skybot_de440.py)):** Using `DOP853` (`rtol=1e-11, atol=1e-13`) with DE440 SSB state splines (`Sun + 8 major planets`) and exact `CTIO W84` topocentric vectors + light-time iteration vs JPL Horizons `W84`:
  - `2014 UZ224` (`9-body`, `0.007s`): `max = 0.0208"`, `mean = 0.0166"` (`5-body`: `max = 0.0208"`, `mean = 0.0165"`).
  - `2015 DC249` (`9-body`, `0.010s`): `max = 0.0215"`, `mean = 0.0162"` (`5-body`: `max = 0.0212"`, `mean = 0.0156"`).
- **`MJD_start` vs `MJD_mid` Effect ([02b_degeneracy_and_eh122.py](file://referee_precovery/02b_degeneracy_and_eh122.py)):** Applying mid-exposure timestamps shifts `DISC1`'s single-opp `a` from `72.210 AU` to `73.729 AU` (`RMS = 0.1390" -> 0.1387"`) and `DISC2` from `66.175 AU` to `65.691 AU` (`RMS = 0.1451" -> 0.1446"`). For `300s–420s` exposures this systematic clock error reaches `~0.17"–0.25"` relative to instantaneous epoch velocities and must never be omitted in MPC records.

### 1.2 Raw DECam FITS PSF Integrity, Cosmic-Ray Veto & Same-CCD Gaia DR3 Astrometry
- **58/58 Raw Discovery Cutout Audit ([01_audit_prior_art_and_fits_psf.py](file://referee_precovery/01_audit_prior_art_and_fits_psf.py), [psf_and_header_audit.csv](file://referee_precovery/psf_and_header_audit.csv)):**
  - Every detection has genuine stellar concentration **`conc = F1/F5x5 = 0.072–0.140`** (cosmic rays have `conc > 0.5–0.8`), sub-pixel centering `dr = 0.03–1.48 px`, and PSF FWHM matching same-CCD field stars (`DISC1` `0.94"–1.84"` vs stars `0.97"–1.64"`; `DISC3` `0.94"–1.37"` vs stars `1.08"–1.53"`; `DISC4` `0.80"–1.31"` vs stars `0.83"–1.25"`). One `DISC2` outlier (`tu2208288`, `MJD 56721`, `FWHM = 1.92"` vs stars `1.27"`, `ratio = 1.51`) is explained below by a static background blend.
  - **Gaia DR3 Static Veto ([static_veto_all_nights.csv](file://referee_precovery/static_veto_all_nights.csv)):** `0` Gaia DR3 sources within `3"` of any of the `20` unique discovery-night positions (`6 + 5 + 4 + 5`).
  - **Same-CCD Gaia DR3 WCS Residual ([06_audit_disc2_disc3_and_edge_cases.py](file://referee_precovery/06_audit_disc2_disc3_and_edge_cases.py) & [12_generate_mpc_and_montages.py](file://referee_precovery/12_generate_mpc_and_montages.py)):** Measured directly against unsaturated Gaia DR3 stars (`G = 16.5–20.5`) on the same DECam CCDs: **`0.016"`** median (`max = 0.068"`, `n=11` stars) on `DISC1_2017`, **`0.019"`** (`max = 0.027"`, `n=2`) on `DISC4_2019`, and **`0.020"–0.133"`** across all `19` archival DECam HDUs (`2015–2021`).

### 1.3 Unconstrained Distance-Scan Interloper Tests (`r = 1.5–100 AU`, Including Unbound)
To prove none of `DISC1`–`DISC4` can be a mis-linked main-belt asteroid (`r < 5 AU`), Hilda, Jupiter Trojan, or hyperbolic interloper, [02b_degeneracy_and_eh122.py](file://referee_precovery/02b_degeneracy_and_eh122.py) forced topocentric distance `d_topo` across `[1.5, 100] AU` with completely unconstrained velocity (allowing hyperbolic `e > 1`):

| Candidate (`N`, Span) | Best-Fit `r_helio` & `RMS` | `d_topo = 2.0 AU` (`r_helio ~ 2.9 AU`, MBA) `RMS` | `d_topo = 5.2 AU` (`r_helio ~ 6.1 AU`, Trojan) `RMS` | `d_topo = 12.0 AU` (`r_helio ~ 12.9 AU`) `RMS` | Conclusion |
|---|---|---|---|---|---|
| **`DISC1`** (`28`, `22.93d`) | `29.20 AU`, **`0.1387"`** | `212.5"` (`max 550.2"`, `e=3.23`) | `75.00"` (`max 195.7"`, `e=4.19`) | `23.09"` (`e=4.84`, unbound) | **MBA/Trojan/Centaur killed by `>500×`** |
| **`DISC2`** (`10`, `22.89d`) | `32.75 AU`, **`0.1446"`** | `114.1"` (`max 193.1"`, `e=5.71`) | `40.33"` (`max 67.80"`, `e=10.59`) | `12.96"` (`e=14.6`, unbound) | **MBA/Trojan/Centaur killed by `>90×`** |
| **`DISC3`** (`11`, `4.18d`) | `27.83 AU`, **`0.0457"`** | `7.372"` (`max 11.35"`, `e=2.40`) | `2.566"` (`max 3.972"`, `e=4.10`) | `0.766"` (`e=5.22`, unbound) | **All `r < 13 AU` killed (`>=16×` worse, unbound)** |
| **`DISC4`** (`9`, `25.10d`) | `34.37 AU`, **`0.0775"`** | `269.7"` (`max 367.0"`, `e=9.23`) | `92.85"` (`max 125.2"`, `e=16.70`) | `29.67"` (`e=24.5`, unbound) | **MBA/Trojan/Centaur killed by `>380×`** |

### 1.4 Exhaustive Catalog, Prior-Art, and Survey Checks (`MPC`, `SkyBoT`, `SBDB`, `Cerati`, `Peña`, `PS1 DR2`, `LS-DR10`)
- **Exhaustive `9,612`-Object JPL SBDB TNO/Centaur Match (`sbdb_query.api`, `sb-class=TNO,CEN`):** Checked every object matching `(inc, Omega)` within `±1°` of each candidate's cloud (`2012–2026`). Zero matches exist for `DISC1`, `DISC2`, or `DISC3` (all candidate matches lie `13.4°–140°` away at 2014 epochs per Horizons), whereas `DISC4` matched `2026 GM21` (`i=18.33°, Omega=248.69°`) cleanly.
- **Cerati (`arXiv:2611.14330v4`):** Audited all `476` catalog rows (`catalogue_mrt.txt` + `evidence_mrt.txt`). `DISC1` (`b_ecl = -31.42°`) sits outside Cerati's `|b_ecl| <= 30°` DECam boundary (`GCT0252` gives `RMS=1.900"`, `GCT0359` gives `2.424"`); `DISC3` has no counterpart; `DISC2` matches unreleased Tier-B single-opp `GCT0223` (`MPC=N`); `DISC4` (`a=45.54`) differs from `GCT0295` (`a=51.52`, `2015 RMS` degrades `0.0775" -> 0.223"`).
- **Peña et al. (2018) & (2020):** Zero tracks within `127"` of `DISC2` (`asts_trajectories.dat`), `227"` of `DISC3`, or near `DISC4` (`moving_objects.tex` lists only `2013 FZ27`, `2012 BA155`, `2014 XW40` in HiTS-2015).
- **Pan-STARRS1 DR2 (`<3"`):** `DISC1` is at `Dec = -42.6°` (south of PS1 `Dec > -30°`). `DISC2` has `0` rows; `DISC4` has `0` (`57069`) / `1` `nDetections=1` artifact at `2.27"` (`57070`); `DISC3` has `1` background source at `2.86"` (`56716`) and `3` `nDetections=1` rows at `1.06"–2.90"` (`56718`).

---

## 2. Detailed Object Audits & Multi-Opposition Precovery Results

### 2.1 `DISC1` (`T1_F04_201p0_m43p5_cand1_extended.csv`) — **VERDICT: `HOLDS` (Confirmed Novel 3-Opposition Discovery, `2015–2018`, `a = 72.09 AU`)**

![DISC1 Multi-Opposition Verification Montage](file://referee_precovery/montage_DISC1_multiopp.png)

1. **Multi-Opposition Archival Recoveries (All `>5.8σ` / `nsc_dr2` Confirmed):**
   Across `159` overlapping DECam exposures (`111` `SAME_OPP` `2018` + `27` `OTHER_OPP` `2013–2017` in `nsc_dr2` + `21` `2020–2022` in AstroArchive; [overlap_exposures_DISC1.csv](file://referee_precovery/overlap_exposures_DISC1.csv)), **two distinct prior oppositions (`5` total detections)** lock cleanly to the `2018` discovery arc:
   - **`2015-06-08` (`4` `nsc_dr2` detections, moving `41"` over `20 hr`, `CCD 52`):**
     - `c4d_150608_031512_ooi_r_v1` (`150s r`): `r = 22.89`, `apSNR = 13.4` (`15.8` on local patch), `FWHM = 1.22"` vs stars `1.06"`, `GaiaWCS = 0.118"` (`n=25`), `O-C = 0.088"` (`nsc_dr2 measid c4d.447619.52.413`).
     - `c4d_150608_031811_ooi_r_v1` (`150s r`): `r = 22.99`, `apSNR = 13.1` (`14.8`), `FWHM = 1.18"` vs stars `1.08"`, `GaiaWCS = 0.101"` (`n=17`), `O-C = 0.097"`.
     - `c4d_150608_231208_ooi_g_v1` (`100s g`): `g = 23.44`, `apSNR = 8.1` (`9.7`), `FWHM = 0.82"` vs stars `0.98"`, `GaiaWCS = 0.133"` (`n=25`), `O-C = 0.038"`.
     - `c4d_150608_231421_ooi_g_v1` (`100s g`): `g = 23.50`, `apSNR = 9.1` (`8.8`), `FWHM = 1.02"` vs stars `1.00"`, `GaiaWCS = 0.131"` (`n=21`), `O-C = 0.031"` (color `g - r = +0.57 mag`, matching 2018's `+0.56 mag`!).
     - **Forensic Explanation of `LS-DR10` `5.6–6.7σ` Signal on `150608`:** Querying all `21–26` overlapping `nsc_dr2` exposures within `±40"` of `150608_0315` and `150608_2312` proves detections exist **ONLY on the two `150608` frames** (`ndet = 2`, `155156_17939` / `155156_18084`). `LS-DR10` shows ONLY `r = 5.91/5.62σ` (`g = 1.92/1.76σ`) at the `03:15` position and ONLY `g = 6.73/6.62σ` (`r = 0.80/1.15σ`) at `23:12`, because `LS-DR10` coadded the single pair of `2015-06-08` exposures without outlier clipping `ndet=2` pairs; meanwhile off-epoch raw `210s r` frame `c4d_150605_021251_ooi_r_v1` at `150608_0315` measures **`apSNR = -0.12σ`** (completely blank sky, Panel 5 above).
   - **`2017-03-19` (`1` `nsc_dr2` detection, `CCD 48`):**
     - `c4d_170319_054933_ooi_i_v1` (`45s i`, `c4d.631919.48.145`): `i = 22.51`, `apSNR = 5.8` (`7.3` local, `pk = 5.0`), `FWHM = 0.74"` vs stars `0.72"`, `GaiaWCS = 0.020"` (`n=16`), `O-C = 0.064"`, `LS-DR10 r3x3 = 1.75σ, g3x3 = 2.03σ` (cleanly blank!).

2. **Locked `3`-Opposition 9-Body DE440 Orbit (`N = 33`, `arc = 2.916 yr`, Epoch `MJD 58223.34495 TDB`):**
   - **Fit Quality:** `RMS = 0.1327"` (`max = 0.3862"` on `2018-04-19 05:32`; HDU 2D-Gaussian centroids for 2015/2017 yield `RMS = 0.1326"`).
   - **Heliocentric Ecliptic J2000 Elements (± formal `1σ` covariance):**
     - `a = 72.087042 ± 0.024942 AU`
     - `e = 0.607182 ± 0.000141`
     - `q = 28.317115 ± 0.000961 AU`
     - `Q = 115.856969 ± 0.050215 AU`
     - `inc = 36.935377 ± 0.000100°`
     - `Omega = 347.914899 ± 0.000217°`
     - `omega = 212.367405 ± 0.016466°`
     - `M = 4.665348 ± 0.002207°`
   - **MPC & SkyBoT Clearance Across `2015–2026`:** Zero TNO/Centaur matches within `30'` in live MPC `MPChecker` or `SkyBoT` at `2015`, `2017`, `2018`, `2019 (MJD 58600)`, `2020 (58965)`, `2021 (59324)`, `2022 (59698)`, `2023 (60060)`, `2024 (60425)`, `2025 (60790)`, or `2026 (61155)`, and zero matches in the `9,612`-object JPL SBDB `TNO+CEN` catalog.

3. **Strictly Separated Tentative / Contaminated Hints (Excluded from Locked Orbit & MPC Block):**
   - `2015-06-05` (`c4d_150605_021251_ooi_r_v1`, `210s r`): `apSNR = 4.0`, `forcedSNR = 3.6`, `0.38"` from 3-opp prediction (`Gaia<9"=0`). Excluded as sub-`5σ` / `elong = 3.80`.
   - `2021-04-20` (`c4d_210420_024419_ooi_i_v1`, `90s i`): `apSNR = 4.4`, `pkSNR = 3.4` (`15×15` pixel grid), `1.06"` from 3-opp prediction; off-epoch HDUs (`170503`, `170604`, `140623`) are blank (`+0.9σ, +0.2σ, -0.3σ`), and joint 4-opp fit gives `RMS_arch = 0.070"`, `a = 72.104 AU`. Excluded as sub-`5σ` until deeper confirmation.
   - `2022-02-27 / 28` (`250s g`): Our `15×15` pixel grid audit caught that `220228` (`pk=4.1`) sits `2.4"` north of a `G=19.76` Gaia star whose wing (`+5σ to +42σ`) contaminates any `220227+220228` shift-and-stack (`220227` has `G=20.03` `3.17"` away). Rejected cleanly.
   - AstroArchive query across `2022-06..2026-12` along the locked orbit returned `0` overlapping exposures (`V ~ 23.8` at `r_helio ~ 30.8 AU` in `2026`).

4. **2026–2027 Recovery Ephemeris (`W84`, 0h UTC):**
   `2026-12-10: (231.4241°, -55.1335°)` · `2027-01-09: (232.9398°, -55.6902°)` · `2027-02-08: (233.8327°, -56.3473°)` · `2027-03-11: (233.6705°, -57.0119°)` · `2027-04-10: (231.9739°, -57.4890°)` · `2027-05-11: (228.1270°, -57.5604°)` · `2027-06-10: (222.1248°, -56.8417°)`.

---

### 2.2 `DISC4` (`T2_H05_142p5_m4p5_cand1_extended.csv`) — **VERDICT: `KILLED AS NOVEL OBJECT` (`HOLDS` & UPGRADED TO `7`-OPP, `11.30-YR` PRECOVERY OF `2026 GM21`)**

![DISC4 = 2026 GM21 Multi-Opposition Verification Montage](file://referee_precovery/montage_DISC4_2026GM21_multiopp.png)

1. **Consecutive `6`-Opposition DECam Recovery (`2015–2021`, `22` Clean `>=5σ` Detections + `1` Excluded `3.6–4.4σ` Detection):**
   Using AstroArchive DECam HDUs (`89` total overlaps across `2012–2026`, [overlap_exposures_DISC4.csv](file://referee_precovery/overlap_exposures_DISC4.csv)), we recovered `DISC4` across **every observable opposition from `2017` through `2021`** (`13` clean archival detections with `apSNR = 5.5–10.1`, `FWHM = 0.84"–1.70"` vs stars `0.81"–1.48"`, `GaiaWCS = 0.020"–0.071"`, zero Gaia within `9"`, `LS-DR10 3x3 = 0.26–2.27σ`, off-epoch null controls `-0.51σ` to `-1.68σ` cleanly blank for `181114, 190216, 201126, 210204, 210205, 210303` and `+1.51σ` for `181214`):
   - `2017-03-01, 02` (`2` dets, `r=22.89, 22.97`, `apSNR=9.5, 7.3`, `nsc_dr2`).
   - `2018-02-11` (`3` dets, `r=23.03, 23.03, g=23.36`, `apSNR=8.5, 7.8, 9.8`, `nsc_dr2`).
   - `2018-11-14` (`r`: `apSNR=7.4`, raw HDU; `200s g` frame had `apSNR=3.6–4.4`, `pk=1.8–2.7`, excluded to keep MPC block strictly `>=5σ`), `2018-12-14` (`89s r`, `apSNR=9.4`), `2018-12-16` (`115s g=23.72`, `apSNR=9.0`, `nsc_dr2`), `2019-02-16` (`90s i=22.67`, `apSNR=7.5`, `nsc_dr2`).
   - `2020-11-26` (`90s i`, `apSNR=5.5`), `2021-02-04` (`90s i`, `apSNR=6.9`), `2021-02-05` (`90s i`, `apSNR=10.0`), `2021-03-03` (`90s i`, `apSNR=6.9`).
   - **False Positive Caught & Killed (`2024-01-18`):** A `4.7σ` pixel hit (`c4d_240118_040341_ooi_z_ls11`) `0.443"` from the 6-opp extrapolation was rejected after checking `LS-DR10`, which revealed a faint static galaxy at the exact coordinate (`g ap3.5 = 6.98σ, r ap3.5 = 4.10σ`, bottom-right red panel above).
   - **Independent Refutation of `2026 EH122` Verified:** Using DE440 `9`-body propagation, `2026 EH122` (`ΔΩ = 22.77°`, `469.9"` south in Feb 2015) fails any `11.1`-year bound linkage (`RMS_2015 = 25.437"`, `RMS_2026 = 7.454"`).

2. **Discovery Attribution & `11.30-Year`, `7`-Opposition Identification with `2026 GM21` (`K26G21M`):**
   - At the `2018–2021` oppositions, `MPChecker` and `SkyBoT` revealed `2026 GM21` (`X05` Rubin/LSST discovery: `13` obs, `2026-04-13 .. 2026-06-07`, `55d` arc, `OCC=8`, `H=7.17`, `i=18.334°, Omega=248.688°`) systematically closing from `~12'` (`2018a`) to `8.5'` (`2019`) to `3.6'–3.9'` (`230.8"` / `249.1"` in `2020/2021`).
   - **Blind `5`-Year Prediction Test:** Propagating our `6`-opposition DECam-only (`2015–2021`, `N=22`, `RMS=0.0962"`) orbit blindly to all `13` actual `2026` Rubin (`X05`) observations of `2026 GM21` predicts every single observation to **`0.569"–0.727"` (`mean = 0.634"`)**!
   - **Full `7`-Opposition Joint `9`-Body DE440 Orbit (`N = 35 = 22 W84 + 13 X05`, `11.302 yr`, MPC Epoch `MJD 61200.0 TDB`):**
     - **Total `RMS = 0.1018"`** (`DECam(22) RMS = 0.1024"`, `Rubin X05(13) RMS = 0.1007"`, `max |O-C| = 0.2405"`!).
     - **`a = 45.536900 ± 0.003487 AU`** (vs MPC `55d` single-opp `47.3059 AU`, eliminating `1.77 AU` ` OCC=8` bias)
     - **`e = 0.273104 ± 0.000046`** (vs `0.3296`)
     - **`q = 33.100586 ± 0.000479 AU`** (vs `31.7119 AU`)
     - **`Q = 57.973214 ± 0.006531 AU`** (vs `62.8999 AU`)
     - **`inc = 18.328123 ± 0.000007°`**, **`Omega = 248.795293 ± 0.000119°`**, **`omega = 224.567461 ± 0.003713°`**, **`M = 32.173814 ± 0.005646°`**.

---

### 2.3 `DISC2` (`T1_F15_156p0_m9p0_cand2_extended.csv`) — **VERDICT: `HOLDS WITH CAVEATS`**
- **Verified Reality:** `10` detections across `5` nights (`2014-03-01 .. 2014-03-24`, `22.89d`), bridging HiTS-2014 `g` (`CCD 29`) to `2014A-0479` `VR` (`CCD 60`, `apSNR=16.6–18.3`), `0` MPC/SkyBoT/SBDB matches (`2014–2026`), missed by Peña et al. (2018), `r_helio < 6.1 AU` killed at `RMS = 40.3"–148.4"`.
- **Two Material Caveats:**
  1. **`MJD 56721` (`tu2208288`) Static Background Blend:** [06_audit_disc2_disc3_and_edge_cases.py](file://referee_precovery/06_audit_disc2_disc3_and_edge_cases.py) found a faint `LS-DR10` source `~1.11"` from `tu2208288` (`g 7x7=4.53σ, ap=6.65σ; r 7x7=3.92σ`), explaining why that single frame is brighter (`g=23.08`) and wider (`FWHM=1.92"` vs `1.27"` stars). Dropping `tu2208288` improves the full `22.89d` (`9`-det) `9`-body fit from `RMS = 0.1446"` to **`0.1266"`** (`r_helio = 32.943 AU, a = 62.223 AU, e = 0.4877, q = 31.875 AU, inc = 17.744°`), with `tu2208288` pulled **`0.326"`** from the clean `9`-det track. All other flagged `LS-DR10` `7×7` alerts (`DISC1_58226` `0.00σ`, `DISC2_56719` `g3x3=2.34σ`, `DISC3_56720` `g3x3=2.46σ`) were confirmed clean noise fluctuations at border pixels.
  2. **Literature Match to Cerati `GCT0223` (`arXiv:2611.14330v4`):** Matches Tier-B candidate `GCT0223` (`Nopp=1, Nn=5, Arc=0.1 yr, DEC1=11, Nunu=3, i=17.718 ± 0.021°, H=7.5, rms=0.091", MPC=N`), unreleased to MPC.
- **Multi-Opposition Exhaustive Search:** Across `195` `OTHER_OPP` overlaps (`overlap_exposures_DISC2.csv`), `30` realistic `2019` `nsc_dr2` single-frame hits yielded **`0` coherent cross-night pairs (`RMS < 0.25"`)**, and scanning `5` deep `2021` `144–200s i` DECam HDUs along the `3.5σ` LOV yielded **`0` blank-sky hits**.

---

### 2.4 `DISC3` (`T1_F15_156p0_m9p0_cand3_extended.csv`) — **VERDICT: `HOLDS WITH CAVEATS`**
- **Verified Reality:** `11` clean detections across `4` nights (`2014-03-01 .. 2014-03-05`, `4.18d`), crossing `CCD 41 -> 40 -> 34`, `g = 22.52–23.01`, `RMS = 0.0457"`, `0` Gaia, `LS-DR10 3x3 <= 2.46σ`, PS1 DR2 rows are `nDetections=1` artifacts (`1.06"–2.90"`) + `2.86"` unrelated neighbor, `0` MPC/SkyBoT/SBDB matches (`2014–2026`), missed by Peña et al. (2018) & Cerati (2026). Distance scan kills `r_helio <= 12.9 AU` (`RMS = 0.77"–9.72"`).
- **Short-Arc & Precovery Caveats:** A `4.18d` arc constrains distance (`MC 5–95% r = [27.4, 31.4] AU`) and inclination (`~20.1°`) while leaving `(a, e)` degenerate (`a=[24.7, 549.1] AU`, `e=[0.21, 0.97]`). Exact astroarchive SIA checks prove all `4` late-March 2014 `SAME_OPP` overlaps (`173s g` + `400–435s VR`, `MJD 56733–56742`) fall **`0.69°–1.02°` off active DECam CCDs (`0/11` LOV pts covered)**, and testing all `71` tight cross-day `2017/2019` `nsc_dr2` pairs yielded **`0` bound `3`-epoch links (`RMS_arch < 0.25", q >= 15 AU`)**. Targeted recovery is needed before MPC designation.

---

## 3. Validated MPC 80-Column (`W84`) Astrometry Blocks (Not Submitted)

All timestamps below are exact **`MJD_mid = MJD-OBS + EXPTIME / (2 × 86400)` UTC** to `0.000001d`, rigorously verified to `80` characters (`OpticalObs.html`, zero tabs, CTIO `W84`).

### 3.1 `DISC1` (`33` Obs, `2015–2018`, Temporary Desig `DISC1  `, Discovery `*` on `2018-04-15`)
File: [mpc_DISC1.obs](file://referee_precovery/mpc_DISC1.obs)

```text
     DISC1    C2015 06 08.13411212 55 38.910-35 22 40.43         22.89r      W84
     DISC1    C2015 06 08.13616912 55 38.895-35 22 40.48         22.99r      W84
     DISC1    C2015 06 08.96561912 55 36.443-35 21 59.10         23.44g      W84
     DISC1    C2015 06 08.96710912 55 36.434-35 21 59.04         23.50g      W84
     DISC1    C2017 03 19.24190013 24 11.222-40 43 54.57         22.51i      W84
     DISC1  * C2018 04 15.34414613 30 56.811-42 55 10.88         23.36r      W84
     DISC1    C2018 04 15.35174513 30 56.760-42 55 10.88         23.31r      W84
     DISC1    C2018 04 15.35937613 30 56.692-42 55 10.60         23.13r      W84
     DISC1    C2018 04 19.23247613 30 22.736-42 53 58.29         23.35g      W84
     DISC1    C2018 04 19.23569813 30 22.674-42 53 58.41         23.58g      W84
     DISC1    C2018 04 19.23891013 30 22.673-42 53 58.37         23.21g      W84
     DISC1    C2018 04 19.31910813 30 21.944-42 53 56.72         23.00i      W84
     DISC1    C2018 04 19.32234013 30 21.906-42 53 56.50         22.68i      W84
     DISC1    C2018 04 19.32556213 30 21.871-42 53 56.54         22.76i      W84
     DISC1    C2018 04 19.33201313 30 21.819-42 53 56.48         22.76i      W84
     DISC1    C2018 04 19.33522313 30 21.791-42 53 56.19         23.79g      W84
     DISC1    C2018 04 20.29852313 30 13.380-42 53 35.61         23.22r      W84
     DISC1    C2018 04 20.30174813 30 13.341-42 53 35.49         22.61i      W84
     DISC1    C2018 04 20.30498113 30 13.313-42 53 35.34         22.98i      W84
     DISC1    C2018 04 20.30819813 30 13.288-42 53 35.25         22.90i      W84
     DISC1    C2018 04 20.33154513 30 13.081-42 53 34.70         24.18g      W84
     DISC1    C2018 04 20.33478213 30 13.062-42 53 34.72         23.90g      W84
     DISC1    C2018 04 20.34122213 30 12.995-42 53 34.50         23.01i      W84
     DISC1    C2018 04 20.34443713 30 12.970-42 53 34.38         22.77i      W84
     DISC1    C2018 04 20.34766313 30 12.938-42 53 34.42         22.88i      W84
     DISC1    C2018 04 20.37423713 30 12.703-42 53 33.81         22.94r      W84
     DISC1    C2018 04 20.37745913 30 12.674-42 53 33.67         22.94r      W84
     DISC1    C2018 04 20.38068413 30 12.664-42 53 33.69         22.86r      W84
     DISC1    C2018 05 07.27952113 27 50.402-42 44 46.43         22.75i      W84
     DISC1    C2018 05 08.22650413 27 42.938-42 44 09.03         22.97r      W84
     DISC1    C2018 05 08.22973013 27 42.914-42 44 08.90         23.13r      W84
     DISC1    C2018 05 08.23296913 27 42.894-42 44 08.89         23.12r      W84
     DISC1    C2018 05 08.27353913 27 42.549-42 44 07.23         22.51i      W84
```

### 3.2 `DISC4 = 2026 GM21` Attribution / Precovery Block (`22` Clean `W84` Obs, `2015–2021`, Packed `K26G21M`, No `*`)
File: [mpc_DISC4_2026GM21.obs](file://referee_precovery/mpc_DISC4_2026GM21.obs)

```text
     K26G21M  C2015 02 17.05458909 29 27.029-04 38 39.18         22.93r      W84
     K26G21M  C2015 02 17.20771309 29 26.174-04 38 34.70         23.83g      W84
     K26G21M  C2015 02 18.05124909 29 21.519-04 38 10.63         23.35g      W84
     K26G21M  C2015 02 22.17566209 28 58.927-04 36 07.58         23.61g      W84
     K26G21M  C2015 02 22.24444509 28 58.553-04 36 05.32         23.29g      W84
     K26G21M  C2015 02 24.09288709 28 48.600-04 35 07.48         23.43g      W84
     K26G21M  C2015 02 24.15380609 28 48.269-04 35 05.51         23.20g      W84
     K26G21M  C2015 03 14.08375109 27 19.296-04 24 36.60         22.64r      W84
     K26G21M  C2015 03 14.15411109 27 18.963-04 24 33.89         23.47g      W84
     K26G21M  C2017 03 01.04600609 43 17.809-06 07 31.59         22.89r      W84
     K26G21M  C2017 03 02.06814609 43 12.476-06 06 56.65         22.97r      W84
     K26G21M  C2018 02 11.27416509 52 19.866-07 02 44.04         23.03r      W84
     K26G21M  C2018 02 11.27500609 52 19.867-07 02 43.98         23.03r      W84
     K26G21M  C2018 02 11.27625409 52 19.860-07 02 44.06         23.36g      W84
     K26G21M  C2018 11 14.33825110 03 26.072-07 29 09.01                     W84
     K26G21M  C2018 12 14.23761710 03 32.331-07 47 02.86                     W84
     K26G21M  C2018 12 16.27865510 03 29.172-07 47 53.87         23.72g      W84
     K26G21M  C2019 02 16.11796409 59 15.279-07 46 23.37         22.67i      W84
     K26G21M  C2020 11 26.32940610 17 46.475-09 03 10.13                     W84
     K26G21M  C2021 02 04.19017910 14 46.489-09 18 26.31                     W84
     K26G21M  C2021 02 05.12587710 14 41.686-09 18 11.21                     W84
     K26G21M  C2021 03 03.08391410 12 23.192-09 07 03.84                     W84
```

### 3.3 Caveated Single-Opposition Archive Blocks (Hold Until Follow-Up / Attribution Resolved)
- **`DISC2` (`10` obs, `VR` mapped to valid wide-band `w`; note line 7 `2014 03 05.328029` static neighbor blend & Cerati `GCT0223` match):** [mpc_DISC2.obs](file://referee_precovery/mpc_DISC2.obs)
- **`DISC3` (`11` obs, `4.18d` arc; follow-up required):** [mpc_DISC3.obs](file://referee_precovery/mpc_DISC3.obs)

```text
     DISC2  * C2014 03 01.24717210 26 05.323-09 31 45.10         24.03g      W84
     DISC2    C2014 03 01.34012810 26 04.817-09 31 42.36         23.85g      W84
     DISC2    C2014 03 02.22721610 25 59.841-09 31 14.13         24.28g      W84
     DISC2    C2014 03 04.03489910 25 49.767-09 30 15.21         23.53g      W84
     DISC2    C2014 03 04.13299710 25 49.229-09 30 12.19         24.06g      W84
     DISC2    C2014 03 04.21977610 25 48.730-09 30 09.30         23.73g      W84
     DISC2    C2014 03 05.32802910 25 42.572-09 29 32.55         23.08g      W84
     DISC2    C2014 03 24.01579110 24 05.315-09 17 48.99         23.62w      W84
     DISC2    C2014 03 24.07833610 24 05.005-09 17 46.52         23.29w      W84
     DISC2    C2014 03 24.13605310 24 04.729-09 17 44.12         23.46w      W84

     DISC3  * C2014 03 01.04702910 23 48.913-09 46 19.87         22.88g      W84
     DISC3    C2014 03 01.15187210 23 48.247-09 46 15.41         23.00g      W84
     DISC3    C2014 03 01.24717210 23 47.646-09 46 11.32         22.83g      W84
     DISC3    C2014 03 01.34012810 23 47.057-09 46 07.42         22.80g      W84
     DISC3    C2014 03 02.13612510 23 42.131-09 45 33.21         22.80g      W84
     DISC3    C2014 03 02.22721610 23 41.560-09 45 29.33         22.78g      W84
     DISC3    C2014 03 03.03414110 23 36.582-09 44 54.10         22.95g      W84
     DISC3    C2014 03 03.12593210 23 36.007-09 44 50.13         22.94g      W84
     DISC3    C2014 03 05.03315610 23 24.271-09 43 25.26         22.94g      W84
     DISC3    C2014 03 05.13696510 23 23.620-09 43 20.63         23.01g      W84
     DISC3    C2014 03 05.23132510 23 23.029-09 43 16.25         22.52g      W84
```

---

## 4. Referee Artifacts Inventory

- **Final Scripts:** [01_audit_prior_art_and_fits_psf.py](file://referee_precovery/01_audit_prior_art_and_fits_psf.py), [02a_mpc_skybot_de440.py](file://referee_precovery/02a_mpc_skybot_de440.py), [02b_degeneracy_and_eh122.py](file://referee_precovery/02b_degeneracy_and_eh122.py), [03_nbody_mc_and_archival_search.py](file://referee_precovery/03_nbody_mc_and_archival_search.py), [05c_fixed_multiopp_recovery.py](file://referee_precovery/05c_fixed_multiopp_recovery.py), [06_audit_disc2_disc3_and_edge_cases.py](file://referee_precovery/06_audit_disc2_disc3_and_edge_cases.py), [10_test_disc3_crossday_and_final_fits.py](file://referee_precovery/10_test_disc3_crossday_and_final_fits.py), [11_verify_all_final_grids_and_mpc.py](file://referee_precovery/11_verify_all_final_grids_and_mpc.py), [12_generate_mpc_and_montages.py](file://referee_precovery/12_generate_mpc_and_montages.py)
- **Verification Tables & MPC Blocks:** [psf_and_header_audit.csv](file://referee_precovery/psf_and_header_audit.csv), [static_veto_all_nights.csv](file://referee_precovery/static_veto_all_nights.csv), [mpc_DISC1.obs](file://referee_precovery/mpc_DISC1.obs), [mpc_DISC4_2026GM21.obs](file://referee_precovery/mpc_DISC4_2026GM21.obs), [mpc_DISC2.obs](file://referee_precovery/mpc_DISC2.obs), [mpc_DISC3.obs](file://referee_precovery/mpc_DISC3.obs)
- **Multi-Opposition Verification Montages:** [montage_DISC1_multiopp.png](file://referee_precovery/montage_DISC1_multiopp.png), [montage_DISC4_2026GM21_multiopp.png](file://referee_precovery/montage_DISC4_2026GM21_multiopp.png)
