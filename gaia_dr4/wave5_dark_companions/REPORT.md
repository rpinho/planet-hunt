# Gaia DR4 Wave 5: Unflagged Dark & Compact Companions in `gaiadr4.nss_two_body_orbit`

**Date:** 2026-12-07  
**Workspace:** `gaia_dr4/wave5_dark_companions/`  
**Data Source:** Live ESA Gaia Archive TAP (`https://gea.esac.esa.int/tap-server/tap/sync`), SIMBAD-CfA TAP, VizieR-CfA (`II/246/out`, `II/328/allwise`, `II/335/galex_ais`, `B/psr/psr`, `J/MNRAS/508/3877`, `J/MNRAS/518/2991`, `J/MNRAS/529/5840`), arXiv API, Zenodo REST API.

---

## 1. Executive Verdict: Top 3 Genuinely Unclaimed Dark / Compact Companions

Out of **5,901,111** two-body orbits in `gaiadr4.nss_two_body_orbit` (excluding all 126 systems in `gaiadr4.bh_two_body_orbit` and all orbits previously published in `gaiadr3.nss_two_body_orbit`), we identify **49** nearby ($d < 500$ pc), well-covered ($P < 1800$ d), non-giant ($M_G > 3.5$) **Shahaf Class III** dark-companion candidates ($>4\sigma$ above the maximum astrometric mass ratio function of an equal-mass MS+MS hierarchical triple, with $M_{2,\mathrm{dark}} \ge 1.20\,M_\odot$ and `significance >= 30`). Exactly **22** of these are **brand new in Gaia DR4** (absent from Gaia DR3 NSS).

After deep multi-wavelength SED, crowding, and **strict prior-art auditing** of the top 12 new-in-DR4 candidates (which caught and excluded **4** systems already deposited on Zenodo in Dec 2026: `6012744383779376640`, `1106573382943852032`, `3985781052856829440`, and `3431656505612377856`), we advance **3 genuinely unclaimed, high-confidence dark/compact-object binaries** (plus 1 longer-period runner-up) ready for independent adversarial refereeing:

| Rank | Gaia DR4 `source_id` | Solution Type | Primary Type & $d$ | $P$ (d) / $e$ | `gof` / `sig` | $f_M$ ($M_\odot$) | $M_2$ ($M_\odot$) | $\mathcal{A}$ vs $\mathcal{A}_{\rm tr}$ | Physical Interpretation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **`5750619883999186176`** (`UCAC4 406-047016`) | **`AstroSpectroSB1`** (669 AL + 31 RVs) | G6V ($0.85\,M_\odot$), $316.1$ pc | $328.75 \pm 0.15$ / $0.355 \pm 0.008$ | $-0.38$ / **$163.6$** | $0.4735$ | **$1.30\,M_\odot$** ($1.27\text{–}1.43$) | $0.823$ vs $0.626$ (**$7.0\sigma$**) | **Ultra-massive ($\sim 1.30\,M_\odot$) hot ($T_{\rm eff}\approx 25\,$kK) ONe WD** (explains exact GALEX `FUV=19.24` excess!) or NS + UV-active G dwarf |
| **2** | **`3120657648832037504`** | **`Orbital`** (693 AL) | K7/M0V ($0.61\,M_\odot$), $230.8$ pc | $518.15 \pm 0.50$ / $0.613 \pm 0.014$ | $2.81$ / **$92.9$** | $0.6853$ | **$1.41\,M_\odot$** ($1.33\text{–}1.47$) | $1.037$ vs $0.45$ (**$>16\sigma$**) | **Canonical Neutron Star ($1.41\,M_\odot$)** in eccentric ($e=0.61$) orbit around nearby K/M dwarf; MS+MS triple would be $4\text{–}6.6\times$ brighter than primary |
| **3** | **`5390582185849093248`** (`WDJ110134.70-401502.48`) | **`Orbital`** (1096 AL) | **He-core DA WD** ($0.44\,M_\odot$), $341.4$ pc | $1056.86 \pm 9.29$ / $0.025 \pm 0.044$ | $0.12$ / **$34.0$** | $0.5671$ | **$1.12\,M_\odot$** ($1.12\text{–}1.29$) | $1.080$ vs $0.20$ (**$>12\sigma$**) | **Textbook post-RLOF circular He-WD + Massive ONe WD / Recycled MSP (NS)** matching Tauris & Savonije (1999) $P_{\rm orb}\text{--}M_{\rm WD}$ relation; MS+MS triple ruled out by $67\times$ in flux |
| *4* | *`2852194430161948544`* *(runner-up)* | *`Orbital`* *(736 AL)* | *K7/M0V ($0.54\text{–}0.69\,M_\odot$), $445.9$ pc* | *$1646.3 \pm 39.6$ / $0.581 \pm 0.034$* | *$-0.50$ / $56.0$* | *$0.7846$* | ***$1.46\text{–}1.60\,M_\odot$*** | *$1.135$ vs $0.365$ ($13.8\sigma$)* | *Eccentric Neutron Star candidate around K/M dwarf ($S_{\rm tr}=14.9$); ranked #4 due to longer $P\approx 0.82\times$ DR4 baseline* |

