# Gaia DR4 Wave 3 Discovery Release: Uncataloged 5-Star Hierarchical Quintuple `SDSS J023012.18-010106.8` (Plus Caveated Co-Headlines `WDS 21179+2630` & `EGGR 199`)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24955318.svg)](https://doi.org/10.5281/zenodo.24955318)

This repository directory contains the self-contained, refereed reproduction package and data receipts for the Gaia DR4 Wave 3 multi-star and white-dwarf astrometric/spectroscopic discovery release.

## Executive Summary

Following live Gaia DR4 TAP screening, empirical chance-alignment and quasar null controls, multi-catalog prior-art sweeps (Simbad, VizieR, Tokovinin MSC, WDS, Gaia DR3 NSS, Zenodo REST API, arXiv, NASA Exoplanet Archive), and an independent adversarial referee audit:

| Rank | System | Gaia DR4 Source ID(s) | Distance | Classification | Referee Verdict |
|---|---|---|---|---|---|
| **#1 Headline** | **`SDSS J023012.18-010106.8`** (`2XMM J023012.1-010105`) | `2499706292378631040` (A) + `2499706288084200832` (B) | `131.4 pc` (`429 ly`) | Uncataloged 5-Star `((Aa+Ab)+Ac)+(Ba+Bb)` Hierarchical Quintuple | **`HOLDS`** |
| **Co-Headline A** | **`WDS 21179+2630`** (`TYC 2194-1084-1`) | `1847647484240503808` (A) + `1847647479943626752` (B) | `165.4 pc` (`539 ly`) | Confirmed 5-Star Quintuple & 6-Star Sextuple Candidate | **`HOLDS WITH CAVEATS`** |
| **Co-Headline B** | **`EGGR 199`** (`WD 1756+827` / `LHS 56` / `Gliese 9610`, `Gaia-ASOI-02222`) | `1711005951573009792` | `16.36 pc` (`53.5 ly`) | Nearby DA White Dwarf `2.46–2.72 M_Jup` Astrometric Candidate | **`HOLDS WITH CAVEATS`** |

*(Note: Two additional Track A white-dwarf leads from the initial screen — `LP 991-16` / `WD 0121-429` and `WDJ184059.33+395001.50` — were killed during independent adversarial refereeing due to unresolved double-degenerate photocenter dilution and Gaia DR3 prior art, respectively, and are excluded from this release.)*

---

## #1 Headline (`HOLDS`): `SDSS J023012.18-010106.8` — Uncataloged 5-Star Hierarchical Quintuple

* **Coordinates (Component A, ICRS):** `RA = 37.550840°`, `Dec = -1.018571°` (`G = 11.74`, `plx = 7.612 ± 0.013 mas`, `d = 131.4 pc` / `429 ly`)
* **Wide Pair Separation (A–B):** `3.45"` (`453 AU` projected at `131.4 pc`), `Δplx = 1.1σ` (`plx_B = 7.711 ± 0.091 mas`)
* **Hierarchy (`((Aa+Ab)+Ac)+(Ba+Bb)`):**
  * **Component A (`2499706292378631040`, 100% new in Gaia DR4; absent from DR3 NSS):**
    * Outer triple orbit (`Orbital`): `P = 1394.38 ± 15.16 d`, `e = 0.195 ± 0.023`, `i = 81.06°`, `a0 = 4.128 ± 0.054 mas`, `sig = 76.59`.
    * Inner binary (`SB1`): `P = 15.0643 ± 0.0030 d`, `e = 0.126 ± 0.051`, `K1 = 13.05 km/s`, `v0 = +38.73 km/s`, `sig = 14.35`, `gof = 3.37`, `eff = 0.365`.
    * Joint astrometric multi-orbit (`OrbitalAlternativeMultiple`): independently recovers **both** periods (`P1 = 1427.2 ± 11.8 d`, `a0_1 = 4.103 ± 0.025 mas`; `P2 = 15.059 ± 0.008 d`, `a0_2 = 0.219 ± 0.067 mas`), reducing residual astrometric jitter to `0.032 ± 0.005 mas`.
  * **Component B (`2499706288084200832`):**
    * Astrometric + RVS binary (`OrbitalAlternative` + `SB1`): `P_astro = 306.990 ± 0.083 d`, `e = 0.570 ± 0.009`, `a0 = 2.008 ± 0.017 mas`, `i = 28.49°`, `sig = 121.41`; `P_SB1 = 307.33 ± 1.53 d`, `K1 = 5.53 km/s`, `v0 = +34.22 km/s`, `sig = 7.63`, `gof = -0.45`.
