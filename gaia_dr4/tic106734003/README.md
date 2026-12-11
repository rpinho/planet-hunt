# Reproduction Package: Multi-Sector TESS Photometric Vetting of Gaia DR4 Exoplanet Candidate TIC 106734003 (Gaia-TROI-01147)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24941689.svg)](https://doi.org/10.5281/zenodo.24941689)

**Author:** Ricardo Pinho (Independent Researcher)  
**Target:** `TIC 106734003` / `Gaia DR4 5392615977420910336` (`Gaia-TROI-01147`, `2MASS J10422462-4034330`)  
**ICRS Coordinates (J2000/Gaia DR4):** `RA = 160.602495°`, `Dec = -40.575822°`  
**Status:** Unvalidated warm-Jupiter-sized planet candidate (`P = 8.1434387 ± 0.0000063 d`, `Rp = 0.88–0.91 R_Jup`), pending high-precision radial-velocity mass measurement and high-resolution imaging.

## Contents

- `mandel_agol_fit_tic106734003.py` — Standalone Python script that performs transit-masked (`±0.18 d`) local quadratic detrending on TESS QLP `SAP_FLUX` across 7 sectors (Sectors 9, 10, 36, 63, 90, 99, 100), fits a cadence-supersampled quadratic limb-darkened Mandel & Agol (2002) transit model (`u1 = 0.28`, `u2 = 0.29`, Claret 2017), evaluates the phase-0.50 secondary eclipse window, checks Gaia DR4 epoch phase coherence, and generates the 3-panel vetting figure.
- `mandel_agol_fit_tic106734003.json` — Complete JSON output from the 7-sector fit (`chi2 / dof = 4980.4 / 4912 = 1.014`).
- `deep_verify_tic106734003.json` — Multi-sector TESScut FFI difference-image centroiding results across Sectors 63, 90, and 100, including off-phase null-trial counts and FITS SHA-256 checksums.
- `tic106734003_transit_vetting.png` — 3-panel diagnostic figure (phase-folded primary transit with Mandel-Agol fit, `O - C` residuals, and phase-0.50 secondary-eclipse window).

## Reproducing the Fit

1. Download the public MIT Quick-Look Pipeline (QLP) High-Level Science Product (HLSP) light-curve FITS files for `TIC 106734003` (Sectors 9, 10, 36, 63, 90, 99, and 100) from MAST (`https://archive.stsci.edu/hlsp/qlp`) into a local directory (e.g., `./qlp_fits/`).
2. Install Python dependencies: `numpy`, `scipy`, `astropy`, `matplotlib`.
3. Run:
   ```bash
   python3 mandel_agol_fit_tic106734003.py --fits-dir ./qlp_fits --out-dir ./output
   ```

## Licenses & AI-Assistance Disclosure

- **Code (`*.py`):** MIT License.
- **Data products, JSON receipts, and figures (`*.json`, `*.png`, `*.md`):** Creative Commons Attribution 4.0 International (CC-BY-4.0).
- **AI-Assistance Disclosure:** AI coding and research tools assisted with data-processing scripts, transit-model fitting, and documentation drafting. The human author directed the investigation, verified all quantitative results and archival queries, and assumes full responsibility for the scientific content.

## Citation

> Pinho, R. (2026). *Multi-Sector TESS Photometric Vetting and Transit Modeling of Gaia DR4 Planet Candidate TIC 106734003 (Gaia-TROI-01147)* (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.24941689 (Concept DOI: https://doi.org/10.5281/zenodo.24941688)
