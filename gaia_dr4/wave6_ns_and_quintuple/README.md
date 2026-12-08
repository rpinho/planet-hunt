# Gaia DR4 Wave 6: Dark Compact Companion Candidate (`Gaia DR4 7785921009746688`) and Five-Star M-Dwarf Quintuple (`LDS 690`)

This directory contains the self-contained discovery report, independent adversarial referee audit, reproducible Python scripts, and verified JSON/CSV data tables for **Gaia DR4 Wave 6**. These results are unrefereed open-science candidates vetted with independent ESA Gaia DR4/DR3 TAP queries, multi-wavelength photometry, dynamical stability checks, and an exhaustive December 2026 prior-art scan across 213 Gaia DR4 Zenodo records (1,553 attachments, 6,666 archive members), arXiv, GitHub, SIMBAD, WDS, and Tokovinin's MSC.

---

## Summary of Discoveries

| Discovery | System | ICRS (RA, Dec) | Distance | Key Solution | Key Physical Result | Referee Verdict |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Discovery 1** | **`Gaia DR4 7785921009746688`** (`UCAC4 489-004327`, `TIC 365337870`) | `46.866399°, +7.690658°` | `274.87 ± 0.79 pc` | `AstroSpectroSB1` (`P = 1761.23 ± 1.99 d`, `e = 0.7288 ± 0.0028`, `sig = 259.0`, `gof = -0.265`, `flags = 0`) | `M_1 = 1.121 ± 0.053 M_sun`, `M_2 = 1.395 ± 0.058 M_sun`, `a_0 / a_1 = 0.9817 ± 0.0225`, `fluxratio = 0.020 ± 0.013` | **`HOLDS WITH CAVEATS`** |
| **Discovery 2** | **`LDS 690`** (`Gaia DR4 6426914196162971648` + `6426914196162971264`, `WDS 19549-6726`) | `298.736494°, -67.400582°` / `298.736008°, -67.403872°` | `59.28 pc` | `(2+1)+2` M-dwarf quintuple: A (`OrbitalAlternativeMultiple` + `SB1`, `P_in = 88.26 d`, `P_out = 1974.0 d`) + B (`OrbitalAlternative` + `rvs_two_body_orbit`, `P = 68.33 d`, `e = 0.582`) | `sep = 11.863"` (`703.2 AU`), `Δplx = 0.41σ`, `ΔRV = 0.10σ`, `Δv_tan / v_esc = 0.823`, `strict_sample = true` on both A and B | **`HOLDS`** |

---

## 1. `Gaia DR4 7785921009746688` (`UCAC4 489-004327`)

* **Primary Star:** Gaia DR4 `ap_rvs` (`gspspec_ann`) gives `Teff = 5695 ± 18 K`, `logg = 4.02 ± 0.03`, and `[M/H] = +0.29 ± 0.01`. Combined with the orbital distance (`274.87 ± 0.79 pc`) and foreground extinction (`A_G = 0.39 mag`, confirmed by local 1° field stars at `255–320 pc`), the primary is a metal-rich, slightly evolved late-MS/turnoff G star (`M_G,0 = 4.24`, `(BP-RP)_0 = 0.84`, `M_1 = 1.121 ± 0.053 M_sun` in `nss_masses`). The single-star 5-parameter parallax (`2.049 mas`, `ruwe = 11.85`) is corrupted by the 4.82 yr orbit, which biases `distance_gspphot` to `583 pc`.
* **Orbit & Darkness Proof:** The `AstroSpectroSB1` solution (`604` AL obs, `45` RV obs; independently recovered in `gaiadr4.rvs_two_body_orbit` across `47` transits) gives `P = 1761.225 ± 1.989 d`, `e = 0.7288 ± 0.0028`, `i = 116.217 ± 0.155°`, `K_1 = 17.416 ± 0.380 km/s`, and `a_0 = 7.686 ± 0.030 mas`. Model-independent `a_1 = 2.152 ± 0.048 AU` (`7.829 ± 0.177 mas`) yields `a_0 / a_1 = 0.9817 ± 0.0225` and `fluxratio = 0.0202 ± 0.0132`.
* **Impostor Exclusion & Caveats:** A single luminous MS companion is ruled out at `>100σ`. An equal-mass (minimum-luminosity) MS+MS inner binary is ruled out at **`10.7σ`** for `M_1 = 1.121 M_sun` with `A_G = 0.39 mag` (`6.5σ` at `M_1 = 0.95 M_sun`; `4.8σ` at `M_1 = 0.85 M_sun`). Four dark-companion interpretations remain consistent with current Gaia DR4 and 2MASS/WISE/GALEX data:
  1. A single neutron star (`~1.35–1.45 M_sun`, matching the El-Badry et al. 2024 wide eccentric NS binary population).
  2. A tight double-WD inner binary (`e.g. 0.70 + 0.70 M_sun`, `P_in < 50 d`, `l < 0.001`).
  3. A tight `WD + M-dwarf` inner binary (`e.g. 0.90 + 0.49 M_sun`, `l = 0.014` at `A_G = 0.39`).
  4. A near-Chandrasekhar single ONe/CO white dwarf (if `M_1` lies near `0.95–1.05 M_sun`, `M_2 = 1.29–1.35 M_sun`).