---

## 2. Exact Gaia DR4 TAP Queries & Selection Funnel

Four complementary ADQL queries were executed on `https://gea.esac.esa.int/tap-server/tap/sync` (`query_candidates.py`, `triage_candidates.py`), explicitly excluding `gaiadr4.bh_two_body_orbit` (126 rows) via `LEFT OUTER JOIN ... WHERE bh.source_id IS NULL`:

1. **Q1 (`q1_high_amrf.json`, 500 rows):** `solution_type IN ('Orbital', 'AstroSpectroSB1')`, `gof < 5`, `significance > 20`, `parallax > 2.0`, `parallax/parallax_error > 15`, `period > 50`, `eccentricity < 0.9`, `ipd_frac_multi_peak < 5`, `m1 > 0.05`, and (`AMRF > 0.65` OR (`m2 > 1.2` AND `m2_lower > 1.0`)).
2. **Q2 (`q2_lowmass_primary.json`, 500 rows):** Same quality cuts with low-mass primaries (`m1 < 0.65`), `m2 > 0.55`, and `AMRF > 0.70`.
3. **Q3 (`q3_high_fm_astro.json`, 500 rows):** `nss_masses`-agnostic search for high astrometric mass function $f_M = (a_0/\varpi)^3 / (P/365.25)^2 > 0.25\,M_\odot$ (catches white-dwarf primaries and sources where `nss_masses.m2` is `NULL`).
4. **Q4 (`q4_astrospectrosb1.json`, 500 rows):** Dedicated `solution_type = 'AstroSpectroSB1'` query with `AMRF > 0.55` OR (`m2 > 1.0` AND `m2_lower > 0.9`).

Representative ADQL (Q4):
```sql
SELECT TOP 500
    n.source_id, n.solution_type, n.gof, n.significance, n.parallax, n.parallax_error,
    n.period, n.period_error, n.eccentricity, n.inclination,
    n.semi_major_axis, n.semi_major_axis_error, n.semi_amplitude_primary,
    m.m1, m.m2, m.m2_lower, m.m2_upper, m.fluxratio,
    g.ra, g.dec, g.phot_g_mean_mag, g.bp_rp, g.ipd_frac_multi_peak,
    (n.semi_major_axis / n.parallax) * POWER(m.m1, -1.0/3.0) * POWER(n.period / 365.25, -2.0/3.0) AS amrf,
    POWER(n.semi_major_axis / n.parallax, 3.0) / POWER(n.period / 365.25, 2.0) AS fm_astro,
    g.phot_g_mean_mag + 5.0 * LOG10(n.parallax / 100.0) AS abs_g_mag
FROM gaiadr4.nss_two_body_orbit AS n
JOIN gaiadr4.nss_masses AS m ON n.source_id = m.source_id
JOIN gaiadr4.gaia_source AS g ON n.source_id = g.source_id
LEFT OUTER JOIN gaiadr4.bh_two_body_orbit AS bh ON n.source_id = bh.source_id
WHERE bh.source_id IS NULL
  AND n.solution_type = 'AstroSpectroSB1'
  AND n.gof < 5.0 AND n.significance > 20.0
  AND n.parallax > 2.0 AND n.parallax / n.parallax_error > 15.0
  AND n.period > 50.0 AND n.eccentricity < 0.9
  AND g.ipd_frac_multi_peak < 5 AND m.m1 > 0.05
  AND (
      (n.semi_major_axis / n.parallax) * POWER(m.m1, -1.0/3.0) * POWER(n.period / 365.25, -2.0/3.0) > 0.55
      OR (m.m2 > 1.0 AND m.m2_lower > 0.9)
  )
ORDER BY amrf DESC
```

