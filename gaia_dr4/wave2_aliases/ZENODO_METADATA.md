# Zenodo Deposit Metadata — Gaia DR4 Period-Alias Candidates: TIC 319294842 (Gaia-TROI-00938) & TIC 205067995 (Gaia-TROI-01053)

- **Upload Type:** Dataset (with accompanying MIT-licensed reproduction script)
- **Title:** `TESS Period-Alias Recovery, Transit Modeling, and Pixel-Level Vetting of Gaia DR4 Planet Candidates TIC 319294842 (Gaia-TROI-00938) and TIC 205067995 (Gaia-TROI-01053)`
- **Creators:**
  - `Pinho, Ricardo` (Affiliation: `Independent Researcher`)
- **Publication Date:** `2026-12-07`
- **Version:** `1.0.0`
- **Language:** `English`
- **License:**
  - Deposit-level license: `Creative Commons Attribution 4.0 International (CC-BY-4.0)` (`reproduce_wave2_aliases.py` is MIT-licensed)
- **Keywords:**
  - `Exoplanets`
  - `Transit photometry`
  - `TESS`
  - `Gaia DR4`
  - `TIC 319294842`
  - `Gaia-TROI-00938`
  - `TIC 205067995`
  - `Gaia-TROI-01053`
  - `Period alias`
  - `Warm Jupiters`
  - `Hot Jupiters`
- **Description (Markdown/HTML for Zenodo Description box):**
  > Reproduction package, transit-modeling results, pixel-level TESS FFI centroid vetting receipts, and Gaia DR4 radial-velocity mass upper limits for two previously unclaimed Gaia DR4 `vari_planetary_transit` exoplanet candidates recovered via period-alias search in TESS Quick-Look Pipeline (QLP) photometry:
  >
  > 1. **TIC 319294842 / Gaia DR4 1995791420362112256 (`Gaia-TROI-00938`, ICRS `350.427035°, +54.109375°`)**: Across five TESS sectors (Sectors 17, 24, 57, 77, and 84; 29,618 cadences over 1,844.1 days), we recover the true orbital period `P = 9.4645021 +/- 0.0000229 d` (exact `P_Gaia / 4` relative to Gaia DR4's `37.864445 d`), mid-transit epoch `T0 = 3404.53152 +/- 0.00246 BTJD`, dilution-corrected radius ratio `Rp/R* = 0.09791 +/- 0.00443` (`Rp = 1.310 +/- 0.091 R_Jup`), and duration `T14 = 4.80 hr` (`chi2/dof = 0.974`). Independent local-linear SAP_FLUX vetting yields Odd–Even `+0.18 sigma` and a null secondary eclipse (`+0.75 sigma`). Three-sector TESScut FFI difference-image centroiding excludes the `18.54"` `G = 12.98` neighbor at `20.0 sigma` (corroborated by Gaia DR4's `~0.1"` localization). Gaia DR4 `all_source_rvs` (`N_robust = 51/52`, `rv_chisq_pvalue = 0.738`, `rv_uwe_robust = 0.938`) imposes a 3-sigma companion mass cap of `M_c < 42.6 M_Jup` (error-subtracted; `< 69.2 M_Jup` conservative).
  >
  > 2. **TIC 205067995 / Gaia DR4 4158814874212256384 (`Gaia-TROI-01053`, ICRS `271.844134°, -8.740365°`, `l = 20.08°, b = +5.67°`)**: Across TESS Sector 80 (7,405 cadences; 9/9 transits), we recover `P = 2.3488211 +/- 0.0001930 d` (resolving Gaia DR4's sparse-sampling alias `0.890837 d`), `T0 = 3496.46091 +/- 0.00073 BTJD`, `Rp/R* = 0.09374 +/- 0.00292` (`Rp = 1.36–1.61 R_Jup` across reddened Solar-type stellar models confirmed by Gaia DR4 RVS `rv_template_teff = 5750 K, logg = 4.0` and 2MASS `M_K = +2.46`), and `T14 = 2.51 hr` (`chi2/dof = 1.049`). Local-linear Odd–Even is `-0.03 sigma`, the phase-0.50 secondary signal drops to `+1.57 sigma` after applying the empirical Sector 80 red-noise inflation factor (`beta = 1.53`), TESScut localizes the transit to `0.38"` (`0.018 px`, `SNR = 30.6`), and Gaia DR4 `all_source_rvs` (`N_robust = 38`, `rv_chisq_pvalue = 0.247`, `rv_uwe = 1.073`) sets a 3-sigma cap of `M_c < 22.2 M_Jup` (error-subtracted; `< 27.8 M_Jup` conservative). The star falls deep on silicon in TESS Cycle 9 **Sector 118** (`Cam 1, CCD 4`, ~June 2027), making it a high-priority Cycle 9 DDT target.
  >
  > Both objects remain unvalidated planet candidates pending high-precision ground-based radial-velocity mass measurement and high-resolution imaging.
  >
  > **AI-Assistance Disclosure:** AI coding and research assistants were used to assist with data-processing scripts, transit fitting, adversarial verification, and documentation drafting; the human author directed the investigation, verified all quantitative outputs, and takes full responsibility for the scientific content.
- **Related Identifiers:**
  - `references`: `arXiv:2612.03385` (Binnenfeld et al. 2026)
  - `references`: `10.3847/2515-5172/abca2e` (Huang et al. 2020, QLP)
  - `references`: `10.1086/345520` (Mandel & Agol 2002)
  - `references`: `10.1086/671767` (Bryson et al. 2013)
  - `references`: `10.1117/1.JATIS.1.1.014003` (Ricker et al. 2015)
- **Files to Upload (`zenodo_gaia_dr4_wave2_aliases.zip`):**
  1. `README.md`
  2. `ZENODO_METADATA.md`
  3. `reproduce_wave2_aliases.py`
  4. `transit_vetting_results.json`
  5. `gaia_centroid_receipts.json`
  6. `referee_audit_receipts.json`
  7. `tic319294842_transit_vetting.png`
  8. `tic205067995_transit_vetting.png`
