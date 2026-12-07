# Multi-Sector TESS Photometric Vetting and Transit Modeling of Gaia DR4 Planet Candidate TIC 106734003 (Gaia-TROI-01147)

**Ricardo Pinho**  
*Independent Researcher*

---

## Abstract

We present seven-sector TESS photometric confirmation, quadratic limb-darkened transit modeling, and pixel-level centroid vetting of `TIC 106734003` (`Gaia DR4 5392615977420910336` / `Gaia-TROI-01147`), an active Gaia DR4 transit candidate with no prior TESS Object of Interest (TOI) or Community TOI (CTOI) designation. Transit-masked detrending and cadence-supersampled Mandel–Agol fitting across 18 transits in TESS Quick-Look Pipeline Sectors 9, 10, 36, 63, 90, 99, and 100 yield $P = 8.1434387 \pm 0.0000063\,\mathrm{d}$, $T_0 = 2460758.74830 \pm 0.00086\,\mathrm{BJD_{TDB}}$, $T_{14} = 4.559 \pm 0.198\,\mathrm{hr}$, and dilution-corrected $R_p/R_\star = 0.07721 \pm 0.00209$ ($R_p = 0.88$–$0.91\,R_{\mathrm{Jup}}$). Three-sector difference-image centroiding localizes the transit to within $0\farcs8$–$2\farcs4$ of the host, and Gaia DR4 radial velocities ($N = 96$) exclude an M-dwarf companion at $5.1\sigma$. `TIC 106734003` remains an unvalidated planet candidate pending high-precision radial-velocity mass measurement and high-resolution imaging.

---

## 1. Introduction

ESA's Gaia Data Release 4 (DR4) published the `vari_planetary_transit` and `gaia_exoplanet_candidates` catalogs of astrometrically and photometrically identified transit candidates (Binnenfeld et al. 2026). Cross-matching Gaia DR4 transit candidates against multi-sector photometry from the Transiting Exoplanet Survey Satellite (TESS; Ricker et al. 2015) enables rapid ephemeris refinement, false-positive vetting, and prioritization for ground-based follow-up.

Here we report multi-sector TESS vetting of `TIC 106734003` (`Gaia DR4 5392615977420910336`, `Gaia-TROI-01147`, `2MASS J10422462-4034330`; $\alpha = 160.602495^\circ$, $\delta = -40.575822^\circ$, ICRS). The host is an isolated late-main-sequence G dwarf ($G = 12.91$, $T = 12.47$, $d = 534.0 \pm 1.9\,\mathrm{pc}$, $T_{\mathrm{eff}} = 5968\,\mathrm{K}$, $\log g = 4.31$, $R_\star = 1.167 \pm 0.056\,R_\odot$ in TIC v8.2 [Stassun et al. 2019] and $1.214 \pm 0.030\,R_\odot$ from Gaia DR4; $M_\star = 1.09 \pm 0.13\,M_\odot$). Live archival queries on 2026 December 6–7 return zero prior TOIs, CTOIs, observing notes, spectroscopy, or imaging on ExoFOP-TESS; zero entries in the NASA Exoplanet Archive, SIMBAD, AAVSO VSX, Gaia DR3/TESS eclipsing-binary catalogs, or ASAS-SN; and no individual listing in Binnenfeld et al. (2026).

## 2. TESS Photometry and Transit Modeling

`TIC 106734003` was observed in seven TESS sectors (Sectors 9, 10, 36, 63, 90, 99, and 100; 40,868 quality-zero cadences spanning 2,553.7 days at 1800 s, 600 s, and 200 s cadences) processed by the MIT Quick-Look Pipeline (QLP; Huang et al. 2020). Because QLP's unmasked spline detrending (`DET_FLUX`) in Sectors 63–100 partially suppresses transit depth (to $4.38\,\mathrm{ppt}$), we extracted raw QLP `SAP_FLUX` across all seven sectors and removed slow instrumental baselines using a transit-masked ($\pm 0.18\,\mathrm{d}$ window) tricube-weighted local quadratic fit with a 2.5-day full window.

