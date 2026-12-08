# Independent Adversarial Referee Audit — Gaia DR4 Wave 6

**Audit Date:** 2026-12-08 (UTC)  
**Target Report:** [`REPORT.md`](REPORT.md)  
**Method:** Independent uncached ESA Gaia DR4/DR3 TAP queries (including `all_source_astrometry`, `ap_rvs`, `ap_xp`, `rvs_two_body_orbit`, `nss_orbital_alternative_validation_criteria_k2_a0`, and `k1_a0`), independent Monte Carlo & analytical dynamical derivations, Pecaut & Mamajek (2013/2022) inner-binary impostor tests, local field-star calibrations, and direct Zenodo / arXiv / GitHub / web prior-art checks.

---

## Executive Verdicts

| Candidate | System | Verdict | Summary |
| --- | --- | --- | --- |
| **Discovery 1** | **`Gaia DR4 7785921009746688`** (`UCAC4 489-004327`, 275 pc) | **HOLDS WITH CAVEATS** | Orbit (`P = 1761.23 d`, `e = 0.7288`, `sig = 259.0`, `gof = -0.265`, `flags = 0`), `a_0/a_1 = 0.9817 ± 0.0225`, `M_2 = 1.395 ± 0.058 M_sun`, local-calibrated IPD/photometry, and 0 prior claims all **independently verified**. Single MS and equal-mass MS+MS inner binaries are genuinely ruled out (`6.5–11σ` with realistic extinction `A_G ≈ 0.39`), **but** three text/caveat fixes are required before release (see §1.5). |
| **Discovery 2** | **`LDS 690`** (`6426914196162971648` + `6426914196162971264`, 59.3 pc) | **HOLDS** | All 3 astrometric orbits + independent `SB1` in A + newly noticed independent `rvs_two_body_orbit` in B (`K_1 = 13.47 ± 2.93 km/s`, `79` transits), `strict_sample = true` validation on both A and B, Mardling–Aarseth (2001) stability (`6.79 > 3.15`), wide-pair gravitational binding (`Δv_tan = 1.45 km/s < v_esc = 1.765 km/s`), zero blending at `11.86"`, and 0 prior multiplicity claims all **independently verified**. |

---

## 1. Independent Audit of Discovery 1: `Gaia DR4 7785921009746688`

### 1.1 Direct Gaia DR4 & DR3 TAP Verification
All orbital and source parameters in `REPORT.md` match direct ESA Gaia TAP queries to full machine precision:
- **`gaiadr4.nss_two_body_orbit` (`AstroSpectroSB1`):** `P = 1761.225 ± 1.989 d`, `e = 0.72879 ± 0.00283`, `i = 116.217 ± 0.155°`, `Ω = 96.965 ± 0.147°`, `ω = 195.899 ± 0.280°`, `a_0 = 7.6861 ± 0.0297 mas`, `K_1 = 17.416 ± 0.380 km/s`, `γ = +65.574 ± 0.222 km/s`, `plx = 3.6381 ± 0.0104 mas` (`d = 274.87 ± 0.79 pc`), `significance = 259.03`, `gof = -0.265`, `flags = 0`, `604` good AL obs, `45` good RV obs, `astrometric_jitter = 0.0176 mas`.
- **Independent confirmation in `gaiadr4.rvs_two_body_orbit`:** `47` combined RVS transits independently recover `P = 1766.6 ± 3.3 d`, `e = 0.7195 ± 0.0038`, `K_1 = 16.63 ± 0.83 km/s`, `i = 115.50 ± 0.20°`, `γ = +65.14 ± 0.81 km/s`.
- **`gaiadr4.nss_masses`:** `M_1 = 1.121 [+0.052/-0.053] M_sun` (`IsocLum_A0map_MHspec`), `M_2 = 1.395 [+0.057/-0.059] M_sun`, `fluxratio = 0.0202 [+0.0133/-0.0131]`.
- **`gaiadr3`:** Confirmed aliased `SB1` (`P = 1.7652 d`, `sig = 10.1`, `15` RV obs) + `Acceleration9` (`sig = 29.7`, `ruwe = 9.75`, `nss = 3`), invisible to DR3 astrometric compact-object searches.
- **IPD & Blend Kill-Test (Crucial Calibration):**
  - In `gaiadr4.all_source_astrometry`, `ipd_gof_harmonic_amplitude = 0.8796` initially looked alarming (since DR3 had `0.0264`). However, querying 10 local single stars (`ruwe = 0.99–1.16`) within 1° at `G = 11.5–12.3` in `gaiadr4.all_source_astrometry` shows **`ipd_gof_harmonic_amplitude = 0.65–1.01`** (median `0.86`) is the normal DR4 baseline for bright 2D-window stars in this ecliptic region. Likewise, `C = (F_BP + F_RP)/F_G = 1.3145` matches local single stars at `BP-RP ≈ 1.0` (`1.307–1.338`; DR3 `C = 1.2168`, `C* = -0.003`). `ipd_frac_multi_peak = 0`, `blended = 0`, `fraction_double_lined = 0.0`, `rv_assumed_sb2 = false`. **No blend or resolved-binary red flag.**

