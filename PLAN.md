# Wars, rearmament or Beijing: what moves the prices of military metals? Research plan

**Registered on 2026-12-20**, by the commit that removed the draft marker from this paragraph. Up to registration
the only data looked at are those listed under "Data checks before registration". From registration on, the
questions, samples, metals, events, hypotheses, tests and decision rules are fixed; anything added later is listed at
the end under "Added after the first run (not pre-registered)".

## Question

A European buyer of tungsten or antimony (a maker of hardmetal tools, armour or ammunition, for example in the
Polish and European defence build-up) and an investor in these metals face the same question after a war breaks
out: buy now, or wait?

1. Do war shocks raise the prices of metals with military uses (tungsten, antimony) more than those of other
   industrial metals?
2. Or are the large moves in these metals driven by Chinese export policy, with wars a story told afterwards?
3. If there is a war premium, does it last, or does it fade within a year, so that buying after the outbreak pays
   too much?
4. Does rearmament (military spending) lead the prices of these metals over years?

## What is already known

The full review, with every reference checked and annotated, is in [LITERATURE.md](LITERATURE.md) (2026-12-20).
In short:
- **War and geopolitical risk.** Caldara and Iacoviello (2022, AER) measure geopolitical risk from news, split into
  threats and acts; Iacoviello and Tong (2026) score it with a language model daily from 1960. Precious metals
  hedge threats more than acts (Baur and Smales 2020, JBF). Five base metals and platinum respond more to threats
  than to acts, over years rather than months, and more where supply is inelastic (Saadaoui, Smyth and Vespignani
  2024, working paper). After geopolitical shocks broad-use metals fall and are stockpiled, while metals with
  concentrated uses barely react (Saadaoui et al. 2026, working paper). The 2022 invasion moved food and gas far
  more than other markets (Aizenman et al. 2024, EJPE), and in 2023 geopolitical risk moved commodities only weakly
  (Khan, Mejri and Hammoudeh 2024, Energy Economics). Wars cut trade for years (Glick and Taylor 2010, REStat).
- **Tungsten in wartime.** Allied pre-emptive buying in Spain made Germany pay more for tungsten and use less,
  helped by inelastic supply (Caruana and Rockoff 2003, JEH). In the Korean War all metals rose, tin to a record
  in January 1951, prices were then capped, and the US bought domestic tungsten at two to four times the world price
  (Minerals Yearbooks 1951-1954); the 1950-51 boom ended in 1952 (Radetzki and Wårell 2017).
- **Export policy.** WTO disputes DS431-433 found China's export duties and quotas on rare earths, tungsten and
  molybdenum inconsistent with its obligations (reports of 2014). China's market power over tungsten importers rose
  when its export policy turned restrictive (Zhu et al. 2019, Resources Policy). The 2010 cut of rare earth export
  quotas by 37% was followed by a more than tenfold rise in the neodymium oxide price (Shen, Moomy and Eggert 2020,
  Mineral Economics). The OECD Inventory records export restrictions on critical raw materials from official sources
  since 2009; they rose fivefold to 2024. Fragmenting commodity trade widens price gaps between blocs (Alvarez et
  al. 2023, IMF). Antimony disruptions since 1913 were absorbed by price feedback, new supply and recycling (van den
  Brink et al. 2022, RCR); supply shocks to metals last up to five years, demand shocks up to fifteen (Stuermer
  2018, Macroeconomic Dynamics).
- **Defence demand.** NATO's list of 12 defence-critical raw materials (2024) includes tungsten, aluminium and
  platinum but not antimony. Defence is about 3% of world industrial metals demand, up to about 7% for nickel (a
  bank estimate). Equipment procurement has the strongest price response among defence spending categories (CNB
  2026). For antimony, antimonial lead and ammunition were 40% of US use (USGS 2026).
- **Measurement.** Customs unit values are fair price measures for homogeneous goods and biased for heterogeneous
  groups (Silver 2009, 2010). Local projections give responses horizon by horizon (Jordà 2005); with few events,
  inference should use the many periods without one (Conley and Taber 2011).