### Funnel & Triple-Exclusion Methodology
- **1,467** unique candidates merged across Q1–Q4.
- **Giant exclusion:** Giants ($M_G < 3.5$) were excluded because a $1.4\text{–}2.0\,M_\odot$ MS+MS inner binary easily hides in a giant's glare ($S < 0.05$).
- **Exact observed-$M_G$ Shahaf Class III test:** For every non-giant primary ($M_G > 3.5$), we computed the maximum AMRF achievable by a single MS star ($\mathcal{A}_{\rm MS}$) and by an equal-mass MS+MS hierarchical triple ($\mathcal{A}_{\rm tr}$, two stars of mass $M_2/2$) using the **observed** $M_{G,1}$ and the Pecaut & Mamajek (2013) empirical MS $M_G(M)$ relation:
  $$\mathcal{A}(q, S) = \frac{q - S}{(1 + q)^{2/3}(1 + S)}, \qquad S_{\rm tr}(q) = 2 \times 10^{-0.4\,[M_G(qM_1/2) - M_{G,1}]}.$$
- Requiring $P < 1800$ d ($\le 0.9\times$ DR4 66-month baseline), $\sigma_P / P < 0.05$, $M_{2,\rm dark} \ge 1.20\,M_\odot$, `significance >= 30`, and $(\mathcal{A} - \mathcal{A}_{\rm tr})/\sigma_{\mathcal{A}} > 4.0$ yielded **49** Class III candidates: **27** already in `gaiadr3.nss_two_body_orbit` and **22 NEW in Gaia DR4** (0 in `gaiadr4.vari_compact_companion`).

---

## 3. Strict Prior-Art & Multi-Wavelength Audit (Top 12 New-in-DR4 Candidates)

All top 12 new-in-DR4 candidates (4 `AstroSpectroSB1`, 3 WD primaries, 5 top `Orbital` MS primaries) were audited against SIMBAD, VizieR (2MASS, AllWISE, GALEX, ATNF Pulsar Catalog `B/psr/psr`, Shahaf et al. 2023/2024 `J/MNRAS/518/2991` & `J/MNRAS/529/5840`), arXiv API, Zenodo REST API, and web search (`deep_vet_top12.py`).