* **All 5 Stellar Masses Measured (`gaiadr4.nss_masses`):**
  * `m_Aa = 0.902 M☉`, `m_Ab = 0.205 M☉` (`m_Aa + m_Ab = 1.107 M☉`, matching `m_Aab = 1.108 M☉` from the outer orbit to `0.001 M☉`), `m_Ac = 0.266 M☉`, `m_Ba = 0.793 M☉`, `m_Bb = 0.325 M☉` (`M_tot = 2.491 M☉`).
* **Dynamical Stability, Boundness & RV Verification:**
  * **Mardling & Aarseth (2001) stability (Inner Triple A):** `P_out / P_in = 92.6` vs. critical ratio `P_crit / P_in = 7.9` (**11.8× stability margin**).
  * **Wide-Pair Boundness:** `Δpm = 3.48 mas/yr` → `Δv_tan = 2.17 km/s < v_esc(proj) = 3.12 km/s`.
  * **RV Consistency:** The RV offset between Component A and Component B (`Δv0 = 4.51 km/s`, `ΔRV_mean = 2.81 km/s`) is fully explained by the orbital velocity of `Aab` around `Ac` (`K_Aab = 4.13 km/s` for `m_Ac = 0.266 M☉`, `P = 1394.4 d`, `i = 81.06°`).
  * **X-Ray Counterpart:** Coincident with `2XMM J023012.1-010105`, physically consistent with coronal activity in the tight `15.06 d` binary `Aa+Ab`.
* **Null Control & Prior Art:**
  * Empirical 2.0°-radius 5D astrometric chance-alignment probability: **`P_chance < 2.30 × 10⁻⁷`** (`0` field stars in 12.57 sq deg; `< 10⁻⁸` including RV).
  * Zero entries in Tokovinin MSC (`< 30"`), WDS (`< 20"`), Zenodo REST API, or arXiv.

---

## Secondary Co-Headlines (`HOLDS WITH CAVEATS`)

### 1. `WDS 21179+2630` (`TYC 2194-1084-1`) — Confirmed 5-Star Quintuple & 6-Star Sextuple Candidate (`165.4 pc`)
* **Confirmed 5-Star Core:** Component B (`1847647479943626752`) is a rock-solid 3-star triple (`9.364 d` SB1 at `17.63σ` + `682.48 d` Orbital at `75.95σ` + `OrbitalAlternativeMultiple`, `12.7×` MA01 stability margin; `m_Ba = 0.765`, `m_Bb = 0.123`, `m_Bc = 0.145 M☉`). Component A (`1847647484240503808`, `sep = 5.79"` / `958 AU`, `Δv_tan = 0.91 < v_esc = 2.11 km/s`, `ΔRV_mean = 0.04 km/s`, `P_chance = 6.47 × 10⁻⁷`) exhibits a `55.4σ` acceleration (`-0.767 mas/yr²`) and `13.5σ` jerk (`-0.390 mas/yr³`), which is **2,800× larger** than the tidal acceleration from Component B (`0.00027 mas/yr²`), proving at least a 5th star `Ac`. WDS historical component `AC` (`1847647484240504448`) is an unrelated background star (`plx = 0.80 mas`).
* **Explicit Caveat (6th Star):** Component A's Gaia DR3 `4.36 d` SB1 (`sig = 10.5`) disappeared in Gaia DR4, and the proposed 6th star rests solely on DR4 `OrbitalAlternativeJerk` (`P = 41.12 d`, `sig = 7.50`, `astrometric_jitter = 0.052 mas ≈ a0 / 3`) without DR4 SB1 confirmation. Ground-based RV follow-up is required to test the 6-star sextuple hypothesis.