Not found: a study that separates the effect of wars from that of export policy on tungsten or antimony prices.

Own earlier work this plan builds on:
- commodity-aftershocks: large daily moves in commodity futures behave partly like jumps whose effect on volatility
  fades within days; a shock's aftermath is shorter than GARCH implies.
- eia-inventory-news: news moves energy prices on the release day and leaves nothing to trade afterwards; the edge
  is in forecasting the number. The analogue here: is a war's price effect immediate and over, or slow?
- commodity-sleeve-pl: pre-registration, a holdout scored once, code guards and reporting conventions are reused.

**What this adds:** a pre-registered separation of three channels (war shocks, Chinese supply policy, rearmament)
for the two metals most often called "military", measured with the price that European buyers actually paid, and
turned into a decision rule for a buyer and an investor.

## Information timing

- Customs values record the month goods were imported; they reflect contracts signed earlier, so prices lag spot
  markets. Eurostat publishes a month about six weeks after its end. Effects are therefore measured over windows of
  months, and the event month itself is not counted as "after".
- Events are dated by the day they became public (the GPR day, the announcement date of an export rule).
- Military spending (SIPRI) is annual and published in April for the year before; it enters with a one-year lag.

## Data

| source | content | access | handling |
|---|---|---|---|
| Eurostat Comext, dataset DS-045409 (EU trade since 1988 by HS2-4-6 and CN8) | monthly EU imports, value in EUR and quantity in 100 kg, reporter EU (EU27_2020), partners EXT_EU (all non-EU) and CN | free API, no key | unit value = value / quantity; downloaded at run time |
| World Bank, Commodity Price Data (Pink Sheet), monthly | copper and zinc, from 1960 | free | sensitivity: the controls at exchange prices |
| USGS, Mineral Industry Surveys, tungsten (monthly PDFs, archive from 2003) | tungsten concentrate prices 2003-2009 and European APT prices about 2010-2019 (Metal Bulletin), APT monthly averages 2024-2025 (Argus); 2021-2022 only percentage changes | free | validation of the Comext tungsten price only; parsed at run time; the prices come from Metal Bulletin and Argus, so the series is not committed or published |
| Fastmarkets figures quoted in its public articles | APT cif Rotterdam and Baltimore on a few dates (2024-12-06, 2025-12-05, 2026-04-24 peak, 2026-12-04) | public articles only | validation points, quoted with source; no subscription data |
| Caldara-Iacoviello GPR, monthly file (matteoiacoviello.com, data_gpr_export.xls) | recent index from 10 newspapers, 1985-01 to 2026-11 at the check: GPR (total), GPRT (threats), GPRA (acts), 1985-2019 = 100 | free; the authors ask for the website and the download date to be cited | primary war-shock measure; downloaded at run time |
| AI-GPR (Iacoviello and Tong 2026, matteoiacoviello.com) | daily from 1960, with threats and acts components | free, same request | sensitivity only (a working paper) |
| OECD Inventory of Export Restrictions on Critical Raw Materials | export restrictions by country and HS6 product, from 2009, tungsten and antimony included; official sources only | free | the source of the China event list, with the official notices |
| SIPRI Military Expenditure Database | military spending by country, 1949-2025, constant USD and share of GDP | free for non-commercial use with reference to SIPRI; commercial use (including internal tools) needs a licence | downloaded at run time; only statistics published |
| UCDP datasets (Uppsala) | armed conflicts and events from 1989 | free, no registration; cite the UCDP articles | check of the war-event rule only |
| Official notices of China's Ministry of Commerce and General Administration of Customs | export controls, licences, bans, suspensions and entity lists for tungsten and antimony, with dates | public | the event list, compiled and checked before registration |

Not used: Fastmarkets, Argus, Asian Metal, SMM and Mysteel price histories (subscription); the World Bank and IMF
price lists (no tungsten or antimony; the IMF has cobalt and molybdenum only); CME tungsten futures (first trades
on 2026-12-06 and 2026-12-08, no history yet; noted as the first exchange hedge for the decision section).

## Metals and prices

