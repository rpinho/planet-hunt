# Retro

Written October 30, 2026, and updated November 13 and November 27. Everything here is a candidate or a negative result. Nothing is a confirmed planet, and
none of our notes has been peer reviewed.

## What we did

I wanted to see how far one person with AI agents could get on a real science problem, using only public data.
Planets are a good test. NASA's TESS light curves are public, and a candidate either shows up again in new data or
it does not. In about two weeks in October we searched several thousand stars and wrote four Research Notes.

These are the false-positive probabilities in the notes, and what they became after we audited all four on
October 30.

| Candidate | Period | Radius | In the note | After the audit |
|---|---|---|---|---|
| TOI-6000 c | 4.21 d | 1.15 R⊕ | 0.089 | 0.059 |
| TOI-4342, third signal | 18.91 d | 2.25 R⊕ | 0.018 | 0.016 |
| TIC 144439305 | 0.94 d | 1.23 R⊕ | 0.008 | 0.0044 (MOLUSC) |
| TOI-4405, third signal | 3.60 d | 1.35 R⊕ | 0.014 | 0.011 (MOLUSC) |
| TIC 101653309 | 0.70 d | 1.30 R⊕ | 0.041 | 0.073 (MOLUSC) |
| TIC 262843927 | 24.11 d, 14.52 d | 2.1, 1.9 R⊕ | 0.027, 0.051 | 0.026, 0.075 |

The TOI-6000 c row keeps all 14 nearby stars. With those stars removed by the pixel test, it goes from 0.049 to
0.0002. Read the MOLUSC values with the caveat under "What broke".

