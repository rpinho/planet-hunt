# Gaia DR4 Wave 5 Discovery Release: Independently Refereed Dark & Compact Companions

This directory contains the self-contained, independently refereed discovery report, adversarial referee audit, clean-room reproduction scripts, and compact data receipts for **Gaia DR4 Wave 5 (Unflagged Dark & Compact Companions)** from `gaiadr4.nss_two_body_orbit` (excluding all 126 systems in `gaiadr4.bh_two_body_orbit` and all orbits previously published in `gaiadr3.nss_two_body_orbit`).

---

## Executive Summary

From **5,901,111** two-body orbits in `gaiadr4.nss_two_body_orbit`, four complementary ADQL TAP queries and an observed-$M_G$ Shahaf Class III triple-exclusion funnel identified **22 brand-new-in-DR4** nearby ($d < 500\text{ pc}$), well-covered ($P < 1800\text{ d}$), non-giant ($M_G > 3.5$) dark-companion candidates ($>4\sigma$ above the maximum astrometric mass ratio function $\mathcal{A}_{\rm tr}$ of an equal-mass MS+MS hierarchical triple).

After deep multi-wavelength vetting, prior-art auditing of the top 12 candidates, and an independent clean-room adversarial referee audit (including scanning **112 recent Gaia DR4 Zenodo records and their downloadable tables**, arXiv, GitHub code search, SIMBAD, and VizieR), **3 genuinely unclaimed dark/compact-object binaries** survive:

| Rank | Gaia DR4 `source_id` | Common Name | ICRS (RA, Dec) / Gal. $(l, b)$ | Solution Type | $d$ (pc) | $P$ (d) / $e$ / $i$ | $M_1$ ($M_\odot$) | Independent $M_2$ ($M_\odot$, MC) | Referee Verdict |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| **#1** | **`5750619883999186176`** | `UCAC4 406-047016` | `131.984802°, -8.950580°` (`235.45°, +20.91°`) | `AstroSpectroSB1` (`669 AL` + `31 RVs`) | `316.1 ± 1.3` | `328.75 ± 0.15` / `0.355 ± 0.008` / `135.6°` | `0.850` (`0.815–1.05`) | **`1.297 (+0.032/-0.031)`** (`1.25–1.43` across $M_1$/ZP) | **`HOLDS`** |
| **#2** | **`3120657648832037504`** | — | `98.872303°, +1.226686°` (`210.02°, -2.99°`) | `Orbital` (`693 AL`) | `230.8 ± 1.7` | `518.15 ± 0.50` / `0.613 ± 0.014` / `37.2°` | `0.614` (`0.521–0.688`) | **`1.411 (+0.047/-0.046)`** (`1.31–1.47` across $M_1$/ZP) | **`HOLDS WITH CAVEATS`** |
| **#3** | **`5390582185849093248`** | `WDJ110134.70-401502.48` (`GALEX J110134.7-401502`) | `165.394589°, -40.250723°` (`281.22°, +17.94°`) | `Orbital` (`1096 AL`) | `341.4 ± 16.6` | `1056.86 ± 9.29` / `0.025 ± 0.044` / `62.1°` | `0.437 ± 0.067` (DA WD) | **`1.103 (+0.144/-0.126)`** (`2σ` lo: `0.865`) | **`HOLDS WITH CAVEATS`** |

---

## Candidate Summaries & Referee Verdicts

