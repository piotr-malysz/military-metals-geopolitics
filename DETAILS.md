# Details

How the registered plan ([PLAN.md](PLAN.md), registered on 2026-12-20 by commit 610696a) was carried out, and the
results of the research sample (1999-2019). The holdout (2020-01 to 2026-10) has not been scored yet.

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

Choices the plan left to the code:
- Comext's reporter "EU" changes composition (the UK was a member until 2020), so the fixed EU27_2020 aggregate is
  used, as the plan's "EU (EU27_2020)" says, with all partners outside it.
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

Of the episodes the plan expected the rule to flag, five are within a month of an event (2001-10, 2003-03,
2022-02, 2023-10, 2025-06) and three are not: 1999-03 (Kosovo), 2008-08 (Georgia) and 2014-03 (Crimea). As
registered, the rule was not changed. Of the 17 interstate conflict episodes in the UCDP data that start in
1999-2025, 8 start within two months of an event (`results/research/check_ucdp.csv`).

## Research-sample results (1999-2019)

Run on 2026-12-20 at commit 97165bd; rerun at the same commit gives identical files. Responses are differences of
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

**H1 is not supported.** The design could see an effect of the size registered: with 5% per standard deviation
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

The registered H2 and H4 tests span the holdout and are run once with it. On 2009-2019, with one or two China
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
  free-market APT price, not a European one (see PLAN.md, "Added after the first run").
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

## Holdout

Not scored. A pre-flight on 2026-12-20 counted, without computing any statistic: 79 months for H1 (2020-01 to
2026-07), three war events with a 12-month outcome for H3 (2022-01, 2023-10, 2025-06) and 33 months eligible for
pseudo-events, 214 months and four (tungsten) or five (antimony) China events for H2 (2009-01 to 2026-10), and ten
months of 2026 for H4.

## Credits

Source: Eurostat, Comext dataset DS-045409, accessed 2026-12-20; the unit values, sums, logs and excess prices are
computed here from it. Caldara, D. and M. Iacoviello (2022), "Measuring Geopolitical Risk", AER 112(4), data from
matteoiacoviello.com, downloaded 2026-12-20; Iacoviello and Tong (2026), AI-GPR, same site and date. SIPRI Military
Expenditure Database (only statistics computed from it are published). UCDP/PRIO Armed Conflict Dataset version 26.1
(Gleditsch et al. 2002, JPR 39(5); Davies, Pettersson and Öberg 2026, JPR 63(4)). OECD Inventory of Export
Restrictions on Critical Raw Materials. World Bank Commodity Price Data. ECB reference rates. USGS Mineral Industry
Surveys (prices quoted there from Metal Bulletin and Platts; only correlations are published here). Fastmarkets,
figures from its public articles.
