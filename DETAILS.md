# Details

How the study was done, the results of the research sample (1999-2019) and of the holdout (2020-01 to 2026-10),
scored once on 2026-12-20 at commit d274b26.

## Method

- **Prices.** For each metal, P_t is the value-weighted unit value of the last three months of EU27 imports from
  outside the EU27 (Comext): the sum of values over the sum of quantities, missing if the three-month quantity is
  below 10% of its 1999-2019 median. Military metals: tungstates (HS 284180; sensitivities 261100 and 810194) and
  unwrought antimony (HS 811010; sensitivity 282580). Controls: copper cathodes (740311) and zinc (790111), measured
  the same way; the control index is the equal-weight mean of their log prices, each minus its 1999-2019 mean.
- **Excess price.** e_t = log P_metal - log index_controls, both in euros; the two legs are reported beside it.
- **War shocks.** For threats (GPRT) and acts (GPRA) of the Caldara-Iacoviello index: the log of the month minus the
  mean log of the previous 12 months, divided by its 1999-2019 standard deviation. **War events:** months whose shock
  to the total index is at or above its 1999-2019 97.5th percentile; months within six months of the previous one
  join its event.
- **China's export measures** (signed +1 tighten, -1 ease, dated by the month of the official notice):

  | month | measure | metal | sign |
  |---|---|---|---|
  | 2014-12 | export quotas abolished from 2015 (after WTO DS431-433) | tungsten | -1 |
  | 2015-04 | export duties abolished from 2015-05-01 | tungsten | -1 |
  | 2016-10 | no antimony in the 2017 export quotas (MOFCOM 60/2016) | antimony | -1 |
  | 2024-08 | export licensing for antimony, MOFCOM/GAC 33/2024 | antimony | +1 |
  | 2024-12 | exports to the US not licensed in principle, MOFCOM 46/2024 | antimony | +1 |
  | 2025-02 | export licensing for tungsten items incl. APT, MOFCOM/GAC 10/2025 | tungsten | +1 |
  | 2025-11 | the US clause of 46/2024 suspended, MOFCOM 72/2025 | antimony | -1 |
  | 2026-07 | 14 EU entities on China's export-control list, MOFCOM 30/2026 | both | +1 |

  Routine renewals (exporter lists, annual quota settings), mining quotas and measures before 2009 are not coded.
- **Local projections.** For h = 0..12, e(t+h) - e(t-1) on a constant, both standardised shocks of month t, three
  lags of the monthly change in e and the metal's China dummies for months t-3..t; Newey-West errors with h + 1 lags.
- **H1 (war premium):** the response at 3 months to threats or acts is positive; four one-sided tests, Holm, 5% in
  1999-2019; in the holdout a test passes if positive with Holm p < 0.10.
- **H2 (policy or war):** from 2009, the monthly change in e on the China dummies (months 0-3) and both shocks (lags
  0-3); the China block's partial R-squared exceeds the war block's; stationary block bootstrap (mean block 6, 2,000
  draws), Holm across metals.
- **H3 (does a premium fade?):** with a dummy for war events, d = b(12) - b(3) < 0; p from 10,000 sets of
  pseudo-events, each at least six months from real events and from each other; Holm across metals.
- **H4 (rearmament):** the change in the annual mean of e in year y+1 on the growth of world military spending
  (SIPRI, constant dollars) in year y; Newey-West with 2 lags; the minimum detectable effect is 2.49 standard errors.
- **Power:** effects planted in research-sample data (500 simulations each). **Samples:** research 1999-2019
  (antimony from 2002), holdout 2020-01 to the last Comext month, scored once.

## Data as used

All files are downloaded at run time into `data/` (not committed) and recorded with their SHA-256 in
`data/manifest.json`. Coverage at the run of 2026-12-20:

| series | source | months |
|---|---|---|
| EU27 imports from outside the EU27, value and quantity, HS 284180, 811010, 261100, 810194, 282580, 740311, 790111, and the same from China | Eurostat Comext DS-045409 (API), reporter EU27_2020, partners EXT_EU27_2020 and CN | 1999-01 (antimony 2002-01) to 2026-10 |
| GPR, GPRT, GPRA (monthly) | Caldara and Iacoviello, data_gpr_export.xls, downloaded 2026-12-20 | 1985-01 to 2026-11 |
| AI-GPR, total, threats and acts (daily, averaged by month) | Iacoviello and Tong, ai_gpr_data_daily.csv, downloaded 2026-12-20 | 1960-01 to 2026-11 |
| world military spending, constant 2024 US$; European NATO members | SIPRI Military Expenditure Database (v1.2 of the 1949-2025 file) | 1988 to 2025 |
| copper, zinc ($/t) | World Bank Pink Sheet, monthly (sensitivity) | to 2026-11 |
| US$ per euro | ECB reference rates, monthly averages | 1999-01 to 2026-11 |
| interstate conflict episodes | UCDP/PRIO Armed Conflict Dataset 26.1 | to 2025 |
| China's export restrictions by HS6 code | OECD Inventory of Export Restrictions on Critical Raw Materials (SDMX API) | 2009 to 2024 |
| tungsten prices quoted in the monthly reports | USGS Mineral Industry Surveys, tungsten, archive 2003-2019 | 203 reports |