All 18 individual transits are cleanly detected. We fit the detrended light curve within $\pm 0.5\,\mathrm{d}$ of mid-transit using an exact 64-point Gauss–Legendre quadratic limb-darkened transit model (Mandel & Agol 2002) with per-cadence exposure supersampling and fixed TESS-band limb-darkening coefficients ($u_1 = 0.28$, $u_2 = 0.29$; Claret 2017), propagating $\pm 0.05$ limb-darkening perturbations as a systematic uncertainty. The unconstrained fit yields $\chi^2 / \mathrm{dof} = 4980.4 / 4912 = 1.014$ (Figure 1), with:
- Orbital period: $P = 8.1434387 \pm 0.0000063\,\mathrm{d}$, agreeing with Gaia DR4 ($8.1433225\,\mathrm{d}$) to $10.0\,\mathrm{s}$;
- Mid-transit epoch: $T_0 = 2460758.74830 \pm 0.00086\,\mathrm{BJD_{TDB}}$, aligning with the Gaia DR4 reference epoch 340 orbits earlier to $+7.24\,\mathrm{min}$ ($\Delta\phi = +0.00062$);
- Radius ratio and depth: $R_p/R_\star = 0.07583 \pm 0.00193\,\mathrm{(stat)} \pm 0.00070\,\mathrm{(LD)}$ observed, and $R_p/R_\star = 0.07721 \pm 0.00209$ (depth $5961 \pm 323\,\mathrm{ppm}$) after correcting for TIC v8.2 crowding (`contratio = 0.03665`);
- Transit geometry: $a/R_\star = 13.32 \pm 1.74$, $b = 0.456 \pm 0.229$, $T_{14} = 4.559 \pm 0.198\,\mathrm{hr}$, and $T_{23} = 3.760 \pm 0.519\,\mathrm{hr}$ (imposing a stellar-density prior gives $a/R_\star = 14.51 \pm 0.63$, $b = 0.245 \pm 0.169$);
- Companion radius: $R_p = 0.877 \pm 0.048\,R_{\mathrm{Jup}}$ ($9.83 \pm 0.54\,R_\oplus$) using TIC v8.2 $R_\star$, or $0.912 \pm 0.033\,R_{\mathrm{Jup}}$ ($10.22 \pm 0.37\,R_\oplus$) using Gaia DR4 $R_\star$.

The transit-derived stellar density ($\rho_{\mathrm{transit}} = 0.67 \pm 0.24\,\mathrm{g\,cm^{-3}}$) is consistent within $0.9\sigma$ with the TIC v8.2 value ($0.97 \pm 0.21\,\mathrm{g\,cm^{-3}}$).

![Phase-folded transit vetting plot for TIC 106734003](tic106734003_transit_vetting.png)

*Figure 1. Seven-sector transit-masked QLP photometry of TIC 106734003 (Gaia-TROI-01147) folded on $P = 8.1434387\,\mathrm{d}$. Top: individual cadences (gray), 15-minute inverse-variance weighted bins (dark blue), and the best-fit cadence-supersampled quadratic limb-darkened Mandel–Agol model (red). Middle: fit residuals ($\chi^2_\nu = 1.01$, 15-minute binned RMS $= 0.36\,\mathrm{ppt}$). Bottom: phase-0.50 secondary-eclipse window ($\delta_{0.5} = +134 \pm 102\,\mathrm{ppm}$, $+1.32\sigma$).*

## 3. False-Positive Vetting and Gaia DR4 Constraints

Photometric, pixel-level, astrometric, and radial-velocity diagnostics disfavor stellar eclipsing-binary scenarios:

