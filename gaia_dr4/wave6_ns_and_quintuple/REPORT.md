# Gaia DR4 Wave 6 Discovery Report

**Date:** 2026-12-08 (UTC)  
**Toolkit:** `tools/gaia_kit/` (SQLite-cached ESA Gaia DR4 TAP + exhaustive Dec 2026 Zenodo archive/attachment scanner + multi-catalog vetting)  
**Status:** Independently audited (`REFEREE_W6.md`) with all mandatory referee revisions incorporated.

---

## Executive Summary

A two-track Gaia DR4 search combined with an exhaustive prior-art audit across **213 Nov/Dec 2026 Gaia DR4 Zenodo records** (**1,553 attachments**, **6,666 archive members** inside `.zip`/`.tar.gz` bundles), arXiv, GitHub, SIMBAD, WDS, Tokovinin MSC, and El-Badry+21 yields **two unclaimed, high-significance Gaia DR4 discoveries**:

1. **Discovery 1: Unclaimed 275 pc Eccentric Dark Compact Companion Candidate (`Gaia DR4 7785921009746688` / `UCAC4 489-004327` / `TIC 365337870`):**
   - Joint astrometric + spectroscopic `AstroSpectroSB1` orbit (`significance = 259.0`, `gof = -0.265`, `flags = 0`, `45` RV epochs, `604` AL astrometric obs; independently recovered in `gaiadr4.rvs_two_body_orbit` across `47` transits) with `P = 1761.23 ± 1.99 d` (4.82 yr, shorter than the 5.5 yr DR4 baseline), high eccentricity `e = 0.7288 ± 0.0028`, and inclination `i = 116.22 ± 0.15°`.
   - Direct dynamical companion mass **`M_2 = 1.395 ± 0.058 M_sun`** (`[1.336, 1.452] M_sun`, 1σ) around a metal-rich, slightly evolved late-MS/turnoff G star (`M_1 = 1.121 ± 0.053 M_sun`, `ap_rvs` `Teff = 5695 ± 18 K`, `logg = 4.02 ± 0.03`, `[M/H] = +0.29 ± 0.01`, `A_G = 0.39 mag`, `d = 274.87 ± 0.79 pc`).
   - Model-independent photocenter-to-primary semi-major axis ratio **`a_0 / a_1 = 0.9817 ± 0.0225`** (`fluxratio = 0.020 ± 0.013`), ruling out a single luminous MS star (`>100σ`) and any MS+MS inner binary at **`10.7σ`** (`M_1 = 1.121 M_sun`, `A_G = 0.39`), **`6.5σ`** (`M_1 = 0.95 M_sun`), and **`4.8σ`** (`M_1 = 0.85 M_sun`). Surviving dark-companion interpretations are a single neutron star (primary hypothesis), a tight double-WD inner binary, a tight `WD + M-dwarf` inner binary (e.g., `0.90 + 0.49 M_sun`, `l = 0.014`), or a near-Chandrasekhar ultra-massive WD.
   - Invisible to all Gaia DR3 compact-object searches (DR3 only had an aliased `1.765 d` SB1 + acceleration). **Zero prior claims** found across all 213 Zenodo records (source ID and all aliases), arXiv, and GitHub.