Choices made in the code:
- Comext's reporter "EU" changes composition (the UK was a member until 2020), so the fixed EU27_2020 aggregate is
  used, with all partners outside it.
- A month without a Comext record had no recorded imports: its value and quantity count as zero in the three-month
  sums.
- The quantity floor (10% of the median three-month quantity, research sample) is 69 t for tungstates and 515 t for
  unwrought antimony. No month of either primary series fell below it.
- The World Bank control prices are converted to euros with the ECB monthly rate and used month by month.
- European NATO growth (H4 sensitivity) is the log change of the summed spending of the 30 European members of 2025,
  using countries with data in both years.
- Response paths of the two legs use the same specification as e, with lags of the leg's own monthly change.

## War shocks and events

The 97.5th percentile of the research-sample shock to the total GPR index is 0.488 (the log index 63% above its
mean of the previous 12 months). Seven research months reach it; after merging months within six months of each
other, the dated war events are:

| event | in the research sample | in the holdout |
|---|---|---|
| 2001-09 (11 September; 2001-10 to 2001-12 merged) | tungsten only (antimony starts in 2002) | |
| 2003-03 (Iraq) | both metals | |
| 2011-03 (Libya, March 2011) | both | |
| 2014-07 (July 2014) | both | |
| 2022-01 (Russia and Ukraine; 2022-02 to 2022-04 merged) | | both |
| 2023-10 (Israel and Gaza) | | both |
| 2025-06 (Israel and Iran) | | both |
| 2026-03 | | too late for the 12-month outcome |

Of eight episodes the rule was expected to flag, five are within a month of an event (2001-10, 2003-03,
2022-02, 2023-10, 2025-06) and three are not: 1999-03 (Kosovo), 2008-08 (Georgia) and 2014-03 (Crimea). The rule
was not changed. Of the 17 interstate conflict episodes in the UCDP data that start in
1999-2025, 8 start within two months of an event (`results/research/check_ucdp.csv`).

## Research-sample results (1999-2019)

Run on 2026-12-20 at commit 8d01ebd; rerun at the same commit gives identical files. Responses are differences of
logs, shown x100 (for small values about percent). The key numbers were checked
independently: the H1 coefficients and standard errors with statsmodels (HAC, Bartlett, 4 lags), the H3
coefficients by plain OLS, and the event threshold directly from the index.

### H1: war shocks and the excess price at 3 months

Response of e(t+3) - e(t-1) to a one-standard-deviation shock, one-sided tests, Holm over the four:

| metal | shock | response | s.e. | p | Holm p | months |
|---|---|---|---|---|---|---|
| tungsten | threats | -1.7% | 1.8% | 0.82 | 1.00 | 243 |
| tungsten | acts | +1.4% | 1.6% | 0.19 | 0.77 | 243 |
| antimony | threats | +1.5% | 1.9% | 0.20 | 0.77 | 207 |
| antimony | acts | -0.7% | 2.9% | 0.60 | 1.00 | 207 |

**H1 is not supported.** The design could see an effect of the size tested: with 5% per standard deviation
planted, each test rejects in 78-93% of 500 simulations (74-90% with Holm); with 10%, in at least 99.6%. Across all
horizons from 0 to 12 months, no response of e has |t| above 2 (the largest is -1.9, tungsten to threats at 10
months).

### H3: does the premium after war events fade?

| metal | events | b(3) | b(12) | d = b(12) - b(3) | permutation p | Holm p |
|---|---|---|---|---|---|---|
| tungsten | 2001-09, 2003-03, 2011-03, 2014-07 | +16.4% | +2.3% | -14.1 pp | 0.127 | 0.127 |
| antimony | 2003-03, 2011-03, 2014-07 | +14.0% | -1.2% | -15.3 pp | 0.054 | 0.108 |

**H3 is not supported at 5%**, although the point estimates have the expected shape: after the dated events the
excess price was 14-16% higher three months on and back near zero after a year. The test has little power with
three or four events: a premium of 20% that fades fully is detected in 44-50% of simulations, a 10% premium that
halves in 13% (`power_h3.csv`). The estimates rest on few episodes; after 2011-03 alone the rise lasted (tungsten's
e up 0.26 in logs at 3 months and 0.51 at 12).