### 1.2 Independent HR-Diagram & Primary Mass (`M_1`) Verification
- **Why `ap_xp` / `flame_spec` look inflated:** In `gaiadr4.all_source_astrometry`, the single-star 5-parameter parallax is severely corrupted by the 4.82-yr orbit (`plx_5p = 2.049 ± 0.201 mas`, `ruwe = 11.85`, `excess_noise = 2.15 mas`), which biases `distance_gspphot` to `583 pc` and `mass_flame_spec` to `1.34 M_sun`. By contrast, `nss_masses` (`IsocLum_A0map_MHspec`) uses the **true orbital parallax (`3.6381 mas`, `274.87 pc`)**.
- **Independent extinction check:** 10 local stars within 1° at `plx = 3.1–3.9 mas` (`255–320 pc`, behind the Taurus–Aries foreground dust sheet at `l = 171.2°, b = -42.1°`) have `A_G = 0.26–0.78 mag` (median `~0.42 mag`), fully confirming `ap_xp`'s **`A_G = 0.388 mag`**, `E(BP-RP) = 0.192 mag`.
- **True HR-diagram position & spectroscopy:** With `d = 274.87 pc` (`DM = 7.196`) and `A_G = 0.388`, **`M_G,0 = 4.237`** and **`(BP-RP)_0 = 0.842`** (vs unreddened `M_G = 4.625`, `BP-RP = 1.034`). Purely spectroscopic `gaiadr4.ap_rvs` (`gspspec_ann`) gives **`Teff = 5695 ± 18 K`**, **`logg = 4.02 ± 0.03`**, **`[M/H] = +0.29 ± 0.01`** (`gspspec_calib`: `5550 K`, `3.79`, `+0.49`).
- **Verdict on `M_1`:** The star is a **metal-rich, slightly evolved late-MS / turnoff G star** (`L ≈ 1.50 L_sun`, `R ≈ 1.26 R_sun`), NOT a `6661 K` F-dwarf as in TIC v8.2. For `[M/H] ≈ +0.3` and `M_G,0 ≈ 4.24`, **`M_1 ≈ 1.05–1.12 M_sun` is completely realistic**, while `0.85–0.95 M_sun` represents a conservative lower-extinction / lower-metallicity bound.