### 1. `Gaia DR4 5750619883999186176` (`UCAC4 406-047016`) — Verdict: **`HOLDS`**
* **Coordinates & Photometry:** `RA = 131.984802°`, `Dec = -8.950580°` (`l = 235.45°`, `b = +20.91°`); `G = 12.68`, `BP - RP = 0.76`, `plx = 3.1639 ± 0.0128 mas` (`d = 316.1 ± 1.3 pc`), `M_G = 5.18`. Completely isolated (nearest Gaia DR4 neighbor `23.58"`, `ipd_frac_multi_peak = 0`, `Riello C* = -0.005`, DR3 `RUWE = 9.48`).
* **Combined `AstroSpectroSB1` Orbit:** `P = 328.7547 ± 0.1493 d` (~6 cycles in DR4), `e = 0.3553 ± 0.0085`, `i = 135.60° ± 0.42°`, `a0 = 2.2993 ± 0.0141 mas`, `K1 = 18.053 ± 1.009 km/s`, `GOF = -0.38`, `sig = 163.6`, `jitter = 0.0087 mas`, `N_AL = 669/738`, `N_RV = 31`.
* **Independent Darkness Proof:** Astrometric photocenter `α0 = 0.7267 AU` matches spectroscopic `a1 = 0.7288 AU` to **0.28%** (`α0 / a1 = 0.9972`), yielding an independent optical flux ratio `S = 0.0014 (+0.0341/-0.0348)` (`3σ` upper limit `S < 0.0935`), ruling out an equal-mass MS+MS inner binary (`S_tr ≈ 0.24`) at `>6σ`.
* **Flag Decoding:** `flags = 268435456` (bit 28) is officially decoded from ESA GDR4 documentation as `SCAN_ANGLE_SOLUTION_NOT_DEFINITE_POSITIVE_COVARIANCE_MATRIX` — a benign auxiliary RVS scan-angle null-test flag (bits 27 and 29 are `0`; 10,926 `AstroSpectroSB1` orbits carry this flag alone).
* **Mass & Physical Nature:** `f_M = 0.4738 M☉`, `M_1 = 0.850 M☉` (`ap_rvs`), `M_2 = 1.297 (+0.032/-0.031) M☉`. GALEX AIS detects a `4–6 mag` FUV excess (`FUV = 19.236 ± 0.093`, `NUV = 17.612 ± 0.028`, zero artifact flags) that tracks the Gaia proper motion back to the 2005–2007 epoch (`sep` shrinks from `0.637"` to `0.363"–0.400"`). Because the G6V primary is a slow, quiet rotator (`P_rot = 26.28 d`, `activityindex = 0.0364`, zero eROSITA eRASS1 X-rays), the FUV excess strongly favors a **hot (`~25 kK`), ultra-massive (`~1.30 M☉`) ONe white dwarf** (with a low-mass NS + anomalous UV source testable via blue/UV spectroscopy).

### 2. `Gaia DR4 3120657648832037504` — Verdict: **`HOLDS WITH CAVEATS`**
* **Coordinates & Photometry:** `RA = 98.872303°`, `Dec = +1.226686°` (`l = 210.02°`, `b = -2.99°`); `G = 15.33`, `BP - RP = 1.94`, `plx = 4.3334 ± 0.0309 mas` (`d = 230.8 ± 1.7 pc`), `M_G = 8.51`. Cleanly isolated (nearest Gaia DR4 star `16.83"`, nearest PS1 star `8.66"`, `ipd_frac_multi_peak = 0`, `Riello C* = +0.004`, DR3 `RUWE = 9.91`).
* **Astrometric `Orbital` Solution:** `P = 518.15 ± 0.50 d` (~3.8 cycles), `e = 0.613 ± 0.014`, `i = 37.2°`, `a0 = 4.823 ± 0.052 mas`, `GOF = 2.81`, `sig = 92.9`, `jitter = 0.067 mas`, `N_AL = 693/733`, `flags = 0`.
* **Mass & Triple Exclusion:** `f_M = 0.6853 M☉`; K7/M0V primary (`M_1 = 0.614 M☉` from `ap_rvs`, `0.521–0.688 M☉` across `nss_masses`/`ap_xp`, confirmed unreddened via `ap_rvs` spectroscopy and 2MASS `M_Ks = 5.345`) implies **`M_2 = 1.411 (+0.047/-0.046) M☉`** (`1.31–1.47 M☉` across `M_1`/ZP). An equal-mass MS+MS inner binary would be `4.0–6.6×` brighter than the primary (`>16σ` exclusion in AMRF).
* **Explicit Caveats:** (1) No combined RV confirmation yet (faint-limit Gaia RVS single-transit epochs are noisy; 2–3 ground-based optical RVs targeting `K1 ≈ 18 km/s` at `G = 15.33` are needed). (2) At the lower end of `M_1` (`0.521 M☉`), `M_2 = 1.328 ± 0.056 M☉` (`2σ` lower bound `1.20 M☉`), so an ultra-massive ONe WD is not yet ruled out at `2σ` vs. a canonical `1.41 M☉` neutron star.