### H2 and H4 on the research years (design checks only)

The H2 and H4 tests span the holdout and are run once with it. On 2009-2019, with one or two China
events, the partial R-squared of the China block is 1.0% for tungsten and 2.3% for antimony, against 4.1% and 1.2%
for the war block (bootstrap p 0.98 and 0.80). The annual slope of the excess price change on the previous year's
growth in world military spending is 0.33 (s.e. 1.68) for tungsten and 1.57 (s.e. 1.41) for antimony; the minimum
detectable effects are 4.2 and 3.5, that is a 1 percentage point faster growth in spending would have to move the
excess price by about 4% to be seen.

### Sensitivities (reported without a threshold)

H1 stays without support in every variant (the lowest Holm p is 0.07). The H3 difference keeps its sign in all
variants but one (tungsten unwrought, HS 810194, +7 pp, which starts in 2002 and misses the 2001 event); its
unadjusted p ranges from 0.003 (antimony, one-month prices) to 0.65. With the AI-GPR index in place of the classic one
(its shocks and its own dated events), d is -22 pp for tungsten (p 0.07) and -24 pp for antimony (p 0.01), and the
tungsten response to acts at 3 months is +3.4% (p 0.02). Six-month price windows shrink d to -5 and -6 pp. Full table:
`results/research/sensitivities.csv`.

### Checks

- **Comext against USGS (tungsten).** 203 monthly reports were read, 202 with a price month. The correlation of
  quarterly log changes is 0.20 for concentrates (2003-2009, 27 quarters) and 0.43 for APT (2010-2019, 39 quarters),
  0.33 pooled over 66 quarters: above the 0.3 bar, so the tungsten tests stand. The USGS reports quote the U.S.
  free-market APT price, not a European one.
- **Comext against Fastmarkets.** The three-month Comext price was 98% of Fastmarkets' APT cif Rotterdam in December
  2024 (EUR 27.3 against 28.0 per kg of APT), 79% in December 2025 and 36% at the April 2026 peak: in a fast rise the
  customs price lags and understates the spot market. December 2026 has no Comext month yet.
- **Homogeneity.** Each HS6 code has a single CN8 line (28418000, 81101000), so Comext offers no finer code; the
  CN8 and HS6 values differ in some months by up to 2.7% (tungsten) and 0.1% (antimony).
- **OECD Inventory against the China event list.** The Inventory records China's export quota on tungstates with
  an amount to 2013 and an entry without one for 2014, their export tax (5%, 10% on some lines in 2009) set to zero
  in 2015, the antimony export quota to 2016, and a 5% export tax on unwrought
  antimony every year to 2024, so there was no end to code. The tungsten ores still carried a 20% export tax in
  2024. The Inventory ends in 2024. No difference with the event list was found.

## Holdout (2020-01 to 2026-10), scored once

Scored on 2026-12-20 at commit d274b26 (`results/.scored_holdout`). A first attempt at dee3002 stopped in the
sensitivities, because tungsten ores (HS 261100) have only one month above the quantity floor in 2020-2026; the files
it had written were deleted unopened, the code was changed to report such a series as not estimable, and the scoring
was run once more. The primary tests' code did not change between the two. The key numbers were checked
independently as for the research sample (H1 and H4 with statsmodels HAC, the H2 partial R-squared with statsmodels
OLS).

### H1 in the holdout

| metal | shock | response at 3 months | s.e. | p | Holm p |
|---|---|---|---|---|---|
| tungsten | threats | +2.1% | 3.1% | 0.25 | 0.53 |
| tungsten | acts | +4.6% | 5.0% | 0.18 | 0.53 |
| antimony | threats | -1.4% | 1.2% | 0.88 | 0.88 |
| antimony | acts | +4.5% | 1.9% | 0.011 | 0.042 |

One of the four passes the holdout bar (positive, Holm p below 0.10): the response of antimony to acts. It is not a
confirmation of H1, which the research sample did not support (the same response there was -0.7%). Estimated leg by
leg (so the parts do not add up exactly), antimony itself rose 3.3% (t 1.6) and copper and zinc fell 1.9% (t -2.1):
broad-use metals falling after geopolitical acts is part of the result. Across the sensitivities the response keeps
its sign, with unadjusted p from 0.011 (other floors) to 0.45 (AI-GPR); it is above 0.10 with World Bank controls,
six-month windows, antimony oxides and AI-GPR. The `confirmed` column in `results/holdout/h1.csv` applies the holdout
rule on its own.

### H3 in the holdout

