# Zenodo Deposit Metadata — Gaia DR4 Wave 3 Discovery: Uncataloged 5-Star Hierarchical Quintuple SDSS J023012.18-010106.8 (and Caveated Co-Headlines WDS 21179+2630 & EGGR 199)

- **Upload Type:** Dataset (with accompanying MIT-licensed reproduction script)
- **Title:** `Discovery of SDSS J023012.18-010106.8, an Uncataloged 5-Star Hierarchical Quintuple System in Gaia DR4 (with Caveated Co-Headlines WDS 21179+2630 and EGGR 199)`
- **Creators:**
  - `Pinho, Ricardo` (Affiliation: `Independent Researcher`)
- **Publication Date:** `2026-12-07`
- **Version:** `1.0.0`
- **Language:** `English`
- **License:**
  - Deposit-level license: `Creative Commons Attribution 4.0 International (CC-BY-4.0)` (`reproduce_w3.py` is MIT-licensed)
- **Keywords:**
  - `Gaia DR4`
  - `Multiple star systems`
  - `Hierarchical quintuple`
  - `SDSS J023012.18-010106.8`
  - `2XMM J023012.1-010105`
  - `WDS 21179+2630`
  - `TYC 2194-1084-1`
  - `EGGR 199`
  - `WD 1756+827`
  - `LHS 56`
  - `Astrometric binaries`
  - `Spectroscopic binaries`
- **Description (Markdown/HTML for Zenodo Description box):**
  > Refereed reproduction package, Gaia DR4 TAP receipts, dynamical stability and bound-orbit calculations, empirical chance-alignment and quasar null controls, and prior-art audit summaries for Gaia DR4 Wave 3 discoveries:
  >
  > 1. **#1 Refereed Headline (`HOLDS`) — `SDSS J023012.18-010106.8` (`Gaia DR4 2499706292378631040` + `2499706288084200832`, `2XMM J023012.1-010105`)**: A previously uncataloged 5-star `((Aa+Ab)+Ac)+(Ba+Bb)` hierarchical quintuple system at `131.4 pc` (`429 ly`, wide pair separation `3.45"` / `453 AU` projected), completely absent from Tokovinin's Multiple Star Catalog (MSC), the Washington Double Star Catalog (WDS), Zenodo, and arXiv. Component A (100% new in Gaia DR4; absent from DR3 NSS) is a nested triple combining an `SB1` inner binary (`P = 15.0643 +/- 0.0030 d`, `K1 = 13.05 km/s`, `sig = 14.35`) with an astrometric `Orbital` outer companion (`P = 1394.38 +/- 15.16 d`, `a0 = 4.128 +/- 0.054 mas`, `i = 81.06 deg`, `sig = 76.59`), both jointly recovered by `OrbitalAlternativeMultiple` (`jitter = 0.032 mas`). Component B is an independently confirmed astrometric + RVS binary (`P = 306.990 +/- 0.083 d`, `e = 0.570`, `sig = 121.41`; `SB1` `P = 307.33 d`, `sig = 7.63`). All five stellar masses are measured in `gaiadr4.nss_masses` (`0.902 + 0.205 + 0.266 + 0.793 + 0.325 = 2.491 M_sun`, with `m_Aa + m_Ab = 1.107 M_sun` matching `m_Aab = 1.108 M_sun` to `0.001 M_sun`). Inner triple A satisfies the Mardling & Aarseth (2001) stability criterion with an **11.8x margin** (`P_out/P_in = 92.6` vs. `P_crit/P_in = 7.9`), the wide pair is kinematically bound (`Delta v_tan = 2.17 km/s < v_esc = 3.12 km/s`), the A–B radial-velocity offset is fully accounted for by `K_Aab = 4.13 km/s`, and the empirical 2.0-degree 5D chance-alignment probability is `P_chance < 2.30 x 10^-7`.
  >
  > 2. **Secondary Co-Headline (`HOLDS WITH CAVEATS`) — `WDS 21179+2630` / `TYC 2194-1084-1` (`Gaia DR4 1847647484240503808` + `1847647479943626752`, `165.4 pc`)**: Confirmed 5-star quintuple and 6-star sextuple candidate (`sep = 5.79"` / `958 AU`, `P_chance = 6.47 x 10^-7`, absent from Tokovinin MSC). Component B is a confirmed 3-star triple (`9.364 d` SB1 + `682.48 d` Orbital, 12.7x MA01 margin), and Component A's `55.4 sigma` acceleration (`-0.767 mas/yr^2`) and `13.5 sigma` jerk are 2,800x larger than Component B's tidal pull, proving at least a 5th star. **Caveat:** Component A's DR3 `4.36 d` SB1 disappeared in DR4, and the proposed 6th star rests solely on DR4 `OrbitalAlternativeJerk` (`P = 41.12 d`, `sig = 7.50`, `jitter = 0.052 mas`) without DR4 SB1 confirmation.
  >
  > 3. **Secondary Co-Headline (`HOLDS WITH CAVEATS`) — `EGGR 199` / `WD 1756+827` / `LHS 56` / `Gliese 9610` (`Gaia DR4 1711005951573009792`, `Gaia-ASOI-02222`, `16.36 pc` / `53.5 ly`)**: Isolated nearby DA white dwarf with an unclaimed `2.46–2.72 M_Jup` astrometric candidate (`P = 1895.6 +/- 146.1 d`, `a0 = 0.667 +/- 0.079 mas`, `sig = 8.42`, photocenter dilution ruled out at 99.3%). **Severe astrometric caveats:** `P` spans 94% of the 66-month DR4 baseline, with edge-on inclination (`i = 89.84 deg`), high eccentricity (`e = 0.690 +/- 0.094`), and low `efficiency = 0.157`; epoch-astrometry and JWST/RV follow-up are required.
  >
  > **AI-Assistance Disclosure:** AI coding and research assistants were used to assist with TAP query scripting, dynamical calculations, adversarial verification, and documentation drafting; the human author directed the investigation, verified all quantitative outputs, and takes full responsibility for the scientific content.
- **Related Identifiers:**
  - `references`: `10.1046/j.1365-8711.2001.04022.x` (Mardling & Aarseth 2001)
  - `references`: `10.3847/1538-4365/aaa1a2` (Tokovinin 2018, Updated Multiple Star Catalog)
  - `references`: `10.1086/323920` (Mason et al. 2001, Washington Double Star Catalog)
- **Files to Upload (`zenodo_gaia_dr4_wave3_quintuple.zip`):**
  1. `README.md`
  2. `ZENODO_METADATA.md`
  3. `reproduce_w3.py`
  4. `referee_summary.json`
  5. `gaia_dr4_receipts.json`
  6. `chance_alignment_receipts.json`
  7. `null_control_qso.json`