2. **Discovery 2: Unclaimed 5-Star `(2+1)+2` Compact Hierarchical M-Dwarf Quintuple at 59.3 pc (`LDS 690` = `Gaia DR4 6426914196162971648` + `Gaia DR4 6426914196162971264`):**
   - Previously cataloged only as a 1920 Luyten 2-star visual double (`WDS 19549-6726`, `sep = 11.863"` = 703.2 AU) with **zero** entries in Tokovinin's Multiple Star Catalog (MSC) and only 1 to 2 SIMBAD references (`PM*`).
   - Gaia DR4 reveals **Subsystem A (`6426914196162971648`, 0 DR3 NSS solutions)** as a double-confirmed compact astrometric+spectroscopic M-dwarf triple (`OrbitalAlternativeMultiple`, `strict_sample = true` in `k2_a0`, `dbic_k1 = 375.8`, `P_in = 88.261 ± 0.056 d`, `P_out = 1974.0 ± 31.9 d`, `sig = 30.0`, `flags = 0`, independently confirmed by `SB1` at `P = 88.474 ± 0.113 d`, `K_1 = 10.09 ± 0.55 km/s`, `88` RV obs), paired at 703.2 AU with **Subsystem B (`6426914196162971264`)**, an M-dwarf binary whose cleaner primary solution is `OrbitalAlternative` (`flags = 0`, `sig = 29.74`, `strict_sample = true` in `k1_a0`, `tier = T1`, `P = 68.325 ± 0.023 d`, `e = 0.582 ± 0.031`; preferred over `Orbital` which carries `flags = 54606145481867264` and `gof = 7.04`) and is also independently confirmed spectroscopically in `gaiadr4.rvs_two_body_orbit` (`79` transits, `P = 68.289 ± 0.024 d`, `e = 0.571 ± 0.032`, `K_1 = 13.47 ± 2.93 km/s`). Both inner binaries are therefore doubly confirmed by astrometry and spectroscopy.
   - Physical association and gravitational binding confirmed in 6D: `0.41σ` parallax match (`16.8740` vs `16.8634 mas`), `0.10σ` RV match (`+29.96` vs `+30.26 km/s`), and comoving proper motion (`ΔPM = 5.165 mas/yr`, `Δv_tan = 1.452 km/s < v_esc = 1.765 km/s`, ratio `0.823`). **Zero prior multiplicity claims** found in MSC, arXiv, GitHub, or any of the 213 Nov/Dec 2026 Zenodo records.

---

## Prior-Art Audit (Exhaustive Dec 2026 Zenodo + arXiv + GitHub + Catalogs)

Using `deep_prior_art.py` (built on `gaia_kit.cache.SQLiteCache`), I paginated all Nov/Dec 2026 Zenodo records matching `"Gaia DR4"`, `Gaia DR4`, and `gaiadr4` (`213` unique records) and scanned metadata plus all `.csv`, `.tsv`, `.json`, `.txt`, `.dat`, `.md`, `.tex`, `.py`, `.zip`, and `.tar.gz` attachments (`1,553` attachments, `6,666` archive members; `96` oversized >50 MB files skipped).