### 1.3 Independent `a_0 / a_1` & `fluxratio` Verification
From 50,000-draw Monte Carlo propagation of `(P, e, i, K_1, plx, a_0)`:
- $f(M) = 0.30947 \pm 0.02077\,M_\odot$ (matches `REPORT.md` `0.3095 M_sun`).
- $a_1 = 2.1520 \pm 0.0482\text{ AU} = 7.8291 \pm 0.1768\text{ mas}$ (matches `2.152 AU`, `7.830 mas`).
- **$a_0 / a_1 = 0.9817 \pm 0.0225$** (matches `0.9817 ± 0.022`).
- Solving $l = (1 - r)/(r + 1/q)$ for $q = 1.244$: unrestricted $l = 0.0101 \pm 0.0127$ (95% upper limit `0.031`); truncated $l \ge 0$ median `0.0137 [0.0049, 0.0247]` (consistent with `nss_masses` `0.0202 [0.0071, 0.0336]`).

### 1.4 Brutally Honest Inner-Binary Impostor Kill-Test
Using Pecaut & Mamajek (2013/2022) main-sequence $M_G(M)$ across the full plausible $M_1$ range (note: equal-mass MS+MS is the **minimum-luminosity** MS+MS configuration for fixed total mass $M_2$):

| `M_1` (`M_sun`) | `M_2` (`M_sun`) | `q` | `r_peri` (AU) | Equal-mass MS+MS (`M_2/2 + M_2/2`) | `M_G,pair` | `l` (`A_G=0.39`) | `a_0/a_1` (`A_G=0.39`) | Tension vs `0.982±0.022` | `l` (`A_G=0`) | `a_0/a_1` (`A_G=0`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `0.850` | `1.228` | `1.44` | `0.988` | `0.614 + 0.614` | `6.97` | `0.080` | `0.874` | **4.8σ** | `0.115` | `0.825` (**7.0σ**) |
| `0.950` | `1.291` | `1.36` | `1.013` | `0.646 + 0.646` | `6.69` | `0.105` | `0.835` | **6.5σ** | `0.150` | `0.774` (**9.2σ**) |
| `1.050` | `1.352` | `1.29` | `1.037` | `0.676 + 0.676` | `6.39` | `0.138` | `0.784` | **8.8σ** | `0.198` | `0.707` (**12.2σ**) |
| **`1.121`** | **`1.395`** | **`1.24`** | **`1.053`** | **`0.697 + 0.697`** | **`6.17`** | **`0.168`** | **`0.741`** | **10.7σ** | **`0.240`** | **`0.651`** (**14.7σ**) |

- **Single MS star (`1.395 M_sun`):** Ruled out at **>100σ**.
- **Equal-mass (and any unequal-mass) MS+MS inner binary:** **Genuinely ruled out** at **10.7σ** for `M_1 = 1.121 M_sun` (with realistic `A_G = 0.39`), **6.5σ** even if `M_1 = 0.95 M_sun`, and **4.8σ** even at the extreme `M_1 = 0.85 M_sun` lower bound!
- **Surviving dark-companion impostors (MUST be disclosed):**
  1. **Single neutron star (`~1.35–1.45 M_sun`)** — primary hypothesis, matching the El-Badry et al. (2024) eccentric wide-NS population (`e = 0.729`, `P = 4.82 yr`).
  2. **Tight double-WD inner binary** (e.g., `0.70 + 0.70 M_sun`, `P_in < 50 d` to remain stable inside `r_peri = 1.05 AU`) — completely dark (`l < 0.001`).
  3. **Tight WD + mid-M-dwarf inner binary** (e.g., `0.90 M_sun` WD + `0.49 M_sun` M1V star gives `l = 0.014` at `A_G = 0.39`, or `1.00 M_sun` WD + `0.40 M_sun` M2V gives `l = 0.003`) — **fully consistent with `fluxratio = 0.020 ± 0.013`!**
  4. **Near-Chandrasekhar single ONe/CO white dwarf** (if `M_1` is toward `0.95–1.05 M_sun`, `M_2 = 1.29–1.35 M_sun`).

### 1.5 Required Corrections to `REPORT.md` Before Release (Discovery 1)
1. **Fix inverted sign in §1.4:** `REPORT.md` states `"(and even more if M_1 is lower)"` for the K+K inner binary flux ratio — **that is backwards** (lower `M_1` -> lower `M_2` -> fainter K/M stars -> lower `fluxratio`, though still ruled out at `6.5σ` for `M_1 = 0.95 M_sun`). Also update `~15σ` to `~11σ` (with `A_G = 0.39`) / `~6.5σ` (at `M_1 = 0.95 M_sun`).
2. **Add `WD + M-dwarf` inner binary** alongside double-WD and ultra-massive WD as surviving alternatives in §1.4.
3. **Update primary star description:** Replace TIC v8.2 `6661 K` dwarf description with Gaia DR4 `ap_rvs` (`Teff = 5695 K`, `logg = 4.02`, `[M/H] = +0.29`) + local `A_G = 0.39 mag` (`M_G,0 = 4.24`, `(BP-RP)_0 = 0.84`), noting it is a metal-rich, slightly evolved late-MS/turnoff G star (and why `distance_gspphot = 583 pc` is biased by the single-star parallax).

### 1.6 Independent Prior-Art Verification (Discovery 1)
- Direct Zenodo API (`7785921009746688`, `UCAC4 489-004327`, `365337870`): **0 hits**.
- Direct arXiv API: **0 entries**.
- Direct GitHub API + Google Web Search: **0 claims** (catalog listings only).

---

## 2. Independent Audit of Discovery 2: `LDS 690` (`6426914196162971648` + `6426914196162971264`)

### 2.1 Direct Gaia DR4 & DR3 TAP Verification
All 3 orbits and component astrometry are **100% verified**:
- **Subsystem A (`6426914196162971648`):**
  - `nss_multiple_orbits` (`OrbitalAlternativeMultiple`, `flags = 0`, `sig = 30.01`, `bic = -258.68`, `1371` good AL obs):
    - Inner orbit (`Aa–Ab`): `P_2 = 88.261 ± 0.056 d`, `e_2 = 0.086 ± 0.031`, `i_2 = 115.66 ± 1.19°`, `Ω_2 = 124.67 ± 1.48°`, `a_phot,2 = 1.010 ± 0.021 mas`.
    - Outer orbit (`Aab–Ac`): `P_1 = 1974.0 ± 31.9 d`, `e_1 = 0.187 ± 0.010`, `i_1 = 112.19 ± 0.56°`, `Ω_1 = 89.06 ± 0.39°`, `a_phot,1 = 6.948 ± 0.231 mas`.
  - **Gaia DR4 validation table (`nss_orbital_alternative_validation_criteria_k2_a0`):** **`strict_sample = true`**, `dbic_k0 = 549.8`, **`dbic_k1 = 375.8`** (2-orbit model crushes 1-orbit model), `periodogram_log10fap = -99.0` (outer) and `-82.4` (inner), `hill_ratio = 1.507`. (Calibrating against 15 random `k2_a0` systems confirms `reduced_chi2_with_jitter = 161.6` is a summed statistic in this table, normal for `strict_sample = true`.)
  - **Independent `SB1` consistency (`nss_two_body_orbit`):** `P = 88.474 ± 0.113 d`, `e = 0.169 ± 0.047`, `K_1 = 10.09 ± 0.55 km/s`, `γ = +29.96 ± 0.36 km/s`, `sig = 18.37`, `flags = 0`, `88` RV obs. The `1.7σ` period offset and `gof = 4.03` are physically expected because `SB1` fits a single Keplerian without the 1974-d outer RV trend. Combining `K_1 = 10.09 km/s` with `i_2 = 115.66°` yields `a_1 = 0.0897 AU = 1.514 mas` -> `a_phot / a_1 = 0.667` -> **`fluxratio = 0.096`**, matching `nss_masses` (`0.098 ± 0.018`) almost identically!
  - `DR3`: `ruwe = 10.71`, `nss = 0` (completely new triple in DR4).
- **Subsystem B (`6426914196162971264`):**
  - `OrbitalAlternative` (`flags = 0`, `sig = 29.74`, `bic = -262.07`, `1279` good AL obs): `P = 68.325 ± 0.023 d`, `e = 0.582 ± 0.031`, `i = 123.34 ± 1.85°`, `Ω = 35.14 ± 2.04°`, `a_phot = 0.802 ± 0.027 mas`. (`Orbital` gives identical parameters with `tuwe = 1.010`, though it carries `gof = 7.04` and `flags = 54606145481867264` [bits 49, 54, 55]; **`OrbitalAlternative` is the cleaner primary solution** and passes **`strict_sample = true`**, `tier = T1`, `reduced_chi2_with_jitter = 1.106`, `periodogram_log10fap = -56.73` in `k1_a0`!)
  - **Bonus independent spectroscopic confirmation (`gaiadr4.rvs_two_body_orbit`):** Not mentioned in `REPORT.md`, Subsystem B ALSO has an independent RVS orbit (`79` transits, `P = 68.289 ± 0.024 d`, `e = 0.571 ± 0.032`, `K_1 = 13.47 ± 2.93 km/s`, `i = 124.7 ± 2.0°`, `γ = +30.26 ± 2.89 km/s`)! That makes **both** inner binaries (A and B) doubly confirmed by astrometry + spectroscopy!

### 2.2 Dynamical Stability, Binding & Blending Kill-Tests
- **Mardling & Aarseth (2001) stability (Subsystem A):** `a_in = 0.342 AU`, `a_out = 2.857 AU`, `P_out / P_in = 22.37`, `R_p / a_in = 6.79`. Critical ratio = `3.33` (coplanar), `3.15` (`Φ = 32.63°`), `2.66` (`Φ = 121.01°`). **Dynamically stable with >2× margin** under both `Ω` ambiguity branches.
- **Wide-pair gravitational binding (`A–B`):**
  - `sep = 11.863"` -> `r_proj = 703.2 AU` at `d = 59.28 pc`.
  - Parallax match: `Δplx = 0.0106 mas` (`0.41σ`). RV match: `ΔRV = 0.30 km/s` (`0.10σ`).
  - Proper motion difference: `ΔPM = 5.165 mas/yr` -> **`Δv_tan = 1.452 km/s`** (or `1.293 km/s` using single-star PM of A).
  - Escape velocity at `703.2 AU` for `M_tot >= 1.234 M_sun`: **`v_esc = 1.765 km/s`** (`v_circ = 1.248 km/s`).
  - **`Δv_tan / v_esc = 0.823` (`0.733` with single-star PM) < 1.0 -> gravitationally bound!**
- **Zero Gaia BP/RP or RVS blending:** At `11.86"` separation (far outside the `3.5" × 2.1"` BP/RP window and RVS slit), both stars have `blended = 0`, `ipd_frac_multi_peak = 0`, `rv_assumed_sb2 = false`, and normal DR4 `C` values for M2–M4 dwarfs (`1.530` and `1.598`).

### 2.3 Independent Prior-Art Verification (Discovery 2)
- Direct Zenodo API (`6426914196162971648`, `6426914196162971264`, `LDS 690`, `19549-6726`): **0 hits**.
- Direct arXiv API & GitHub API: **0 hits**.
- Web / WDS: Known only as a 2-star Luyten visual double (`WDS 19549-6726` / `LDS 690`), with **0** prior triple/quintuple claims.

---

## Final Recommendation

1. **`LDS 690` (`HOLDS`):** Ready to publish as-is (optionally add the `gaiadr4.rvs_two_body_orbit` spectroscopic confirmation of Subsystem B and note `strict_sample = true` on both A and B, which makes the discovery even stronger).
2. **`Gaia DR4 7785921009746688` (`HOLDS WITH CAVEATS`):** Ready to publish **after** applying the three small text corrections in §1.5 (fix the backwards `M_1`-lower parenthetical and `~11σ`/`6.5σ` inner-binary significance with `A_G = 0.39`, add `WD + M-dwarf` inner binary to the surviving alternatives, and update the primary star's `ap_rvs` parameters).
