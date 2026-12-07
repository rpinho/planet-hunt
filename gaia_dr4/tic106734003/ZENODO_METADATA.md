# Zenodo Deposit Metadata — TIC 106734003 (Gaia-TROI-01147)

- **Upload Type:** Dataset / Software (select **Dataset** or **Software** on Zenodo; Dataset with accompanying reproduction script is standard for RNAAS companion deposits)
- **Title:** `Multi-Sector TESS Photometric Vetting and Transit Modeling of Gaia DR4 Planet Candidate TIC 106734003 (Gaia-TROI-01147)`
- **Creators:**
  - `Pinho, Ricardo` (Affiliation: `Independent Researcher`; add ORCID if desired)
- **Publication Date:** `2026-12-07` (update to actual upload date)
- **Version:** `1.0.0`
- **Language:** `English`
- **License:**
  - Deposit-level license: `Creative Commons Attribution 4.0 International (CC-BY-4.0)` (note in README that `mandel_agol_fit_tic106734003.py` is MIT-licensed)
- **Keywords:**
  - `Exoplanets`
  - `Transit photometry`
  - `TESS`
  - `Gaia DR4`
  - `TIC 106734003`
  - `Gaia-TROI-01147`
  - `Warm Jupiters`
- **Description (HTML / Markdown for Zenodo Description box):**
  > Reproduction package, transit-modeling results, and pixel-level centroid vetting receipts for the unvalidated Gaia DR4 exoplanet candidate **TIC 106734003 / Gaia DR4 5392615977420910336 (Gaia-TROI-01147)**.
  >
  > Using seven sectors of TESS Quick-Look Pipeline (QLP) photometry (Sectors 9, 10, 36, 63, 90, 99, and 100; 2,553.7-day baseline; 18 transits), transit-masked local quadratic detrending, and a cadence-supersampled quadratic limb-darkened Mandel & Agol (2002) transit model (`chi2/dof = 1.014`), we measure an orbital period `P = 8.1434387 +/- 0.0000063 d`, mid-transit epoch `T0 = 2460758.74830 +/- 0.00086 BJD_TDB`, dilution-corrected radius ratio `Rp/R* = 0.07721 +/- 0.00209` (`Rp = 0.877 +/- 0.048 R_Jup` with TIC v8.2 `R*`, or `0.912 +/- 0.033 R_Jup` with Gaia DR4 `R*`), and duration `T14 = 4.559 +/- 0.198 hr`. Three-sector TESScut FFI difference-image centroiding (Sectors 63, 90, and 100) localizes the transit source to within `0.8"–2.4"` of the host star, and Gaia DR4 `all_source_rvs` (`N = 96` transits, `rv_chisq_pvalue = 0.684`, `rv_uwe_robust = 0.962`) rules out a stellar-mass M-dwarf companion (`>= 0.08 M_sun`) at `5.1 sigma` (`3 sigma` upper limit `M_c < 46–50 M_Jup`). The object remains an unvalidated planet candidate pending high-precision ground-based radial-velocity mass measurement and high-resolution imaging.
  >
  > **AI-Assistance Disclosure:** AI coding and research assistants were used to assist with data-processing scripts, transit fitting, and documentation drafting; the human author directed the investigation, verified all quantitative outputs, and takes full responsibility for the scientific content.
- **Related Identifiers (add after RNAAS / ExoFOP submission as applicable):**
  - `isSupplementTo`: RNAAS Research Note DOI (add once published)
  - `references`: `arXiv:2612.03385` (Binnenfeld et al. 2026)
  - `references`: `10.3847/2515-5172/abca2e` (Huang et al. 2020, QLP)
  - `references`: `10.1086/345520` (Mandel & Agol 2002)
  - `references`: `10.1086/671767` (Bryson et al. 2013)
  - `references`: `10.1117/1.JATIS.1.1.014003` (Ricker et al. 2015)
- **Files to Upload (from `zenodo_bundle/`):**
  1. `README.md`
  2. `mandel_agol_fit_tic106734003.py`
  3. `mandel_agol_fit_tic106734003.json`
  4. `deep_verify_tic106734003.json`
  5. `tic106734003_transit_vetting.png`