### Eliminated Candidates (Caught by Prior-Art Audit)
| Source ID | Class | Reason Eliminated |
| --- | --- | --- |
| `1106573382943852032`, `2350600421024487680`, `6012744383779376640` | Dark companion | Found inside `.zip` tables of Zenodo [24805011](https://zenodo.org/records/24805011) (2026-12-04) |
| `343331100005596800` | Dark companion | Found in Zenodo [24905796](https://zenodo.org/records/24905796) (2026-12-06) |
| `5446310318525312768`, `1522897482203494784` | Dark companion | Previously published in Gaia DR3 dark-remnant arXiv literature |
| `6706374111666408960` | Dark companion | SIMBAD `HD 165353` (`G5/8(III)(+F)`, 7 refs), DR3 `AstroSpectroSB1`, DR4 `flags = 2^56` |
| `6587386200247355520` + `6587386917506484480` | 5-star quintuple | Listed on GitHub (`tyc7188-gaia-dr4-search`) |

### Clean Finalists Verification
| Target / Alias | Zenodo (213 recs / 6,666 archive files) | arXiv / GitHub / Web | SIMBAD | WDS / MSC / EB21 |
| --- | --- | --- | --- | --- |
| `7785921009746688` | **0 hits** | **0 hits** | `UCAC4 489-004327` (`SB*`, 1 ref = DR3 NSS) | None / None / None |
| `UCAC4 489-004327`, `TIC 365337870`, `03072792+0741266` | **0 hits** | Catalog entries only | Same | Same |
| `6426914196162971648` + `6426914196162971264` | 0 astrophysics claims *(raw 100-pc VR dump [24948677](https://zenodo.org/records/24948677) `StarGateDemoData[1].csv` only)* | **0 hits** | `UCAC4 113-130580` (`PM*`, 2 refs); `Gaia DR3 ...1264` (`PM*`, 1 ref) | WDS `19549-6726` (`LDS 690`, 2-star pair only) / **MSC: None** / EB21: None |
| `LDS 690`, `19549-6726`, `TIC 396167203`, `TIC 396167205` | **0 hits** | Catalog entries only | Same | Same |

---

## Discovery 1: `Gaia DR4 7785921009746688` (`UCAC4 489-004327` / `TIC 365337870`)

### 1.1 Gaia DR4 Astrometry, Photometry, Spectroscopy & Quality Diagnostics
| Parameter | Value | Notes |
| --- | --- | --- |
| Gaia DR4 `source_id` | `7785921009746688` | Identical to DR3 `source_id` |
| ICRS Coordinates (J2017.5) | `RA = 46.866399°`, `Dec = +7.690658°` | Galactic `(l, b) = (171.24°, -42.08°)` |
| Orbital Parallax / Distance | `3.6381 ± 0.0104 mas` / **`274.87 ± 0.79 pc`** | `plx / e_plx = 348.2` (single-star 5p `plx = 2.049 ± 0.201 mas`, `ruwe = 11.85` is corrupted by the 4.82 yr orbit, biasing `distance_gspphot` to `583 pc`) |
| Proper Motion | `(+6.271 ± 0.017, -6.575 ± 0.008) mas/yr` | Orbital solution |
| Gaia Photometry & Extinction | `G = 11.821`, `BP - RP = 1.034`, `A_G = 0.388 mag` (`E(BP-RP) = 0.192`) | Dereddened `M_G,0 = 4.237`, `(BP - RP)_0 = 0.842` (unreddened `M_G = 4.625`); local 1° field stars at `255–320 pc` confirm `A_G = 0.26–0.78 mag` (median `~0.42 mag`) |
| Gaia DR4 `ap_rvs` (`gspspec_ann`) | **`Teff = 5695 ± 18 K`**, **`logg = 4.02 ± 0.03`**, **`[M/H] = +0.29 ± 0.01`** | Metal-rich, slightly evolved late-MS / turnoff G star (`L ≈ 1.50 L_sun`, `R ≈ 1.26 R_sun`; `gspspec_calib`: `5550 K`, `3.79`, `+0.49`) |
| `BP/RP` Excess Factor `C` | `1.3145` | Matches local DR4 single stars at `BP-RP ≈ 1.0` (`1.307–1.338`; DR3 `C* = -0.003`) |
| `ipd_frac_multi_peak` / `blended` | `0` / `0` | `fraction_double_lined = 0.0`, `rv_assumed_sb2 = false`; `ipd_gof_harmonic_amplitude = 0.8796` matches local DR4 single stars (`0.65–1.01`, median `0.86`) |
| `rvs_spec_sig_to_noise` | `68.06` | High-S/N RVS spectra |
| Gaia DR4 `<20"` Neighbors | **`0`** | Completely isolated field |
| DR3 NSS Status | `SB1` (`P = 1.765 d`, `sig = 10.1`), `Acceleration9` (`sig = 29.7`), `ruwe = 9.75`, `nss = 3` | Aliased short-period DR3 SB1 + acceleration |

### 1.2 Multi-Wavelength Photometry (Zero UV or IR Excess)
| Survey | Identifier | Photometry | Diagnostic |
| --- | --- | --- | --- |
| 2MASS (`II/246/out`) | `03072792+0741266` | `J = 10.525 ± 0.024`, `H = 10.178 ± 0.034`, `K = 10.063 ± 0.020` (`AAA`) | `J - K = 0.462` (normal G star) |
| AllWISE (`II/328/allwise`) | `J030727.92+074126.4` | `W1 = 10.005 ± 0.023`, `W2 = 10.038 ± 0.019`, `W3 = 10.075 ± 0.072` | `W1 - W2 = -0.033`, `K - W1 = +0.058` (no IR excess) |
| GALEX AIS (`II/335/galex_ais`) | None within `8"` | Non-detection | No UV excess (rules out hot WD or hot B/A companion) |
| TIC v8.2 (`IV/39/tic82`) | `TIC 365337870` | `Tmag = 11.272` | Note: TIC v8.2 photometric `Teff = 6661 K` is superseded by Gaia DR4 `ap_rvs` spectroscopy (`5695 K`, `logg = 4.02`, `[M/H] = +0.29`) |

### 1.3 Gaia DR4 `AstroSpectroSB1` Orbit & Derived Physical Parameters
| Parameter | Value | Source / Derivation |
| --- | --- | --- |
| `solution_type` / `flags` | `AstroSpectroSB1` / `0` | `gaiadr4.nss_two_body_orbit` |
| `significance` / `gof` | **`259.03`** / **`-0.265`** | Clean joint fit (`604` AL obs, `45` RV obs, `astrometric_jitter = 0.0176 mas`) |
| Independent `rvs_two_body_orbit` | `P = 1766.6 ± 3.3 d`, `e = 0.7195 ± 0.0038`, `K_1 = 16.63 ± 0.83 km/s` | Independently recovered across `47` combined RVS transits (`i = 115.50 ± 0.20°`) |
| Orbital Period `P` | **`1761.225 ± 1.989 d`** (`4.822 ± 0.005 yr`) | Shorter than DR4 5.5-yr baseline |
| Eccentricity `e` | **`0.72879 ± 0.00283`** | High eccentricity (NS natal-kick regime) |
| Inclination `i` | **`116.217 ± 0.155°`** (`sin i = 0.8971`) | `Ω = 96.965 ± 0.147°`, `ω = 195.899 ± 0.280°` |
| RV Semi-Amplitude `K_1` | **`17.416 ± 0.380 km/s`** | `γ = +65.574 ± 0.222 km/s` |
| Photocenter Semi-Major Axis `a_0` | **`7.6861 ± 0.0297 mas`** | Direct astrometric orbit |
| Spectroscopic Mass Function `f(M)` | **`0.3095 ± 0.0208 M_sun`** | $P K_1^3 (1-e^2)^{3/2} / (2\pi G)$ |
| Primary Semi-Major Axis `a_1` | **`2.152 ± 0.048 AU` (`7.829 ± 0.177 mas`)** | Model-independent: $P K_1 \sqrt{1-e^2}/(2\pi \sin i)$ |
| Photocenter Ratio `a_0 / a_1` | **`0.9817 ± 0.0225`** | Model-independent (`1.000` = completely dark) |
| Gaia DR4 `nss_masses` `M_1` | `1.121 [+0.052/-0.053] M_sun` | `IsocLum_A0map_MHspec` (uses orbital parallax `3.6381 mas`) |
| Gaia DR4 `nss_masses` `M_2` | **`1.395 [+0.057/-0.059] M_sun`** | 1σ range `[1.336, 1.452] M_sun` |
| Gaia DR4 `nss_masses` `fluxratio` | **`0.0202 [+0.0133/-0.0131]`** (`[0.007, 0.034]`) | Companion contributes `< 3.4%` of G-band flux (direct MC unrestricted `l = 0.0101 ± 0.0127`, 95% upper limit `0.031`) |

### 1.4 Primary Mass Sensitivity, Inner-Binary Exclusion & Nature of the Dark Companion
Because `a_1` and `f(M)` are model-independent, I evaluate `M_2(M_1)` and the minimum-luminosity equal-mass MS+MS inner binary (`M_2/2 + M_2/2`, Pecaut & Mamajek 2013/2022) across the full plausible range of primary masses with realistic extinction `A_G = 0.39 mag` (and `A_G = 0` for comparison):

| Assumed `M_1` (`M_sun`) | Derived `M_2` (`M_sun`) | `q = M_2/M_1` | `r_peri` (AU) | Equal-mass MS+MS (`M_2/2 + M_2/2`) | `l` (`A_G = 0.39`) | `a_0 / a_1` (`A_G = 0.39`) | Exclusion vs `0.982 ± 0.0225` | `a_0 / a_1` (`A_G = 0`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `0.850` | `1.228` | `1.44` | `0.988` | `0.614 + 0.614` | `0.080` | `0.874` | **`4.8σ`** | `0.825` (`7.0σ`) |
| `0.950` | `1.291` | `1.36` | `1.013` | `0.646 + 0.646` | `0.105` | `0.835` | **`6.5σ`** | `0.774` (`9.2σ`) |
| `1.050` | `1.352` | `1.29` | `1.037` | `0.676 + 0.676` | `0.138` | `0.784` | **`8.8σ`** | `0.707` (`12.2σ`) |
| **`1.121` (Gaia DR4)** | **`1.395`** | **`1.24`** | **`1.053`** | **`0.697 + 0.697`** | **`0.168`** | **`0.741`** | **`10.7σ`** | **`0.651` (`14.7σ`)** |

- **Single MS companion ruled out (`>100σ`):** A `1.395 M_sun` F4V star has $M_G \approx 3.1$, which would be ~3 to 4× brighter than the primary, completely incompatible with `fluxratio = 0.020 ± 0.013` and `a_0 / a_1 = 0.9817 ± 0.0225`.
- **Inner MS+MS binary ruled out (`10.7σ` at `M_1 = 1.121 M_sun`, `6.5σ` at `0.95 M_sun`, `4.8σ` at `0.85 M_sun`):** For fixed total mass `M_2`, an equal-mass MS+MS pair is the minimum-luminosity MS+MS configuration. At `M_1 = 1.121 M_sun` with realistic extinction `A_G = 0.39 mag` (`M_G,0 = 4.24`), two `0.697 M_sun` K5V stars (`M_G,pair = 6.17`) contribute `l = 0.168`, pulling `a_0 / a_1` down to `0.741` (**`10.7σ`** tension; `14.7σ` if `A_G = 0`). Lowering `M_1` lowers `M_2` and makes the hypothetical K/M pair fainter (smaller `l`), which reduces the tension, yet an MS+MS inner binary remains ruled out at **`6.5σ`** for `M_1 = 0.95 M_sun` and **`4.8σ`** even at the extreme `M_1 = 0.85 M_sun` lower bound.
- **Astrophysical interpretation & surviving dark-companion alternatives:** The combination of `M_2 = 1.395 ± 0.058 M_sun`, `P = 4.82 yr`, high eccentricity `e = 0.729`, and `< 2%` optical flux places `Gaia DR4 7785921009746688` squarely in the El-Badry et al. (2024) wide eccentric **neutron star binary** population. Three dark-companion alternatives survive the current Gaia DR4 + photometry constraints and should be tested with follow-up observations:
  1. **Single neutron star (`~1.35–1.45 M_sun`)** (primary hypothesis).
  2. **Tight double-WD inner binary** (e.g., `0.70 + 0.70 M_sun`, `P_in < 50 d` for dynamical stability inside `r_peri = 1.05 AU`; completely dark, `l < 0.001`).
  3. **Tight `WD + M-dwarf` inner binary** (e.g., `0.90 M_sun` WD + `0.49 M_sun` M1V star gives `l = 0.014` at `A_G = 0.39`, or `1.00 M_sun` WD + `0.40 M_sun` M2V gives `l = 0.003`), which is fully consistent with `fluxratio = 0.020 ± 0.013`.
  4. **Near-Chandrasekhar single ONe/CO white dwarf** (if `M_1` lies toward `0.95–1.05 M_sun`, giving `M_2 = 1.29–1.35 M_sun`).
  High-resolution optical/NIR spectroscopy (to refine `Teff`, `logg`, `[Fe/H]`, `A_V`, and `M_1`, and check for faint M-dwarf TiO/NIR lines) plus UV/X-ray/radio follow-up can distinguish these four cases.

---

## Discovery 2: `LDS 690` (`Gaia DR4 6426914196162971648` + `6426914196162971264`): 5-Star `(2+1)+2` M-Dwarf Quintuple at 59.3 pc

### 2.1 Component Astrometry, Photometry & 6D Association
| Parameter | Subsystem A (`Aa + Ab + Ac`) | Subsystem B (`Ba + Bb`) | Comparison / Match |
| --- | --- | --- | --- |
| Gaia DR4 `source_id` | `6426914196162971648` | `6426914196162971264` | `sep = 11.863"` (**703.2 AU**) |
| Aliases | `UCAC4 113-130580`, `TIC 396167203` | `UCAC4 113-130579`, `TIC 396167205` | `WDS 19549-6726` (`LDS 690`) |
| ICRS (RA, Dec) | `(298.736494°, -67.400582°)` | `(298.736008°, -67.403872°)` | Galactic `(328.47°, -30.97°)` |
| Parallax / Distance | `16.8740 ± 0.0180 mas` (`59.26 pc`) | `16.8634 ± 0.0188 mas` (`59.30 pc`) | **`Δplx = 0.0106 mas` (`0.41σ`)** |
| Proper Motion (mas/yr) | `(-38.952, +121.478)` | `(-35.994, +117.244)` | `ΔPM = 5.165 mas/yr` (`Δv_tan = 1.452 km/s < v_esc = 1.765 km/s`) |
| Radial Velocity (km/s) | `+29.96 ± 0.36` (`RVS S/N = 80.2`) | `+30.26 ± 2.89` (`RVS S/N = 26.2`) | **`ΔRV = 0.30 km/s` (`0.10σ`)** |
| Gaia Photometry | `G = 12.867`, `BP-RP = 2.300`, `C = 1.530` | `G = 14.386`, `BP-RP = 2.657`, `C = 1.598` | Both M dwarfs; `blended = 0`, `IPD_mp = 0`, `rv_assumed_sb2 = false` |
| 2MASS (`J, H, K`) | `10.310, 9.733, 9.473` (`AAA`) | `11.554, 10.967, 10.690` (`AAA`) | Clean M-dwarf colors |
| AllWISE (`W1, W2, W3`) | `9.338, 9.213, 9.067` | `10.389, 10.170, 10.017` | Clean M-dwarf colors |
| DR3 NSS Status | **None** (`ruwe = 10.71`, `nss = 0`) | `Orbital` (`P = 68.29 d`, `sig = 28.6`) | Triple in A is brand new in DR4 |

*(Note: A 10-arcmin comoving search found zero additional comoving companions; the `G = 18.10` star at `7.95"` from A has `plx = 0.32 mas` and is an unrelated background star. At `11.863"` separation, both components lie far outside the Gaia BP/RP window and RVS slit, with zero blending.)*

### 2.2 Nested Orbital Architecture, Independent Spectroscopic Confirmation & Dynamical Stability
| Orbit | Table / Solution | `P` (days) | `e` | `i` (deg) | `Ω` (deg) | `a_phot` (mas) / `K_1` | `sig` / `N_obs` / Validation | Masses (`M_sun`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Aa–Ab** (A inner, astro) | `nss_multiple_orbits` (`OrbitalAlternativeMultiple`, `flags = 0`) | `88.261 ± 0.056` | `0.086 ± 0.031` | `115.66 ± 1.19` | `124.67 ± 1.48` | `1.010 ± 0.021 mas` | `30.01` / `1371` AL / `strict_sample = true` (`k2_a0`, `dbic_k1 = 375.8`) | `M_Aa = 0.503 ± 0.013`, `M_Ab = 0.180 ± 0.012` |
| **Aa–Ab** (A inner, RV) | `nss_two_body_orbit` (`SB1`, `flags = 0`) | `88.474 ± 0.113` | `0.169 ± 0.047` | n/a | n/a | `K_1 = 10.09 ± 0.55 km/s` | `18.37` / `88` RV | `f(M) = 0.0090 M_sun`, `fluxratio = 0.098 ± 0.018` |
| **Aab–Ac** (A outer) | `nss_multiple_orbits` (`OrbitalAlternativeMultiple`, `flags = 0`) | `1974.0 ± 31.9` | `0.187 ± 0.010` | `112.19 ± 0.56` | `89.06 ± 0.39` | `6.948 ± 0.231 mas` | `30.01` / `1371` AL / `log10fap = -99.0` | `M_Ac >= 0.111–0.118` (`ORBITAL_M1`) |
| **Ba–Bb** (B inner, astro) | `nss_two_body_orbit` (`OrbitalAlternative`, `flags = 0`; preferred over `Orbital`) | `68.325 ± 0.023` | `0.582 ± 0.031` | `123.34 ± 1.85` | `35.14 ± 2.04` | `0.802 ± 0.027 mas` | `29.74` / `1279` AL / `strict_sample = true` (`k1_a0`, `tier = T1`) | `M_Ba = 0.291 ± 0.011`, `M_Bb = 0.145 [+0.044/-0.040]` |
| **Ba–Bb** (B inner, RV) | `gaiadr4.rvs_two_body_orbit` | `68.289 ± 0.024` | `0.571 ± 0.032` | `124.7 ± 2.0` | n/a | `K_1 = 13.47 ± 2.93 km/s` | `79` RVS transits (`γ = +30.26 ± 2.89 km/s`) | Independent spectroscopic confirmation of Subsystem B |
| **A–B** (outermost) | Resolved Gaia DR4 pair | `~17,000 yr` (est.) | n/a | n/a | n/a | `sep = 11.863"` (`703.2 AU`) | `0.41σ` plx, `0.10σ` RV, `Δv_tan / v_esc = 0.823` | `M_tot >= 1.234 M_sun` |

- **Cleaner Primary Solution for Subsystem B:** In `nss_two_body_orbit`, `OrbitalAlternative` (`flags = 0`, `sig = 29.74`, `bic = -262.07`, `strict_sample = true`, `tier = T1`, `reduced_chi2_with_jitter = 1.106`, `periodogram_log10fap = -56.73` in `k1_a0`) is preferred over `Orbital` (which yields identical orbital elements and `tuwe = 1.010`, but carries `gof = 7.04` and `flags = 54606145481867264`). Moreover, `gaiadr4.rvs_two_body_orbit` independently recovers Subsystem B's orbit across `79` transits (`P = 68.289 ± 0.024 d`, `e = 0.571 ± 0.032`, `K_1 = 13.47 ± 2.93 km/s`, `i = 124.7 ± 2.0°`), making **both** inner binaries (Subsystem A and Subsystem B) doubly confirmed by astrometry and spectroscopy.
- **3D Mutual Inclination of Subsystem A:** From `(i_in, Ω_in) = (115.66°, 124.67°)` and `(i_out, Ω_out) = (112.19°, 89.06°)`, the 3D mutual inclination is **$\Phi = 32.63^\circ$** (prograde, below the $39.2^\circ$ Lidov-Kozai threshold; or $121.01^\circ$ under the $180^\circ$ astrometric $\Omega$ degeneracy, which can be broken by joint epoch RV + astrometry).
- **Dynamical Stability & Gravitational Binding:** For Subsystem A, `a_in = 0.342 AU`, `a_out = 2.857 AU`, `P_out / P_in = 22.37`, and `a_out (1 - e_out) / a_in = 6.79 > 3.15` (Mardling & Aarseth 2001 critical ratio for `Φ = 32.63°`; `3.33` coplanar, `2.66` for `Φ = 121.01°`) -> **dynamically stable with >2× margin**. For the wide A–B pair at `703.2 AU`, the escape velocity for `M_tot >= 1.234 M_sun` is `v_esc = 1.765 km/s`, compared to `Δv_tan = 1.452 km/s` (`1.293 km/s` using single-star PM of A), giving `Δv_tan / v_esc = 0.823 < 1.0` -> **gravitationally bound** with `sep > 240× a_out`.

---

## Reproducible Scripts & Artifacts

All scripts and cached outputs are included in this release directory:
- [`search_trackA_comoving.py`](search_trackA_comoving.py): Comoving companion search around nearby `gaiadr4.nss_multiple_orbits` systems (`trackA_multi_orbits.csv`, `trackA_systems.csv`).
- [`trackB_dwarf_dark.csv`](trackB_dwarf_dark.csv): Main-sequence dwarf `AstroSpectroSB1` dark-companion TAP query output.
- [`deep_prior_art.py`](deep_prior_art.py): Exhaustive Nov/Dec 2026 Zenodo pagination + deep `.zip`/`.tar.gz`/table attachment scanner (`zenodo_exhaustive_scan.json`).
- [`vet_fast.py`](vet_fast.py) & [`vet_cfa.py`](vet_cfa.py): Multi-catalog vetting across Gaia DR4/DR3, SIMBAD, WDS, MSC, EB21, 2MASS, AllWISE, GALEX, PS1, and TIC (`vet_4finalists.json`).
- [`analyze_physics.py`](analyze_physics.py): Dynamical mass function, `a_0/a_1` photocenter verification, 3D mutual inclination, and Mardling & Aarseth (2001) stability derivations (`physics_details.json`).
- [`REFEREE_W6.md`](REFEREE_W6.md): Full independent adversarial referee audit.