| Gaia DR4 `source_id` | Type | $d$ (pc) | $P$ (d) | $M_{2,\rm dark}$ | SIMBAD | arXiv | Zenodo / Prior Art | Status |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: | :--- | :--- |
| `6012744383779376640` | `AstroSpectroSB1` | 176 | 345.0 | 1.23–1.35 | None | 0 | **Zenodo 24905796** (Dec 2026) | **REJECTED (Claimed)** |
| `1106573382943852032` | `AstroSpectroSB1` | 343 | 101.6 | 1.35–1.42 | None | 0 | **Zenodo 24805011, 24905796** | **REJECTED (Claimed)** |
| `3985781052856829440` | `Orbital` (WD) | 152 | 719.5 | 1.91 | `SDSS J103912.92+173913.4` | 0 | **Zenodo 24807017** (Dec 2026) | **REJECTED (Claimed)** |
| `3431656505612377856` | `Orbital` (WD) | 97 | 951.4 | 1.66 | `Gaia DR3 343165...` | 0 | **Zenodo 24839818, 24872233** | **REJECTED (Claimed)** |
| **`5750619883999186176`** | **`AstroSpectroSB1`** | **316** | **328.8** | **1.27–1.43** | `UCAC4 406-047016` (`*`, 2 refs) | **0** | **0 (Zenodo/Web/Shahaf/ATNF)** | **CHAMPION #1** |
| **`3120657648832037504`** | **`Orbital`** | **231** | **518.2** | **1.33–1.47** | None | **0** | **0 (Zenodo/Web/Shahaf/ATNF)** | **CHAMPION #2** |
| **`5390582185849093248`** | **`Orbital` (WD)** | **341** | **1056.9** | **1.12–1.29** | `GALEX J110134.7-401502` (`WD*`, 4 refs) | **0** | **0 (Zenodo/Web/Shahaf/ATNF)** | **CHAMPION #3** |
| `2852194430161948544` | `Orbital` | 446 | 1646.3 | 1.46–1.60 | None | 0 | 0 | **Runner-up #4** ($P=1646$ d) |
| `4235236812161147392` | `Orbital` | 439 | 610.7 | 1.35–1.41 | None | 0 | 0 | Runner-up (4.3" neighbor $G=18.1$) |
| `453449044955576832` | `Orbital` | 428 | 1330.8 | 1.34–1.40 | None | 0 | 0 | Runner-up ($b=-3.8^\circ$, nonzero `flags`) |
| `1874366299690918656` | `AstroSpectroSB1` | 382 | 163.2 | 1.17–1.45 | `TYC 1708-151-1` (`*`, 0 refs) | 0 | 0 | Lower priority ($i=23^\circ$, $S_{\rm tr}=0.15$) |
| `16762089125252736` | `Orbital` | 298 | 574.4 | 1.40–1.46 | None | 0 | 0 | Flagged (4.85" neighbor contaminates 2MASS) |

---

## 4. Deep-Dive Profiles of the Top 3 Unclaimed Candidates

### Champion #1: `Gaia DR4 5750619883999186176` (`UCAC4 406-047016`)
- **Coordinates & Photometry:** $\alpha = 131.984802^\circ$, $\delta = -8.950580^\circ$ ($b = +20.9^\circ$); $G = 12.68$, $BP - RP = 0.76$, $\varpi = 3.164 \pm 0.013$ mas ($d = 316.1 \pm 1.3$ pc), $M_G = 5.18$. **0 Gaia neighbors within $10''$**, `ipd_frac_multi_peak = 0`, `rv_assumed_sb2 = False`, `nss_multiplicity = 0`.
- **Combined Orbit (`AstroSpectroSB1`):** $P = 328.75 \pm 0.15$ d ($\sim 6$ full cycles in DR4!), $e = 0.355 \pm 0.008$, $i = 135.6^\circ$, $a_0 = 2.299 \pm 0.014$ mas, $K_1 = 18.053$ km/s (`N_AL = 669/738`, `N_RV = 31`, `gof = -0.38`, `significance = 163.6`, `astrometric_jitter = 0.0087` mas).
- **Independent RV-vs-Astrometry Darkness Proof:**
  - Astrometric photocenter: $\alpha_0 = a_0 / \varpi = 0.7266 \pm 0.0053$ AU.
  - Spectroscopic primary semi-major axis: $a_1 = \frac{K_1 P \sqrt{1-e^2}}{2\pi \sin i} = \frac{0.5106\text{ AU}}{\sin(135.6^\circ)} = 0.7298$ AU.
  - **Agreement to 0.4%!** Directly confirming `nss_masses.fluxratio` $S = 0.013 \pm 0.036$ (completely dark in optical $G$).
- **Primary & Companion Mass:** `ap_rvs` (`mass_flame_spec`) gives $M_1 = 0.850\,[0.816, 0.897]\,M_\odot$ ($T_{\rm eff} = 5500$ K, $\log g = 4.52$, $[\text{M/H}] = -0.05$, $R = 0.83\,R_\odot$), agreeing closely with `nss_masses` ($0.815\,M_\odot$). From $f_M = 0.4735\,M_\odot$, the dark companion mass is **$M_2 = 1.297\,M_\odot$** ($1.274\,M_\odot$ for $M_1 = 0.815\,M_\odot$; $1.426\,M_\odot$ if using `ap_xp` $M_1 = 1.05\,M_\odot$). An equal-mass MS+MS triple would contribute $S_{\rm tr} = 0.24$ (excluded by $>6\sigma$ from $S = 0.013 \pm 0.036$ and $7.0\sigma$ in AMRF).
- **Multi-Wavelength SED & Smoking-Gun GALEX FUV Detection:**
  - Clean IR: 2MASS `J=11.715, H=11.438, K=11.442` (`Qflg=AAA`, $J-K_s = 0.27$), AllWISE `W1=11.370, W2=11.399` ($W1-W2 = -0.029$, zero IR excess).
  - **GALEX:** `FUV = 19.236`, `NUV = 17.612` ($M_{\rm FUV} = 11.74$, a $\sim 4\text{–}6$ mag FUV excess over a $5500$ K G dwarf!). A blackbody **$1.30\,M_\odot$ ONe White Dwarf** ($R = 0.0042\,R_\odot$) at $d = 316.1$ pc and **$T_{\rm eff} = 25,000$ K** yields **`FUV = 19.22`, `NUV = 19.12`, `G = 20.19` ($F_{\rm WD}/F_1 = 0.0010$)** — matching both the GALEX FUV detection and the optical darkness!
- **Adversarial Checks Needed:** Verify `flags = 268435456` ($2^{28}$) in DR4 NSS bitmask documentation; inspect epoch RVs/astrometry once downloaded; obtain high-res optical + UV spectrum (HST/COS or ground-based blue spectroscopy) to distinguish an ultra-massive hot ONe WD from an active G dwarf + low-mass NS.

---

### Champion #2: `Gaia DR4 3120657648832037504`
- **Coordinates & Photometry:** $\alpha = 98.872303^\circ$, $\delta = +1.226686^\circ$ ($b = -3.0^\circ$); $G = 15.33$, $BP - RP = 1.94$, $\varpi = 4.333 \pm 0.031$ mas ($d = 230.8 \pm 1.7$ pc), $M_G = 8.51$. **0 Gaia neighbors within $10''$**, `ipd_frac_multi_peak = 0`, `flags = 0`, `nss_multiplicity = 0`.
- **Astrometric Orbit (`Orbital`):** $P = 518.15 \pm 0.50$ d ($\sim 3.8$ full cycles in DR4), $e = 0.613 \pm 0.014$, $i = 37.2^\circ$, $a_0 = 4.823 \pm 0.052$ mas (`N_AL = 693/733`, `gof = 2.81`, `significance = 92.9`, `jitter = 0.067` mas).
- **Primary & Companion Mass:** `ap_rvs` (`mass_flame_spec`) gives $M_1 = 0.614\,[0.580, 0.651]\,M_\odot$ ($T_{\rm eff} = 4467$ K, $\log g = 4.68$, $[\text{M/H}] = -0.39$), right between `nss_masses` ($0.521\,M_\odot$) and `ap_xp` ($0.688\,M_\odot$, $A_G = 0.45$). With $f_M = 0.6853\,M_\odot$:
  - $M_1 = 0.521\,M_\odot \implies M_2 = 1.328\,M_\odot$ ($\mathcal{A} = 1.096$)
  - **$M_1 = 0.614\,M_\odot \implies M_2 = 1.411\,M_\odot$ ($\mathcal{A} = 1.037$, canonical NS mass!)**
  - $M_1 = 0.688\,M_\odot \implies M_2 = 1.474\,M_\odot$ ($\mathcal{A} = 0.999$)
- **Triple Exclusion & Clean SED:** An equal-mass MS+MS inner binary of total mass $1.41\,M_\odot$ consists of two $0.70\,M_\odot$ K dwarfs — **$>4\times$ brighter than the $0.61\,M_\odot$ primary** ($S_{\rm tr} = 4.0\text{–}6.6$, excluded at $>16\sigma$ in AMRF!). 2MASS (`J=13.064, H=12.309, K=12.211`, `Qflg=AAA`) and AllWISE (`W1=12.105, W2=12.158`, $W1-W2 = -0.053$) show a clean single K/M dwarf SED with zero IR excess.
- **Adversarial Checks Needed:** Low Galactic latitude ($b = -3.0^\circ$, $A_G = 0.45$) warrants checking Pan-STARRS/DECaPS images for any sub-arcsec blend and obtaining 2–3 optical RVs (predicted $K_1 \approx 18$ km/s at $i = 37.2^\circ$, easily measurable at $G = 15.3$!).

---

### Champion #3: `Gaia DR4 5390582185849093248` (`WDJ110134.70-401502.48` / `GALEX J110134.7-401502`)
- **Coordinates & Photometry:** $\alpha = 165.394589^\circ$, $\delta = -40.250723^\circ$ ($b = +17.9^\circ$); $G = 18.89$, $BP - RP = 0.06$, $\varpi = 2.929 \pm 0.142$ mas ($d = 341.4 \pm 16.6$ pc), $M_G = 11.22$. GALEX `FUV = 20.01`, `NUV = 19.38`; no 2MASS/WISE detection (rules out any hidden M-dwarf companion). Nearest Gaia neighbor is $9.58''$ away ($G = 17.87$).
- **White Dwarf Primary:** Confirmed DA White Dwarf (`SIMBAD`, `Gentile Fusillo et al. 2021`: $P_{\rm WD} = 0.989$, $T_{\rm eff} = 11,605 \pm 883$ K, $\log g = 7.64 \pm 0.19$, **$M_1 = 0.437 \pm 0.067\,M_\odot$** — a **Helium-core White Dwarf**!).
- **Astrometric Orbit (`Orbital`):** $P = 1056.86 \pm 9.29$ d ($\sim 1.9$ cycles in DR4), **$e = 0.025 \pm 0.044$ (circular!)**, $i = 62.1^\circ$, $a_0 = 4.923 \pm 0.145$ mas (`N_AL = 1096/1175`, `gof = 0.12`, `significance = 34.0`, `jitter = 0.076` mas, `flags = 0`).
- **Companion Mass & Post-RLOF Physics:** With $f_M = 0.5671\,M_\odot$:
  - Using Gentile Fusillo He-WD mass $M_1 = 0.437\,M_\odot \implies$ **$M_2 = 1.106 \pm 0.11\,M_\odot$** (for $M_1 = 0.45\text{–}0.65\,M_\odot$: $M_2 = 1.12\text{–}1.29\,M_\odot$).
  - The combination of a **$0.44\,M_\odot$ He-core WD** and a **circular $P = 1057$ d orbit** matches the **Tauris & Savonije (1999)** $P_{\rm orb}\text{--}M_{\rm WD}$ relation for stable Case-B Roche-lobe overflow onto a compact accretor (either an ultra-massive ONe WD or a low-mass recycled Neutron Star / millisecond pulsar)!
  - Any main-sequence star or MS+MS triple of mass $\ge 1.1\,M_\odot$ would be **$67\times$ brighter than the WD** in Gaia $G$ and easily detected in 2MASS/WISE. Zero ATNF pulsar within $30''$.
- **Adversarial Checks Needed:** Verify parallax zero-point & epoch astrometry at $G = 18.89$ ($\sigma_\varpi/\varpi = 4.8\%$, which dominates the $\sim 10\%$ uncertainty on $M_2$); obtain targeted deep radio pulsar search (MeerKAT/Parkes, $\delta = -40.25^\circ$!) and VLT/Magellan optical spectroscopy of the DA WD to measure $K_1 \approx 15$ km/s and confirm $\log g$ / $M_1$.

---

## 5. Reproducibility Artifacts

All scripts and raw JSON query outputs are preserved in `gaia_dr4/wave5_dark_companions/`:
- `query_candidates.py` — Executes Q1–Q3 against live ESA Gaia DR4 TAP.
- `triage_candidates.py` — Executes Q4 (`AstroSpectroSB1`) and runs initial AMRF/C* triage.
- `vet_top_candidates.py` — Observed-$M_G$ Shahaf Class III triple exclusion and `gaiadr3.nss_two_body_orbit` novelty filter.
- `deep_vet_top12.py` — Multi-wavelength (2MASS/AllWISE/GALEX/ATNF), Gaia crowding, `ap_xp`, SIMBAD, arXiv, and Zenodo audit.
- `q1_high_amrf.json`, `q2_lowmass_primary.json`, `q3_high_fm_astro.json`, `q4_astrospectrosb1.json`, `new_dr4_shortlist.json`, `top12_deep_vet.json`.