1. **Secondary eclipse, odd–even, and phase curve:** At phase $\phi = 0.50$, the measured occultation depth is $+134 \pm 102\,\mathrm{ppm}$ ($+1.32\sigma$; Figure 1, bottom), ruling out an equal-mass binary at $P/2$. Odd and even transit depths agree to $-0.16 \pm 0.29\,\mathrm{ppt}$ ($-0.55\sigma$), and detrended out-of-transit ellipsoidal, beaming, and reflection harmonics are all $< 12\,\mathrm{ppm}$ ($< 0.45\sigma$).
2. **Pixel-level difference-image centroiding:** Following Bryson et al. (2013), we constructed out-of-transit minus in-transit Full-Frame Image (FFI) difference images from MAST TESScut cutouts in Sectors 63, 90, and 100. Across all eight artifact-free transits, the difference-image centroids localize to within $0.038$–$0.113\,\mathrm{px}$ ($0\farcs80$–$2\farcs38$) of the Gaia DR4 position of `TIC 106734003` (Sector 100 median offset $1\farcs88$, $\mathrm{SNR} = 34.3$, $0/74$ off-phase null exceedances; Sector 90 median $0\farcs80$, $\mathrm{SNR} = 30.4$, $0/62$ nulls; Sector 63 median $2\farcs38$, $\mathrm{SNR} = 53.1$). The nearest cataloged neighbor (`TIC 106734012`) lies $28\farcs7$ away and is $3.49\,\mathrm{mag}$ fainter.
3. **Gaia DR4 astrometry and radial velocities:** Gaia DR4 reports $\mathrm{RUWE} = 0.978$, `ipd_frac_multi_peak = 0`, and zero entries in the non-single-star, eclipsing-binary, or rotation tables. In `gaiadr4.all_source_rvs` ($N = 96$ transits, 94 robust, 41 visibility periods), the star has $\mathrm{RV} = 31.34 \pm 0.54\,\mathrm{km\,s^{-1}}$, `rv_chisq_pvalue = 0.684`, `rv_uwe_robust = 0.962` (`rv_std_dev_robust = 4.64 km/s` $<$ `rv_mean_of_errors_robust = 5.03 km/s`), and `fraction_double_lined = 0`. An unfolded $\chi^2$ constraint at $P = 8.1434\,\mathrm{d}$ excludes any stellar-mass M-dwarf companion ($\ge 0.08\,M_\odot$) at $5.1\sigma$ ($p = 3.0 \times 10^{-7}$) and sets upper limits of $M_c < 46$–$50\,M_{\mathrm{Jup}}$ ($3\sigma$) and $< 31$–$33\,M_{\mathrm{Jup}}$ ($2\sigma$).

## 4. Conclusion and Follow-Up Prospects

`TIC 106734003` (`Gaia-TROI-01147`) is a clean, unvalidated warm-Jupiter-sized planet candidate orbiting a $V \approx 13.0$ southern G dwarf. TESS Cycle 9 pointing schedules place the target on Camera 4 during Sector 111 (2026 November–December, FFI) and squarely on Camera 2 during Sector 113 (2027 January 17–February 13), enabling rapid 2-minute cadence follow-up. High-resolution imaging to rule out close bound companions and 3–5 reconnaissance spectra ($\sim 10$–$30\,\mathrm{m\,s^{-1}}$ precision, e.g., CHIRON, CORALIE, FEROS, or HARPS) are required to distinguish a warm Jupiter ($K \sim 100\,\mathrm{m\,s^{-1}}$ for $1\,M_{\mathrm{Jup}}$) from a low-mass brown dwarf and validate the system.

## Acknowledgments and AI-Assistance Disclosure

This research made use of public data from NASA's TESS mission (MAST/QLP/TESScut), ESA's Gaia mission (DR4), and ExoFOP-TESS. AI coding and research assistants were used to assist with data-processing scripts, transit-model fitting, and manuscript drafting; the human author directed the investigation, verified all quantitative outputs and archival queries, and takes full responsibility for the scientific content.

## References

- Binnenfeld, A., et al. 2026, arXiv:2612.03385
- Bryson, S. T., Jenkins, J. M., Gilliland, R. L., et al. 2013, PASP, 125, 889
- Claret, A. 2017, A&A, 600, A30
- Huang, C. X., Vanderburg, A., Pál, A., et al. 2020, RNAAS, 4, 204
- Mandel, K., & Agol, E. 2002, ApJ, 580, L171
- Ricker, G. R., Winn, J. N., Vanderspek, R., et al. 2015, JATIS, 1, 014003
- Stassun, K. G., Oelkers, R. J., Paegert, M., et al. 2019, AJ, 158, 138