| metal | events | b(3) | b(12) | d | p | Holm p |
|---|---|---|---|---|---|---|
| tungsten | 2022-01, 2023-10, 2025-06 | +1.7% | +46.6% | +44.9 pp | 1.00 | 1.00 |
| antimony | 2022-01, 2023-10, 2025-06 | -0.7% | -3.3% | -2.6 pp | 0.32 | 0.65 |

**Not confirmed.** In the holdout there was no premium three months after the events, and for tungsten the excess
price kept rising for a year after June 2025, the months of the price surge that followed China's export licensing.

### H2: Chinese policy or war (2009-01 to 2026-10)

| metal | months | China events | partial R-squared, China block | war block | p | Holm p |
|---|---|---|---|---|---|---|
| tungsten | 214 | 4 | 3.4% | 5.4% | 0.80 | 0.80 |
| antimony | 214 | 5 | 13.2% | 4.2% | 0.21 | 0.43 |

**Not supported.** For antimony the China dummies explain three times as much of the monthly changes as the war
shocks, but the bootstrap cannot exclude that the difference is chance. For tungsten the war block explains more: the
2025-2026 rise came more than three months after the February 2025 licensing rule, outside the window of the China
dummies (months 0 to 3), and the war shocks of those months take part of it.

Event by event (reported without a threshold, `results/holdout/event_paths.csv`): after the antimony licensing of
August 2024 the excess price was 0.52 higher in logs after 3 months and 1.33 after a year; after the ban on exports to
the US of December 2024, 0.39 and 0.58; after the suspension of that ban in November 2025 it fell by 0.63 in 3 months
and 1.06 in 6. After tungsten's licensing of February 2025 it was 0.04 higher after 3 months and 0.33 after a year.
Averaged, the two antimony tightening events were followed by a rise of 0.95 in logs over 12 months, the six war
events with a full year by a fall of 0.11 (figure 2). China's share of the EU's antimony imports fell from about 90%
before 2016 to almost nothing by 2025, while its share of tungstates rose to 90-100% for most of late 2025 and 2026
(figure 3).

### H4: rearmament (annual)

| metal | years | slope on world spending growth | s.e. | p | Holm p | minimum detectable |
|---|---|---|---|---|---|---|
| tungsten | 1999-2025 | 0.28 | 1.45 | 0.42 | 0.42 | 3.6 |
| antimony | 2002-2025 | 4.45 | 2.75 | 0.060 | 0.12 | 6.9 |

**Not supported.** With European NATO members' spending instead (sensitivity) the slopes are 2.35 (p 0.08) and 0.64
(p 0.38).

### Holdout sensitivities

Tungsten ores (HS 261100) cannot be estimated in the holdout (one month above the floor); with a 20% floor or
one-month prices tungsten loses 22 and 42 of its 79 months, so EU imports of tungstates have become thinner. Full
table: `results/holdout/sensitivities.csv`.

## What the results mean

- **A war premium that a buyer should wait out was not found.** The excess price did not rise after war shocks in
  1999-2019, with power to see 5%; in 2020-2026 only antimony after acts passes the holdout bar, partly because copper
  and zinc fell, and not robustly.
- **Whether a premium fades** could not be settled: in 1999-2019 the shape was there (+14-16% after 3 months, near
  zero after a year) but not significant with three or four events, and in 2020-2026 there was no premium to fade.
- **Policy against war (H2)** was not settled by the test; the largest antimony moves of 2024-2026 came
  with China's measures and reversed with the suspension, which the event paths show but the test cannot separate
  from chance with five events.
- **Rearmament (H4)** showed no reliable link at the annual frequency, with low power.
- For a European buyer this points to China's export measures, not outbreaks of war, as the episodes to prepare for,
  as the literature on export restrictions suggests, but the evidence for that is descriptive, not a passed test.

## Credits

Source: Eurostat, Comext dataset DS-045409, accessed 2026-12-20; the unit values, sums, logs and excess prices are
computed here from it. Caldara, D. and M. Iacoviello (2022), "Measuring Geopolitical Risk", AER 112(4), data from
matteoiacoviello.com, downloaded 2026-12-20; Iacoviello and Tong (2026), AI-GPR, same site and date. SIPRI Military
Expenditure Database (only statistics computed from it are published). UCDP/PRIO Armed Conflict Dataset version 26.1
(Gleditsch et al. 2002, JPR 39(5); Davies, Pettersson and Öberg 2026, JPR 63(4)). OECD Inventory of Export
Restrictions on Critical Raw Materials. World Bank Commodity Price Data. ECB reference rates. USGS Mineral Industry
Surveys (prices quoted there from Metal Bulletin and Platts; only correlations are published here). Fastmarkets,
figures from its public articles.