### 2. `EGGR 199` / `WD 1756+827` / `LHS 56` / `Gliese 9610` (`Gaia-ASOI-02222`, `16.36 pc` / `53.5 ly`)
* **Signal:** Isolated nearby DA white dwarf (`M_WD = 0.516–0.60 M☉`, `0` Gaia neighbors `< 10"`) with a Gaia DR4 `Orbital` solution (`P = 1895.6 ± 146.1 d`, `a0 = 0.667 ± 0.079 mas`, `sig = 8.42`, `gof = 0.43`, `ipd_frac_multi_peak = 0`) implying a `2.46–2.72 M_Jup` dark companion at `2.41–2.53 AU`. Equal-mass double-WD photocenter dilution is ruled out at 99.3% (`a_rel = 185.2 mas`). Unclaimed in Gaia DR3 NSS, Zenodo, arXiv, and NASA Exoplanet Archive.
* **Severe Astrometric Caveats:** `P = 1895.6 d` spans **94% of the 66-month DR4 baseline**, with `i = 89.84°` (edge-on degeneracy), `e = 0.690 ± 0.094`, and low `efficiency = 0.157`. Epoch-astrometry inspection and JWST/MIRI or RV follow-up are required before claiming a confirmed planet.

---

## Quasar Null Control (`null_control_qso.json`)
Across **N = 500 bright Gaia CRF quasars** (`gaia_crf_source = 'true'`, `gmag_qsoc < 18.5`), `RUWE > 1.4` yields `21 / 500` (`4.2%`) false positives, whereas requiring a converged `gaiadr4.nss_two_body_orbit` solution yields **`0 / 500` (`0.0%`, 95% Poisson UL `< 0.60%`)**.

---

## Bundle Contents & Reproduction

| File | Description |
|---|---|
| `README.md` | Release overview, referee verdicts, and reproduction guide |
| `ZENODO_METADATA.md` | Zenodo deposit metadata, citations, and AI-assistance disclosure |
| `reproduce_w3.py` | Standalone MIT-licensed Python 3 script reproducing live Gaia DR4 TAP queries, quasar null control, MA01 stability, bound-orbit kinematics, `K_Aab` RV check, tidal acceleration ratio, and Kepler mass inversion |
| `referee_summary.json` | Structured summary of refereed verdicts, dynamical checks, and prior-art receipts |
| `gaia_dr4_receipts.json` | Raw Gaia DR4 TAP receipts (`gaia_source`, `nss_two_body_orbit`, `nss_multiple_orbits`, `nss_masses`, `all_source_rvs`) for the 5 surviving source IDs |
| `chance_alignment_receipts.json` | Empirical 2.0°-field chance-alignment audit receipts for `SDSS J023012.18-010106.8` and `WDS 21179+2630` |
| `null_control_qso.json` | Quasar null control receipts (`0 / 500` in `nss_two_body_orbit`) |

### Quick Reproduction
```bash
python3 reproduce_w3.py
```
Uses only the Python 3 standard library (`urllib`, `json`, `math`) and queries the live ESA Gaia DR4 TAP service (`https://gea.esac.esa.int/tap-server/tap/sync`).

## Independent Verification
* **Seth (`@EmptySpaceLab`, Dec 2026):** Independent computational verification of `SDSS J023012.18-010106.8` using live ESA Gaia DR4 TAP + DataLink epoch RVs and 19-year 2MASS-to-DR4 archival astrometry: [`rubleseth/gaia-dr4-quintuple-verification`](https://github.com/rubleseth/gaia-dr4-quintuple-verification). Confirms both internal multiples, shows that orbital-corrected `OrbitalAlternative` astrometry for Component B tightens parallax agreement to `0.70σ`, and demonstrates that strict RVS deblending (`bit56=0`, no ambiguity bits, `|AC| > 1.8"`) brings the differential systemic RV offset to `+2.64 ± 0.68 km/s` (`+2.64 ± 1.23 km/s` with free orbital refit) — within `1σ` of the `2.21 km/s` projected escape bound.

## License
Documentation and data receipts are released under **CC-BY-4.0**; `reproduce_w3.py` is released under the **MIT License**.

## Citation

> Pinho, R. (2026). *SDSS J023012.18-010106.8: An Uncataloged Hierarchical 5-Star Quintuple System ((Aa+Ab)+Ac)+(Ba+Bb) in Gaia DR4* (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.24955318 (Concept DOI: https://doi.org/10.5281/zenodo.24955317)