* **Prior Art:** I found zero claims for `7785921009746688`, `UCAC4 489-004327`, or `TIC 365337870` across all 213 Nov/Dec 2026 Gaia DR4 Zenodo records, arXiv, and GitHub. In Gaia DR3, the source had only an aliased `1.765 d` SB1 + acceleration (`nss = 3`).

---

## 2. `LDS 690` (`Gaia DR4 6426914196162971648` + `6426914196162971264`)

* **Five-Star `(2+1)+2` Architecture:** Previously listed only as a 2-star Luyten visual double (`WDS 19549-6726`, `sep = 11.863"`, `703.2 AU`) with zero entries in Tokovinin's MSC.
  * **Subsystem A (`6426914196162971648`, 0 DR3 NSS solutions):** `OrbitalAlternativeMultiple` (`flags = 0`, `sig = 30.01`, `strict_sample = true` in `k2_a0`, `dbic_k1 = 375.8`) resolves a compact M-dwarf triple (`P_in = 88.261 ± 0.056 d`, `e_in = 0.086`, `P_out = 1974.0 ± 31.9 d`, `e_out = 0.187`), independently confirmed by `nss_two_body_orbit` `SB1` (`P = 88.474 ± 0.113 d`, `K_1 = 10.09 ± 0.55 km/s`, `88` RV obs). Mardling & Aarseth (2001) stability holds with >2× margin (`R_p / a_in = 6.79 > 3.15`).
  * **Subsystem B (`6426914196162971264`):** `OrbitalAlternative` (`flags = 0`, `sig = 29.74`, `strict_sample = true` in `k1_a0`, `tier = T1`, `P = 68.325 ± 0.023 d`, `e = 0.582 ± 0.031`; preferred over `Orbital` which carries `flags = 54606145481867264` and `gof = 7.04`) is independently confirmed spectroscopically in `gaiadr4.rvs_two_body_orbit` (`79` transits, `P = 68.289 ± 0.024 d`, `e = 0.571 ± 0.032`, `K_1 = 13.47 ± 2.93 km/s`). Both inner binaries are doubly confirmed by astrometry and spectroscopy.
* **6D Binding & Prior Art:** `Δplx = 0.0106 mas` (`0.41σ`), `ΔRV = 0.30 km/s` (`0.10σ`), and `Δv_tan = 1.452 km/s < v_esc = 1.765 km/s` (`Δv_tan / v_esc = 0.823`). Zero blending at `11.863"` (`blended = 0`, `ipd_frac_multi_peak = 0`). I found zero prior triple or quintuple claims in MSC, arXiv, GitHub, or the 213 Nov/Dec 2026 Zenodo records.

---

## Bundle Contents

* **Reports:**
  * [`REPORT.md`](REPORT.md): Full Wave 6 discovery report with all referee revisions applied.
  * [`REFEREE_W6.md`](REFEREE_W6.md): Independent adversarial referee audit.
* **Reproducible Python Scripts:**
  * [`search_trackA_comoving.py`](search_trackA_comoving.py): Comoving companion search around nearby `gaiadr4.nss_multiple_orbits` systems.
  * [`deep_prior_art.py`](deep_prior_art.py): Exhaustive Nov/Dec 2026 Zenodo pagination and `.zip`/`.tar.gz`/table attachment scanner.
  * [`vet_fast.py`](vet_fast.py), [`vet_cfa.py`](vet_cfa.py), [`vet_4finalists.py`](vet_4finalists.py): Multi-catalog vetting across Gaia DR4/DR3, SIMBAD, WDS, MSC, EB21, 2MASS, AllWISE, GALEX, PS1, and TIC.
  * [`analyze_physics.py`](analyze_physics.py): Mass function, `a_0 / a_1` verification, 3D mutual inclination, and Mardling & Aarseth (2001) stability calculations.
* **Verified Data Tables:**
  * [`physics_details.json`](physics_details.json): Derived dynamical parameters and stability metrics.
  * [`vet_4finalists.json`](vet_4finalists.json): Multi-catalog vetting receipts for the Wave 6 finalists.
  * [`zenodo_exhaustive_scan.json`](zenodo_exhaustive_scan.json): Prior-art scan receipts across 213 Nov/Dec 2026 Gaia DR4 Zenodo records.
  * [`trackA_systems.csv`](trackA_systems.csv) & [`trackB_dwarf_dark.csv`](trackB_dwarf_dark.csv): Track A comoving multiples and Track B dwarf `AstroSpectroSB1` dark-companion candidate tables.
