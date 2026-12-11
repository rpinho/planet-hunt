# DECam Archival Outer Solar System Recovery (`DISC1` and `2026 GM21`)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25075231.svg)](https://doi.org/10.5281/zenodo.25075231)

Independent raw-pixel search for high-inclination outer Solar System objects in archival Dark Energy Camera (DECam, Blanco 4 m, CTIO W84) exposures outside the standard DES footprint, using NOIRLab `nsc_dr2` source catalogs and direct FITS cutout verification.

## 1. `DISC1`: New 3-Opposition Scattered-Disk Object (`2015-2018`)

- **Arc:** 3 oppositions, 2015-06-08 to 2018-05-09 (2.916 yr), 33 DECam detections (W84)
- **Barycentric orbit (DE440):**
  - Semi-major axis `a = 72.087 +/- 0.025 AU`
  - Perihelion `q = 28.317 AU`, aphelion `Q = 115.857 AU`
  - Eccentricity `e = 0.6072`, inclination `i = 36.935 deg`, `Omega = 347.915 deg`
  - Orbital period `P ~ 612 yr`, absolute magnitude `H_r ~ 7.7-8.4` (~90-140 km diameter)
- **Astrometric residual:** `RMS = 0.1327"` across all 33 observations
- **Null control:** `2015-06-05` blank-sky check at the exact `2015-06-08` pixel coordinates yields `-0.1 sigma` (no static background source)
- **Catalog clearance:** zero matches in JPL SBDB (9,612 TNOs/Centaurs), MPC 30' cone, SkyBoT, Cerati (`|b_ecl| <= 30 deg`), or all 510 rows of `huangzs/decam-tno-candidates`
- **MPC submission:** accepted for processing (`2026-12-09T11:25:05.381_0000COM0`, 33/33 unique observation IDs assigned; file: [`mpc_DISC1.obs`](./mpc_DISC1.obs))

![DISC1 3D Orbit and DECam Cutouts](./disc1_solar_system_hero.png)

## 2. `2026 GM21` (`K26G21M`): 11.30-Year Archival Precovery

- A second multi-opposition DECam object found in the same off-ecliptic sweep (`DISC4`, 22 clean detections from 2015 to 2021) blindly predicted all 13 Vera C. Rubin Observatory 2026 detections of `2026 GM21` to `0.57"-0.73"`.
- **Joint 7-opposition arc (2015-2026, N = 35):** `a = 45.537 +/- 0.003 AU`, `q = 33.101 AU`, `e = 0.2731`, `i = 18.328 deg`, `RMS = 0.1018"`.
- **MPC submission:** accepted for processing (`2026-12-09T11:25:26.692_0000COM1`, 22/22 unique observation IDs assigned; file: [`mpc_DISC4_2026GM21.obs`](./mpc_DISC4_2026GM21.obs)).

## Files

- [`REFEREE_AND_PRECOVERY.md`](./REFEREE_AND_PRECOVERY.md): independent adversarial audit, DE440 orbit fits, multi-opposition recovery, and catalog clearance.
- [`REPORT_DEEP_NIGHT.md`](./REPORT_DEEP_NIGHT.md): initial off-ecliptic DECam sweep, null control, and synthetic injection-recovery benchmarks.
- [`mpc_DISC1.obs`](./mpc_DISC1.obs) and [`mpc_DISC4_2026GM21.obs`](./mpc_DISC4_2026GM21.obs): 80-column MPC astrometry files (exposure-midpoint corrected `MJD_mid = MJD-OBS + EXPTIME / 172800`).
- [`montage_DISC1_multiopp.png`](./montage_DISC1_multiopp.png) and [`montage_DISC4_2026GM21_multiopp.png`](./montage_DISC4_2026GM21_multiopp.png): raw FITS pixel montages across oppositions.

## Citation

> Pinho, R. (2026). *DECam Archival Off-Ecliptic Outer Solar System Discovery DISC1 (3-Opposition Scattered-Disk TNO, a = 72.09 AU) and 11.30-Year Precovery of 2026 GM21* (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.25075231 (Concept DOI: https://doi.org/10.5281/zenodo.25075230)