- **Military metals M:** tungsten, HS 284180 (tungstates, APT included; primary), with HS 261100 (ores and
  concentrates) and HS 810194 (unwrought tungsten) as sensitivities; antimony, HS 811010 (unwrought antimony,
  powders; primary), with HS 282580 (antimony oxides) as a sensitivity. Tungsten is on NATO's list of
  defence-critical raw materials; antimony is not, but is kept for its ammunition use (USGS), and the results are
  reported per metal so that the classification can be judged.
- **Control metals C:** refined copper cathodes 740311 and zinc 790111, measured the same way (Comext, extra-EU).
  Left out: aluminium (on NATO's list), nickel (the largest defence share among base metals), lead (ammunition) and
  tin (Chinese export quotas until 2017). The control index is the equal-weight mean of the two controls' log
  prices, each normalised to its research-sample mean. World Bank monthly prices of copper and zinc are a
  sensitivity.
- **Price:** for each metal, P_t = (V_t + V_t-1 + V_t-2) / (Q_t + Q_t-1 + Q_t-2), the value-weighted unit value of
  the last three months of extra-EU imports. P_t is missing if the three-month quantity is below a floor: 10% of the
  median three-month quantity in the research sample, fixed before any test. The finest code Comext offers is used.
- **Excess price:** e_t = log P_M,t - log index_C,t. Both are in EUR, so the euro largely cancels. Because broad-use
  metals can fall after geopolitical shocks, the two legs, log P_M and log index_C, are always reported beside e.
- **Also reported:** China-only unit values; the spread between non-China and China unit values; China's share of
  EU import quantity, which a binding export restriction should cut (a manipulation check, not a hypothesis).

## Events

- **War shocks (continuous), two of them:** s_t(threats) and s_t(acts): the log of the classic monthly index, GPRT
  for threats and GPRA for acts, minus the mean of its log over the previous 12 months. Used in H1. The same built
  from monthly means of the daily AI-GPR components is a sensitivity.
- **War events (dated).** Months in which the shock to the total index (GPR) is at or above the 97.5th percentile of
  the research sample; events within 6 months of each other are merged into the first. Used in H3. The rule is
  checked against UCDP interstate onsets and major escalations: it is expected to flag at least 1999-03, 2001-10,
  2003-03, 2008-08, 2014-03, 2022-02, 2023-10 and 2025-06; any miss is reported, the rule is not tuned.
- **Sanctions on metal producers** (for example on Russia from 2022) are listed beside the war events they follow,
  because a war can raise a price by cutting supply rather than through demand for weapons.
- **China supply events C (dated, signed).** Measures that tighten (+1) or ease (-1) exports of tungsten or antimony,
  dated by the month of the official announcement. Checked on 2026-12-20 against the notices of China's Ministry of
  Commerce (MOFCOM), the General Administration of Customs (GAC) and the Ministry of Finance, as reported by the IEA
  policy database, Global Trade Alert, WTO notifications, USTR and the Chinese official press. The OECD Inventory's
  annual records are compared with this list when the data are built; a difference is reported, the list is not
  changed.

  | month | measure | metal | sign |
  |---|---|---|---|
  | 2014-12 | export quotas on tungsten (with rare earths and molybdenum) abolished from 2015-01-01, after WTO DS431-433; first 2015 quota notice of 2014-12-29 lists none | tungsten | -1 |
  | 2015-04 | export duties on tungsten (with rare earths and molybdenum) abolished from 2015-05-01 (Ministry of Finance) | tungsten | -1 |
  | 2016-10 | antimony left out of the 2017 export quotas, MOFCOM Announcement 60 of 2016 (2016-10-30), which lists only silver, phosphate rock and licorice; antimony had quotas in 2016 (challenged in WTO DS508/DS509) | antimony | -1 |
  | 2024-08 | export licensing for antimony ores, metal and oxides, MOFCOM/GAC Announcement 33 of 2024 (2024-08-15), effective 2024-09-15 | antimony | +1 |
  | 2024-12 | exports of antimony (with gallium, germanium, superhard materials) to the US not licensed in principle, MOFCOM Announcement 46 of 2024 (2024-12-03) | antimony | +1 |
  | 2025-02 | export licensing for tungsten items, APT included, MOFCOM/GAC Announcement 10 of 2025 (2025-02-04), effective at once | tungsten | +1 |
  | 2025-11 | the US clause of Announcement 46 suspended to 2026-11-27, MOFCOM Announcement 72 of 2025 (2025-11-09) | antimony | -1 |
  | 2026-07 | 14 EU entities put on China's export-control list, barring dual-use items including tungsten and antimony, MOFCOM Announcement 30 of 2026 (2026-07-24), a reply to the EU's 21st sanctions package against Russia | both | +1 |

  Not coded, by rule:
  - routine renewals: the state-trading regime for tungsten and antimony exports (MOFCOM Announcement 68 of 2025 and
    the 2026-2027 lists of December 2025, with 15 tungsten and 11 antimony exporters, the same numbers as before);
    the extension of the US suspension to 2027-01-27 (MOFCOM Announcement 59 of 2026, 2026-11-24), which keeps the
    status quo and falls after the last Comext month;
  - mining quotas (annual tungsten quotas; the antimony mining quota of 2009-2014): not published consistently (a
    2026 tungsten batch was not made public), so neither direction is coded;
  - measures before 2009: the OECD Inventory starts in 2009 and the earlier notices were not compiled, so H2 uses
    2009-01 onwards; this is a limitation for the research sample;
  - the October 2025 package (MOFCOM/GAC Announcements 55-58, MOFCOM 61 and 62) and its suspension (Announcement 70
    of 2025): it covers superhard materials (synthetic diamond), rare earths, rare-earth equipment, lithium batteries
    and graphite anodes, and no tungsten or antimony items;
  - annual export quota settings while quotas existed (tungsten to 2014, antimony to 2016): routine, not coded; only
    the end of each quota regime is coded;
  - export duties on antimony (challenged in WTO DS508): no official date of their end was found before
    registration, so they are left out.
  The 2026-07 event follows EU sanctions on Russia, so it is also listed beside the war events (see "Sanctions on
  metal producers" above).
- **Rearmament R.** Annual growth of world military spending (SIPRI, constant USD); sensitivity: European NATO
  members only.

## Samples

| sample | period | role |
|---|---|---|
| research | 1999-01 (tungsten) or 2002-01 (antimony) to 2019-12 | design, the floor, the event threshold, power |
| holdout | 2020-01 to the last Comext month at the run (2026-10 at the audit) | scored once |

Prior knowledge to declare: the 2025-2026 rise of tungsten and the rise and fall of antimony are public, have been
read about in the news while planning, and a few Comext unit values from those years were seen in the data audit.
The holdout is therefore clean in the sense that the tests, windows and thresholds are fixed before they are
computed, not in the sense that its big moves are unknown. Almost all China events fall in the holdout, so H2 is a
decomposition of known episodes, not a forecast, and is reported that way.

## Hypotheses

Responses are estimated by local projections (Jordà 2005): for each horizon h = 0, ..., 12 months, e(t+h) - e(t-1)
is regressed on the shock in month t, three lags of the monthly change in e, and the China event dummies of months
t-3 to t; Newey-West errors with h + 1 lags. Each test is run for tungsten and antimony separately.

Conventions, fixed with the plan:
- Every regression has a constant. The two war shocks enter the same regression, so each response holds the other
  fixed; each is divided by its standard deviation over 1999-01 to 2019-12, so responses are per standard deviation.
- The China dummies are the metal's own events (an event marked "both" counts for each metal), signed +1 or -1.
- A month t belongs to a sample if t and t + h both lie in it; lags may reach back before its start. A month is
  dropped if any value it needs is missing (a price below the floor is missing).
- Research-sample tests are one-sided at 5% after the Holm correction stated for each hypothesis. A hypothesis that
  the research sample does not support is still scored in the holdout and reported.

- **H1 (war premium).** War shocks raise the excess price of military metals: the response at h = 3 to s(threats) or
  to s(acts) is positive. Four one-sided tests (two metals, two components), Holm-corrected, research sample;
  confirmed in the holdout if the sign holds and the Holm-corrected p < 0.10. The whole response path from 0 to 12
  months is reported, for e and for each leg.
- **H2 (policy or war).** From 2009-01 (the period in which China's measures are coded) to the end of the data,
  Chinese supply events explain more of the monthly changes in e than war shocks: in the regression with both (China
  events as signed dummies for months 0 to +3, both war components with three lags), the partial R-squared of the
  China block exceeds that of the war block. Test: stationary block bootstrap of the difference (mean block 6 months).
  Also reported event by event. Details: Delta e(t) on a constant, the four China dummies and s(threats), s(acts)
  with lags 0 to 3; the partial R-squared of a block is (SSR without the block - SSR with all) / SSR without the
  block; 2,000 bootstrap draws of the months; p is the share of draws with a difference at or below zero; Holm
  across the two metals. Because the span reaches into the holdout, the registered H2 test is run once, with the
  holdout; the research run reports the same statistic for 2009-01 to 2019-12 as a design check only.
- **H3 (does the premium last?).** After dated war events, the excess price falls back: the local-projection
  response to the war-event dummy at h = 12 is below that at h = 3. Test: permutation, with pseudo-events drawn from
  months without a real event within 6 months (10,000 draws), one-sided; Holm across the two metals. The decision
  reading: if H1 and H3 hold, buying after an outbreak paid a premium that faded. Details: the statistic is
  d = b(12) - b(3), from the same local projections with the war-event dummy in place of the shocks; a pseudo-event
  set has as many months as the real set, each at least 6 months from every real event and from the others, among
  months with both the 3- and the 12-month outcome; p is the share of pseudo sets with d at or below the real d. The
  holdout is tested the same way with its own events and pseudo-events; H3 is confirmed there if d < 0 and the
  Holm-corrected p < 0.10. A sample with fewer than two events for a metal is reported as not testable.
- **H4 (rearmament).** Growth in world military spending in year y is positively related to the excess price change
  in year y+1 (annual, 1999-2025; slope test with HAC errors). Expected to have low power; the minimum detectable
  effect is reported beside the result. Details: growth is the log change of world spending in constant USD; the
  excess price change is the mean of e over year y+1 minus that over year y, each year needing at least 9 months;
  Newey-West with 2 lags; one-sided at 5%, Holm across the two metals; the minimum detectable effect is 2.49
  standard errors (80% power). Like H2, it spans the holdout and is run once with it; the research run reports the
  years to 2019 as a design check only.
- **Reported without a threshold:** each event's path of e and of both legs over months -3 to +12; China's share of
  EU import quantity and the China / non-China price spread around each China event and each sanctions date; all
  sensitivities.

Prior expectation: the literature finds metals respond more to threats than to acts and slowly, and that the large
moves in strategic metals followed export policy (rare earths 2010, tungsten and antimony 2024-2026). H2 is likely
to hold for both metals and H1 to be weak in 1999-2026, a period without a war between major consumers; a premium,
if any, is expected to fade (H3). A null result is reported as a result.

## Power

Before any hypothesis is read, each test is run on research-sample data that hold a known effect. For H1, a response
of 5% and of 10% in e at h = 3 per standard deviation of the shock is added to the research series (500 simulations
each, with the series' own residuals resampled in blocks), and the share of rejections is reported beside the
result. For H3, real event months are shifted at random to build event-free series, a premium of 10% and of 20% at
h = 3 that fades by half or fully by h = 12 is added, and the rejection rate is reported the same way.

How the effects are planted: for H1, the monthly changes of e are resampled in stationary blocks (mean length 6)
and cumulated, which removes any link to the shocks, and 0.05 or 0.10 times the standardised shock of month t is
added to the 3-month change e(t+3) - e(t-1); the rejection rate at one-sided 5% is reported unadjusted and with the
Holm correction over the four tests. For H3, a pseudo-event set is drawn as in the test and the path is added to e
in levels: a straight line from 0 at h = -1 to the premium at h = 3, then to half or none of it at h = 12, held
afterwards; each of the 500 simulations is tested with 1,000 permutation draws.

## Checks

- **Comext against USGS (tungsten):** correlation of three-month log changes of the Comext price with the USGS
  European APT price 2010-2019 (and concentrate 2003-2009). If it is below 0.3, the tungsten tests become
  exploratory. Not done: only a few levels were compared by eye in the audit. Details: the USGS price is the
  midpoint of the monthly range quoted; changes are taken over non-overlapping calendar quarters (March, June,
  September, December); if fewer than 20 quarters can be read from the reports, the check is reported as not done and
  the tungsten tests stand.
- **Comext against Fastmarkets:** the four public Fastmarkets points beside the Comext price of the same months.
- **Homogeneity (Silver 2010):** the tungstate code mixes products; if Comext offers finer CN8 codes for the same
  goods, their unit values are compared with the HS6 price, and the finest consistent code is used.
- **Event rule:** the war-event rule against the UCDP list (see "Events").
- **Sensitivities:** the World Bank control index; a floor of 5% and 20%; one-month and six-month price windows;
  the alternative HS codes; China-only prices; leaving out 2020-03 to 2020-06 (pandemic shipping); the classic GPR
  AI-GPR threats and acts instead of the classic index.
- **Unit tests:** unit values from synthetic value and quantity; the floor; no look-ahead in s_t (data after month
  t leave s_t unchanged); permutation p-values on synthetic data with and without a planted effect.

## Evaluation

- Monthly log prices; local projections with Newey-West standard errors (h + 1 lags); permutation and stationary
  block bootstrap tests as stated; Holm within each hypothesis as stated.
- The holdout is scored once, with the code at a recorded commit.

## Code guards

As in commodity-sleeve-pl: `run` stops while the first paragraph of this file starts with `**DRAFT`; scoring the
holdout writes `results/.scored_holdout` with the commit and time, and a second run needs `--force` and an entry
under "Added after the first run".

## Data use

- Eurostat: reuse with acknowledgement of the source (to confirm against Eurostat's copyright notice).
- USGS prices quoted from Metal Bulletin and Argus, SIPRI and Fastmarkets: only statistics computed from them are
  published; no series is committed. data/ is in .gitignore.
- GPR: cited with the website and the download date; UCDP: the requested articles cited.

## What the answer would mean for a decision

- For a buyer: whether to stock up after a war breaks out (H1, H3), or instead to watch Chinese export policy and
  hold a strategic stock bought in calm times (H2); from 2027, whether the CME tungsten contract, settled on the
  Rotterdam APT price, is the hedge for the risk that actually moves the price.
- For an investor: whether buying these metals after an outbreak paid, and in which metals the war channel can be
  traded at all.

## Repository layout (proposed)

```
warmetals/
    config.py      every pre-registered parameter
    data.py        Comext, World Bank, USGS MIS parser, GPR, SIPRI, UCDP; SHA-256 manifest
    prices.py      unit values, the floor, three-month prices, the control index, excess prices
    events.py      war shocks and events, China events, rearmament
    tests_stats.py regressions with HAC errors, permutation and block bootstrap, Holm
    power.py       planted-effect simulations
    analysis.py    H1-H4, sensitivities
    guard.py, report.py, cli.py
tests/
results/
PLAN.md, README.md, DETAILS.md
```

README in the usual form: the question, a one-line answer, a table of key results and three figures: (1) the
excess price of tungsten and antimony with war and China events marked; (2) the average path of e after war events
and after China tightening events, months -3 to +12; (3) China's share of EU imports around the China events.

## Decisions

None open. The repository's name is left to the owner and is not part of the plan.

Closed on 2026-12-20:
- Fastmarkets history: not bought; Comext is the price, Fastmarkets public points a check.
- Export duties on antimony: no official end date found, so not coded.
- War events: the 97.5th percentile of the research sample, events within 6 months merged.
- China events: the list in "Events", checked against the official notices; mining quotas not coded.
- Metals: tungsten and antimony only.
- War shocks: the classic Caldara-Iacoviello index (peer-reviewed) is primary, AI-GPR a sensitivity.
- Control basket: copper and zinc.
- Horizons: the premium at 3 months (H1) and its fade from 3 to 12 months (H3); responses are estimated and
  reported to 12 months.
- The daily layer (S1, palladium and gold against copper on daily geopolitical shocks): dropped.

## Data checks before registration (2026-12-20)

The data audit read only the following; no excess price, regression, event window or test was computed.
- Comext: availability of HS 284180 (CN 1988-01 to 2026-10, 456 months with data; extra-EU 1999-01 to 2026-10, 334
  months), 811010 (2002-01 to 2026-10 extra-EU), 282580, 261710, 261100 and 810194 (CN). Unit values seen: about 20
  months of 284180 (CN and extra-EU, every few years from 1988 and quarterly in 2024-2026) and 12 months of 811010
  (CN and extra-EU, 2005-2026). Quantities of 284180 are tens to a few hundred tonnes a month and near zero in some
  months, hence the floor; extra-EU antimony imports were about 870-2,300 tonnes a month in the months seen.
- USGS tungsten reports: price passages read for 2003-12, 2007-12, 2010-12, 2013-12, 2016-12, 2019-12, 2021-06,
  2022-12, 2024-12, 2025-12 and 2026-09 (the last has no price).
- Fastmarkets public figures for 2024-12, 2025-12, 2026-04 and 2026-12 (from its articles).
- World Bank and IMF price lists: checked for tungsten and antimony (absent). GPR daily file: downloaded, not read.
  UN Comtrade: one preview request (US imports of 284180, 2025-01), which works without a key.
- Comext, control metals (2026-12-20, after the basket was decided): HS 740311 and 790111, extra-EU, have a
  quantity in all 334 months from 1999-01 to 2026-10; only the count of months was read, no value.
- Caldara-Iacoviello monthly file (2026-12-20): column names and date ranges only; GPR, GPRT and GPRA run from
  1985-01 to 2026-11, the historical series GPRH, GPRHT and GPRHA from 1900-01. No value was read.
- China event list (2026-12-20): dates and contents checked against the official notices and the trackers named in
  "Events"; no price was looked at for the purpose.
- Literature review (LITERATURE.md), 2026-12-20: no data were read; the price facts it quotes come from the
  publications themselves.

## Added after the first run (not pre-registered)

2026-12-20, found while writing the code (commit 8d01ebd), before any test was run:
- The USGS monthly reports quote the U.S. free-market APT price (from Metal Bulletin, later Platts), not a European
  one as "Data" says. The Comext check uses that price from 2010 and concentrates before, as registered otherwise.
  The reports for 2008-07 to 2010-06 and for 2014-01 to 2014-09 each cover three or six months; their prices are read
  month by month, and every price is dated by the month it refers to, which in 2003-2007 is often the month after
  the report.
- Comext: the reporter is the fixed EU27_2020 aggregate and the partner EXT_EU27_2020, as "EU (EU27_2020)" in
  "Data" says; Comext's "EU" changes composition and counted the UK as a member until 2020.
- Eurostat's terms were confirmed: reuse is allowed with the source acknowledged and changes stated.

2026-12-20, research run (`results/research`, commit 8d01ebd): run as registered; nothing was changed after the
results were seen. The OECD Inventory agrees with the China event list (tungsten export quotas to 2014 and the
tungstate export tax to 2015; antimony export quotas to 2016; a 5% export tax on unwrought antimony every year to
2024, so no end to code). Each primary HS6 code has a single CN8 line, so no finer code exists. Details and results:
DETAILS.md.

2026-12-20, holdout (`results/holdout`): scored once at commit d274b26, as the owner asked. A first attempt at commit
dee3002 stopped in the sensitivities (tungsten ores, HS 261100, have one month above the floor in 2020-2026, so their
regression has no solution); the files it had written were deleted unopened and no marker was written. The code was
changed to report such a series as not estimable, and the scoring was run once; the primary tests' code was the same
in both. The holdout rule for H1 ("confirmed if the sign holds and the Holm-corrected p < 0.10") is applied as
written; where the research sample did not support a test, a pass in the holdout is reported as a holdout finding,
not a confirmation. Figures for the README were drawn after scoring (`figures/`).