### 3. `Gaia DR4 5390582185849093248` (`WDJ110134.70-401502.48`) — Verdict: **`HOLDS WITH CAVEATS`**
* **Coordinates & Photometry:** `RA = 165.394589°`, `Dec = -40.250723°` (`l = 281.22°`, `b = +17.94°`); `G = 18.89`, `BP - RP = 0.06`, `plx = 2.9293 ± 0.1421 mas` (`d = 341.4 ± 16.6 pc`), `M_G = 11.22`. Confirmed DA white dwarf (`SIMBAD`, Gentile Fusillo et al. 2021: `P_WD = 0.989`, `T_eff = 11,605 ± 883 K`, `log g = 7.64 ± 0.19`, He-core mass `M_1 = 0.437 ± 0.067 M☉`). Pure WD SED from GALEX `FUV = 20.01` through SkyMapper `g, r, i` to VHS DR5 `J = 19.1525` (`sep = 0.109"`), ruling out any MS or M-dwarf companion.
* **Astrometric `Orbital` Solution:** `P = 1056.86 ± 9.29 d`, `e = 0.025 ± 0.044` (circular), `i = 62.1°`, `a0 = 4.923 ± 0.145 mas`, `GOF = 0.12`, `sig = 34.0`, `jitter = 0.076 mas`, `N_AL = 1096/1175`, `flags = 0`, `ipd_frac_multi_peak = 0`, `Riello C* = -0.029`.
* **Mass & Post-RLOF Physics:** `f_M = 0.5671 M☉`, giving **`M_2 = 1.103 (+0.144/-0.126) M☉`** (`2σ` lower bound `0.865 M☉`; `0.848 M☉` with `+0.03 mas` ZP). The `0.44 M☉` He-core WD in a circular `1057 d` orbit matches the Tauris & Savonije (1999) post-RLOF `P_orb–M_WD` relation.
* **Explicit Caveats:** (1) `4.85%` fractional parallax uncertainty at `G = 18.89` drives a `~17%` `1σ` uncertainty on `f_M`. (2) `M_2 = 1.10 ± 0.14 M☉` sits squarely in the massive CO/ONe WD regime and does not require a neutron star, though a low-mass recycled millisecond pulsar is within `~1–1.5σ` and warrants a targeted MeerKAT/Parkes search at `Dec = -40.25°`.

---

## Explicit Prior-Art Exclusions (December 2026 Zenodo Deposits)

During strict prior-art auditing of the top 12 brand-new-in-DR4 Class III candidates, **4 high-significance systems** were caught as already deposited on Zenodo in December 2026 and **explicitly excluded** from our discovery claims:

| Excluded Gaia DR4 `source_id` | Solution Type | $P$ (d) | $M_{2,\rm dark}$ ($M_\odot$) | Prior-Art Zenodo Record(s) |
| :--- | :--- | :---: | :---: | :--- |
| `6012744383779376640` | `AstroSpectroSB1` | `345.0` | `1.23–1.35` | Zenodo `24905796` (Dec 2026) |
| `1106573382943852032` | `AstroSpectroSB1` | `101.6` | `1.35–1.42` | Zenodo `24805011`, `24905796` (Dec 2026) |
| `3985781052856829440` | `Orbital` (WD) | `719.5` | `1.91` | Zenodo `24807017` (Dec 2026) |
| `3431656505612377856` | `Orbital` (WD) | `951.4` | `1.66` | Zenodo `24839818`, `24872233` (Dec 2026) |

---

## Bundle Contents & Reproduction

* **Reports:**
  * [`REPORT.md`](REPORT.md) — Full Wave 5 discovery report, ADQL queries, selection funnel, and candidate profiles.
  * [`REFEREE_W5.md`](REFEREE_W5.md) — Independent adversarial referee report with all 5 verification checks, official GDR4 bit-28 flag decoding, MC error propagation, and prior-art sweep results.
* **Clean-Room Hunter Scripts:**
  * `query_candidates.py` — Runs ADQL queries Q1–Q3 against live ESA Gaia DR4 TAP.
  * `triage_candidates.py` — Runs Q4 (`AstroSpectroSB1`) and performs initial AMRF / `C*` triage.
  * `vet_top_candidates.py` — Applies observed-$M_G$ Shahaf Class III triple exclusion and DR3 NSS novelty filter.
  * `deep_vet_top12.py` — Multi-wavelength (2MASS, AllWISE, GALEX, ATNF), crowding, `ap_xp`, SIMBAD, arXiv, and Zenodo audit of the top 12 new-in-DR4 candidates.
* **Independent Referee Scripts:**
  * `referee_verify_gaia.py` — Clean-room Gaia DR4/DR3 TAP re-query for all 3 candidates (including `ap_rvs`, `ap_xp`, `ap_class`, `ap_emission`, `vari_rotation_modulation`, `vari_rad_vel_statistics`, and `flags` bitmask population counts).
  * `referee_external.py` — Independent external catalog checks (Pan-STARRS, SkyMapper, VHS DR5, GALEX AIS, eROSITA eRASS1, ATNF, SIMBAD).
  * `referee_prior_art.py` — Exhaustive prior-art sweep across Zenodo (including 112 recent DR4 records & downloadable tables), arXiv, and GitHub.
  * `referee_analyze.py` — Independent 30,000-draw Monte Carlo orbit/mass/flux-ratio/parallax-ZP analysis from `referee_gaia_raw.json`.
* **Compact JSON Receipts:**
  * `new_dr4_shortlist.json` — All 22 new-in-DR4 Shahaf Class III candidates.
  * `top12_deep_vet.json` — Deep vetting and prior-art receipts for the top 12 candidates.
  * `referee_gaia_raw.json`, `referee_external_raw.json`, `referee_prior_art.json` — Raw clean-room referee receipts.

To reproduce the independent Monte Carlo referee analysis offline from the included receipts:
```bash
python3 referee_analyze.py
```