TOI-4342 is the strongest. It shows in all ten transit windows. Its period and size are close to a planet
[Turtelboom et al. (2025)](https://doi.org/10.3847/1538-3881/adcd71) predicted for this system. Eumemic's own rerun
gives [0.0175](https://github.com/eumemic/exoplanets/issues/19), close to ours.

## What the archive lets an outsider do

More than I expected. We found signals below the TESS team's detection cut by stacking many transits on small
stars. We tested whether each dip sits on the target star with difference images. We computed false-positive probabilities with
published tools and Gaia limits. We re-tested signals in sectors the original search never used. We recovered 48 of
60 known TOIs in sectors 104-107 first.

That covers most of a vetting paper. Getting every step right is harder, as the audit below shows.

## What broke

**Validation needs data the archive does not have.** A ground-based transit or high-resolution imaging, to rule out
a nearby eclipsing binary. Radial velocities for a mass. TOI-4342's signal sits at 0.016 against a 0.015 validation
bar, and one ground transit would probably settle it. I
[asked on X](https://x.com/rpinho_sci/status/2113297507002327262) for telescope time on October 22. We did not find
an observer for the October 28 transit.

**There is no route from a community candidate to an observer.** ExoFOP lists community candidates
[only from refereed papers](https://exofop.ipac.caltech.edu/tess/candidate_help.php). Their helpdesk said ours seem
to qualify once accepted. A TESS DDT request needs no paper, which is how Pavel Rabtsevich got 2-minute
observations of his star. But TESS has to be pointing at the target. For ours it either will not be through
September 2028, or it already takes 2-minute data.

**So everything waits on the journal.** We sent four notes to RNAAS between October 12 and 14. They were
acknowledged. 16 to 18 days later there is no decision. I checked 40 recently published RNAAS notes, and the median
from received to accepted was 3 days. I do not know why ours are slow. Another AI-assisted amateur note,
[Kuber Mehta's](https://github.com/Kuberwastaken/planethunt), was declined the day it went in. astro-ph needs an
endorsement from an active astronomer. Nothing goes there until the corrections below are done.

**"Uncatalogued" was rarely "new".** The TOI-4342 signal was on GitHub and X six days before our note. Our first version did not credit it. We made the same mistake twice more. Eumemic's public table had the TOI-6000 c signal on
October 8, four days before I submitted. That note did not credit it.
[Kunimoto et al. (2025)](https://doi.org/10.3847/1538-3881/ae070a) had already published the 14.52-day signal on TIC
262843927, so that one is a recovery, not a find. In open science the prior art lives in repos and threads, and
sometimes in a journal table we did not read.

**All four notes need corrections.** None needs withdrawing. I asked whether we had really checked the other
candidates, so we audited every number and reran the probabilities. Three stars had mixed cadences in one fold, which
our setup did not model correctly. TIC 101653309 nearly doubled. Even if the 5.9-arcsecond star next to it is ruled
out, it only reaches 0.016. The re-tests also ran without an orbit-edge mask Eumemic documented on October 14. With
the mask all six still pass, but the 14.52-day signal rests on one sector. The TOI-6000 note also said I verified
the analysis. I did not, and the correction says what I actually did. All four corrections went to AAS on
October 30, and the corrected versions are public:
TOI-6000 c ([Zenodo 23895484](https://doi.org/10.5281/zenodo.23895484)),
TOI-4342 ([Zenodo 23824790](https://doi.org/10.5281/zenodo.23824790)),
TIC 144439305 ([Zenodo 23836131](https://doi.org/10.5281/zenodo.23836131)) and the combined note
([Zenodo 23895440](https://doi.org/10.5281/zenodo.23895440)).

**The MOLUSC numbers depend on a setting.** MOLUSC limits bound companions. TRICERATOPS zero-pads that list to the
draw count, so the draw count changes the prior. The same inputs give 0.0044 or 0.021 for TIC 144439305, and 0.011
or 0.028 for TOI-4405. So I would not call either of those below the 0.015 bar. That bar was also calibrated on 2-minute
data, and TIC 144439305 is 200-second data.

## After the first notes (November 1 to 13)

We kept searching, and most of what we learned is about where the methods stop working.

**Active M dwarfs are hard to search honestly.** A transit search that models the star's rotation with a Gaussian
process ([TLS](https://github.com/hippke/tls) 2.2) beat our older pipeline on simulated active M dwarfs, by 22 points
of recovery at the same false-alarm rate. On real data it fell apart at the null. We re-searched 10,188 sectors of
1,704 rotating M dwarfs from [Fetherolf et al. (2023)](https://doi.org/10.3847/1538-4365/acdee5). The usual way to
estimate false alarms is to flip the light curve upside down, or shuffle it, and search again. On these stars small
flares become dips when you flip the light curve, so the flipped null runs hot on flaring stars and cold on quiet
ones. Set the threshold where it allows about 3 false alarms in 10,139 searches, and no injected transit at
signal-to-noise 10 survives (0 of 680). Kepler's team
[warned](https://doi.org/10.3847/1538-4365/aab4f9) that inversion only works for false alarms that are symmetric
under it. Flares are not. I think a real search here needs a null built for flaring stars, and I don't know of one
that has been shown to work.

**Gaia's DR3 transit periods are mostly not the planet's period.** Gaia DR3 published 214 transit candidates
([Panahi et al. 2022](https://doi.org/10.1051/0004-6361/202243497)). 184 of them are known planets or TOIs. Gaia's
transit depths match those planets well, but only 18 of the 184 periods match within 0.1%, plus 8 simple aliases.
For Gaia DR4 in December, we will treat Gaia periods as labels, not ephemerides, unless DR4's known planets show they
got much better.

**A published result did not reproduce for us.** [Binnenfeld et al. (2026)](https://arxiv.org/abs/2611.08282) report a
54-day scanning-law peak in 8 of 9 sources of the Gaia DR4 pre-release. Our implementation finds it in none of
them. [ExoPlanetLab](https://arxiv.org/abs/2611.13770) (David Hobbs), a separate public code, also finds no
scan-angle term in those nine sources. So the difference is probably in the inputs, and it is still open.

**Our own published number did reproduce.** The 46% injection pass rate in the TIC 144439305 note came out at 55 of
120 again on freshly downloaded data, with all 120 pass/fail decisions the same.

We also froze two tests before the data exists: the transit windows that
[Pagés Navarrete (2026)](https://arxiv.org/abs/2611.03019)'s resolved periods predict for TESS sectors after 107, and
Eumemic's catalogue as of October 28, before any QLP data from sector 105 on. The first window, in sector 108, came
out unclear.

## November 13 to 27

We checked our own record against outside code and outside benchmarks, ahead of Gaia DR4.

**An outside injection benchmark found a real weakness.** Prizmic published 200 injected transits on real TESS light curves, with his code ([Zenodo 24454447](https://doi.org/10.5281/zenodo.24454447)). We ran our October 22 search on the 199 that passed our replay check. At its frozen thresholds it recovered 32 of the 135 injections with expected S/N >= 10; his search recovered 111. At a threshold matched to his false-alarm rate it recovered 69 of the 135, a paired difference of -31.1 points (95% interval -47.9 to -14.5). Its sector-coverage rule (two earlier sectors plus a holdout season) made 58 of those 135 ineligible. On the 77 eligible ones it recovered 32 at frozen thresholds and his search 63. With the threshold matched to his false-alarm rate on all 80 shared control curves, ours recovered 69 of 77 against his 63, an interval that includes zero (-1.9 to +17.6 points); among the 44 eligible controls ours crossed 12 and his 8. At its frozen thresholds ours crossed 0 of 80 controls and his 12. On the 105 short-period injections a plain box search recovered 97 at the matched rate and ours 56, but only 59 of those were eligible for ours, and on those 59 the box search recovered 55 and ours 56. So on the eligible injections, at the pooled matched cutoff, our recovery caught up with his. That does not prove the detectors are equal: ours crossed more of the eligible controls, the interval still allows a deficit, and the matched screen used full-stack S/N where the frozen search also required confirmation and a holdout. The benchmark brought its own hosts, sectors and cadence choice and no campaign masks, so it measures sensitivity on this set. It does not give a new completeness number for the October survey.

**A rewrite of a standard tool gave different false-positive probabilities.** The [triceratops-2](https://github.com/Holaxis-ai/triceratops-2) rewrite's legacy mode missed the tolerance on 8 of the 19 configurations we had saved. On those eight, the original code (our October 30 copy of [TRICERATOPS](https://pypi.org/project/triceratops/#history), run in a 1.1.0 environment) passed, and reproduced the saved FPP and NFPP exactly on five. The rewrite renormalizes the target flux and its uncertainty in both of its modes. Its legacy mode also takes a base-10 log in the background prior where the original uses a natural log; on the first of five seeds for TOI-6000 c, changing that alone closed 97.8% of the gap. Our original runner treated the light curve as already corrected for dilution. Before comparing FPPs across packages, check both conventions.

**A standard vetter's flags on our candidates were explained.** [LEO-Vetter](https://doi.org/10.3847/1538-3881/ae070a) ran on our eight published signals. On the primary light curves none of them failed any of the five flux tests that are valid at their periods. Five triggered its `chi` cut. Three of those are weak flags under our frozen vetting protocol, and matched injected transits failed the same cut in 10/10, 10/10 and 9/10 trials, which explains them. The other two are sub-day signals where the cut does not apply. Its pixel stage gave two valid flags, both explained: for TOI-6000 c the fit picked up a brightening near an unresolved pair about 108" away, and for TIC 144439305 the offset was 15.043", 0.04" past its 15" cut in one sector. Its code and its paper use different thresholds, so we applied both.

**Small slices of the data did not have the power to find these signals.** We split each candidate's data into pairs of sectors and measured recovery with injections at nearby periods, with the real signal masked and depths one sigma below the published ones. None of the eight signals reached 80% recovery in any pair; the closest was TIC 144439305, 21 of 50 in sectors 103-104. The positive control did reach it. For TOI-6000 c alone we also predicted the [NEMESIS](https://arxiv.org/abs/2611.21758) single-sector statistic: 1.0 to 1.7 per sector on 30-minute data (its Eq. 26, with the unpublished correction factors set to one), against its 6.2 threshold. Of 650 injections at its depth (841 to 1,033 ppm by sector, including 50 in sector 20, where its period lay beyond the search grid), one was recovered at the detection stage and none after vetting. Both results are inconclusive about these signals, not evidence against them, and neither shows that every single-sector search would miss them.

**Our Gaia DR4 orbit search passed an outside simulation.** On the [epochalypse](https://arxiv.org/abs/2611.06915) simulations (Yahalomi et al.), our frozen gate gave 1 false orbit in a stratified sample of 20,000 simulated single stars after the per-star check, so the catalogue-wide bound passed. On the subset that looks like our release-day targets the bound was 0.36%, above the 0.30% limit. Across the full in-baseline sample, at a matched false-alarm rate, it recovered 52.6% of in-baseline periods within 10%, against 38.8% for the published kepmodel baseline and 52.4% for a simple circular fit, so about the same as circular. These are on selected high-S/N systems. A variant we tested for release day, "fix (a)", was not shown to be safe: it lost 1.8 points of recovery with an upper bound of 6.6, above our 5-point limit. So release day keeps the original five-parameter search and runs fix (a) only as a secondary check.

**The Binnenfeld 54-day peak is still open.** We simulated pure noise with Gaia's real sampling for nine sources, 100 draws each. The strongest peak landed in the registered 53.51-54.03 day band in at most 2% of draws when periods from 1 day up were searched, and at most 5% when only periods of 10 days and up were searched. Single draws can put a peak there, but sampling alone did not reproduce his 8 of 9 sources. On the real data we found 0 of 9.

We also checked three outside candidates from Benoit's PHANTOM search with our vetting. We sealed our verdicts before reading his deposited analysis files, though we already knew the published parameters and, for the first two, the open questions in his public notes, including a close neighbour of one. We registered predictions to score if follow-up resolves them before the registration ends on 2027-12-31.

## What I would do differently

Search the community repos and threads for the signal before writing anything.

Line up an observer before the candidate, not after. The transit window does not wait.

And publish the negatives on day one. They turned out to be the most defensible thing we produced. A search of
1,589 targets found nothing clearing every check. We re-tested 4,021 weak signals other searchers had posted and
dropped, and 17 passed against about 3 expected by chance. Our test recovers about half of real signals. So if most
of those 4,021 were planets, around 2,000 should have passed. Most were noise. We ran this before we knew about QLP
orbit-edge ramps, so it has no orbit-edge mask. Two of the 17 have been rerun with one and held. The other 15 have
not.

One caveat, found October 30. A secondary-eclipse check in the 1,589-target search rejects too much. Of 60 injected
planets, 10 failed that check and nothing else. We tried a recalibrated threshold. It recovered more planets, 51 of
60 against 45 in a fresh test. But one more noise control passed, so it failed the bar we set in advance. It also
caught far fewer shallow eclipsing binaries. We kept the old check, so the null stands, but that search was less sensitive
than it should have been.

## Who did this before us

Thank you to:

- [Pavel Rabtsevich](https://x.com/p_rabtsevich/status/2107803696058822742), who started the October wave and showed
  the route: preregistered transit times, then a DDT request.
- [Eumemic](https://github.com/eumemic/exoplanets), who searched 4 million stars and published every signal. Three
  of our four notes build on or credit those tables. The TOI-6000 c note should have and did not.
  [The corrected version](https://doi.org/10.5281/zenodo.23895484) does.
- [Kunimoto et al. (2025)](https://doi.org/10.3847/1538-3881/ae070a), whose catalogue already had our 14.52-day
  signal.
- Carl Ziegler, who sent the numerical SOAR speckle curve for TOI-4405.
- [Mehran Jalali](https://x.com/mehran__jalali/status/2108339123669111033), whose thread gave us the faint-M-dwarf
  and HARPS methods.
- [Samson Fraser](https://github.com/samsonmaximus/rvvet),
  [Paras Chopra](https://github.com/paraschopra/tess-planet-candidates),
  [Aiden Huang](https://github.com/Aidenn8/tess-planet-search),
  [Thomas Marchand](https://github.com/Th0rgal/open-exoplanet-hunt) and
  [Bruno Rahle](https://github.com/brahle/exoplanet-db), for open code and candidate lists.
- [Avijit Thawani](https://github.com/avijit-thawani/tess-niyati-avijit), for retracting two candidates in public
  when the pixels pointed at neighbours.
- The [Planet Hunters TESS](https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/2110)
  volunteers, who vet these posts for free.

- [Avraham Binnenfeld](https://arxiv.org/abs/2611.08282) and co-authors, [David Hobbs](https://github.com/hobbsSe/ExoPlanetLab)
  for ExoPlanetLab, and [Berry Holl](https://doi.org/10.1051/0004-6361/202245353) and co-authors, for the Gaia
  scan-angle work we leaned on.
- [Aviad Panahi](https://doi.org/10.1051/0004-6361/202243497) and co-authors, for the Gaia DR3 transit candidates.

And machine learning on transit data is not new.
[Shallue and Vanderburg (2018)](https://arxiv.org/abs/1712.05044) found Kepler-90i with a neural network.

## Where I think this is going

The good part is real. A careful analysis now costs very little. Code, negatives and predictions can be public on
day one.

The bad part is volume. Around 27 people posted searches like ours, most in the same week. Two stars were claimed
twice, and our own test says most of the crowd's weak signals are noise. arXiv went from 20,569 submissions in September 2024 to 40,363 in September 2026. Now it limits everyone to two a month. With that much coming in, I
think the suspicion is reasonable. The professionals who looked were fair:
[Kevin Hardegree-Ullman](https://bsky.app/profile/kevinkhu.bsky.social/post/3mxi4q6wlfs2m) said confirmation still
needs follow-up by humans.

Meanwhile the labs are partnering with institutions. Inside an institution the tools come with a path to observers
and journals. Outside, the same tools run into endorsements and refereed-only rules.

The bottleneck has moved from finding signals to getting someone to check them. Louder claims make that worse. What
helps is making each claim cheap to check.

## What would make it easier

- An astronomy version of [Hexagon](https://hexagonmath.org/about), the math repository that takes AI-assisted work
  and screens it for scholarship rather than correctness.
- An ExoFOP lane for community candidates with public code and a preregistered ephemeris.
- One shared catalogue of community candidates for novelty checks.
- A list of small-telescope observers willing to take faint M-dwarf candidates.

## Still open

- What RNAAS decides, why it is taking this long, and how it handles the corrections.
- Whether anyone observes the next TOI-4342 transit.
- Whether Pavel's predicted transits show up when TESS observes his star from October 31 to November 26. That is a
  public test of a preregistered AI-assisted prediction.
- Single transits, long periods and the 41 stars whose rotation swamped our search are still unsearched.
- A null for transit searches of flaring M dwarfs that holds up on real data.
- Why our reading of the Gaia DR4 pre-release shows no 54-day feature where Binnenfeld et al. find one.
- How good Gaia DR4's transit periods are, once it is out in December.
