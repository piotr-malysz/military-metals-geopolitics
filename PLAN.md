# Wars, rearmament or Beijing: what moves the prices of military metals? Research plan

**DRAFT of 2026-12-20, not registered.** Nothing here is fixed until the open decisions at the end are closed and
the commit that removes this bold marker is made. Up to registration the only data looked at are those listed under
"Data checks before registration". From registration on, the questions, samples, metals, events, hypotheses, tests
and decision rules are fixed; anything added later is listed at the end under "Added after the first run (not
pre-registered)".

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

- Caldara and Iacoviello (2022), American Economic Review 112(4), 1194-1225: a news-based index of adverse
  geopolitical events and risks (GPR), daily from 1985 and monthly from 1900, with separate "threats" and "acts".
  The AI-GPR index (Federal Reserve, 2026) scores newspaper articles with a language model, daily from 1960, with
  threats and acts components and separate oil threats and acts.
- Tungsten demand is led by cemented carbides for tools (USGS, Mineral Commodity Summaries); China mined close to
  80% of world tungsten in 2025. China introduced export licensing for tungsten (with APT) on 2025-02-04; the
  Rotterdam APT price rose more than sixfold while the China price rose far less, so the market split in two.
- Antimony: defence uses, ammunition among them, are a small share of world demand (Fastmarkets, 2026); in the US,
  antimonial lead and ammunition were 40% of metal uses (USGS, 2026). China restricted antimony exports from
  2024-09, banned exports to the US in 2024-12 and suspended that ban in 2025-11; prices rose several times over and
  then fell back as demand was destroyed and substitutes came in (CRU, 2026).
- To do before registration: a search of the academic literature on (a) wars and commodity prices, (b) export
  restrictions and prices of critical minerals (the WTO rare earths, tungsten and molybdenum dispute, DS431-433,
  and the 2010 rare earth episode), (c) customs unit values as price proxies. Entries are added with full
  references after they are checked.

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
| World Bank, Commodity Price Data (Pink Sheet), monthly | aluminium, copper, lead, nickel, tin, zinc, from 1960 | free | sensitivity control index |
| USGS, Mineral Industry Surveys, tungsten (monthly PDFs, archive from 2003) | tungsten concentrate prices 2003-2009 and European APT prices about 2010-2019 (Metal Bulletin), APT monthly averages 2024-2025 (Argus); 2021-2022 only percentage changes | free | validation of the Comext tungsten price only; parsed at run time; the prices come from Metal Bulletin and Argus, so the series is not committed or published |
| Fastmarkets figures quoted in its public articles | APT cif Rotterdam and Baltimore on a few dates (2024-12-06, 2025-12-05, 2026-04-24 peak, 2026-12-04) | public articles only | validation points, quoted with source; no subscription data |
| Caldara-Iacoviello GPR and AI-GPR (matteoiacoviello.com) | GPR daily from 1985 and monthly from 1900; AI-GPR daily from 1960 with acts and threats | free; the authors ask for the website and the download date to be cited | downloaded at run time |
| SIPRI Military Expenditure Database | military spending by country, 1949-2025, constant USD and share of GDP | free for non-commercial use with reference to SIPRI; commercial use (including internal tools) needs a licence | downloaded at run time; only statistics published |
| UCDP datasets (Uppsala) | armed conflicts and events from 1989 | free, no registration; cite the UCDP articles | check of the war-event rule only |
| Official notices of China's Ministry of Commerce and General Administration of Customs | export controls, licences, bans, suspensions and entity lists for tungsten and antimony, with dates | public | the event list, compiled and checked before registration |
| ArturSepp/TrendFollowingSystems (as in commodity-sleeve-pl) | daily futures: gold, silver, platinum, palladium, copper | free, GitHub | secondary daily layer only |

Not used: Fastmarkets, Argus, Asian Metal, SMM and Mysteel price histories (subscription); the World Bank and IMF
price lists (no tungsten or antimony; the IMF has cobalt and molybdenum only); CME tungsten futures (first trades
on 2026-12-06 and 2026-12-08, no history yet; noted as the first exchange hedge for the decision section).

## Metals and prices

- **Military metals M:** tungsten, HS 284180 (tungstates, APT included; primary), with HS 261100 (ores and
  concentrates) and HS 810194 (unwrought tungsten) as sensitivities; antimony, HS 811010 (unwrought antimony,
  powders; primary), with HS 282580 (antimony oxides) as a sensitivity.
- **Control metals C:** aluminium 760110, refined copper cathodes 740311, unwrought nickel 750210, zinc 790111, tin
  800110, measured the same way (Comext, extra-EU). Lead is left out because of its ammunition use; copper and
  nickel have defence uses too, but a small share of demand. The control index is the equal-weight mean of the
  controls' log prices, each normalised to its research-sample mean. The World Bank index of the same metals is a
  sensitivity.
- **Price:** for each metal, P_t = (V_t + V_t-1 + V_t-2) / (Q_t + Q_t-1 + Q_t-2), the value-weighted unit value of
  the last three months of extra-EU imports. P_t is missing if the three-month quantity is below a floor: 10% of the
  median three-month quantity in the research sample, fixed before any test.
- **Excess price:** e_t = log P_M,t - log index_C,t. Both are in EUR, so the euro largely cancels.
- **Also reported:** China-only unit values; the spread between non-China and China unit values; China's share of
  EU import quantity, which a binding export restriction should cut (a manipulation check, not a hypothesis).

## Events

- **War shocks W (continuous).** s_t = log of the month's mean AI-GPR acts index minus the mean of the same over the
  previous 12 months. Used directly in H1.
- **War events (dated).** Months with s_t at or above the 97.5th percentile of the research sample; events within 6
  months of each other are merged into the first. The rule is checked against UCDP interstate onsets and major
  escalations: it is expected to flag at least 1999-03, 2001-10, 2003-03, 2008-08, 2014-03, 2022-02, 2023-10 and
  2025-06; any miss is reported, the rule is not tuned.
- **China supply events C (dated, signed).** Announcements by China's Ministry of Commerce or Customs that tighten
  (+1) or ease (-1) exports of tungsten or antimony. Draft list, every entry to be checked against the official
  notice before registration:
  - 2015 (date to check): export quotas on tungsten (and molybdenum and rare earths) removed after the WTO ruling, -1;
  - 2024-08-15: antimony export controls announced, effective 2024-09-15, +1;
  - 2024-12-03: exports of antimony (with gallium and germanium) to the US banned, +1;
  - 2025-02-04: export licensing for tungsten products, APT included, +1;
  - 2025-11-09: the US-specific antimony ban suspended, -1;
  - 2025-12 (date to check): tungsten export licences limited to 15 firms for 2026-2027, +1;
  - 2026-07 (date to check): 14 European entities added to the antimony export-control list, +1;
  - annual tungsten mining quotas: included only if a rule for a "large" change can be fixed before registration.
- **Rearmament R.** Annual growth of world military spending (SIPRI, constant USD); sensitivity: European NATO
  members only.

## Samples

| sample | period | role |
|---|---|---|
| research | 1999-01 (tungsten) or 2002-01 (antimony) to 2019-12 | design, the floor, the event threshold, power |
| holdout | 2020-01 to the last Comext month at the run (2026-10 at the audit) | scored once |
| daily (secondary) | 1985-01 to 2026-07-10 (the futures file's end), research to 2019-12 | S1 only |

Prior knowledge to declare: the 2025-2026 rise of tungsten and the rise and fall of antimony are public, have been
read about in the news while planning, and a few Comext unit values from those years were seen in the data audit.
The holdout is therefore clean in the sense that the tests, windows and thresholds are fixed before they are
computed, not in the sense that its big moves are unknown. Almost all China events fall in the holdout, so H2 is a
decomposition of known episodes, not a forecast, and is reported that way.

## Hypotheses

Each test is run for tungsten and antimony separately, with a Holm correction across the two.

- **H1 (war premium).** War shocks raise the excess price of military metals: in the regression of the monthly
  change in e on s_t and its first three lags (Newey-West, 6 lags), the sum of the four coefficients is positive.
  One-sided test at 5%, research sample; confirmed in the holdout if the sign holds and p < 0.10.
- **H2 (policy or war).** Over the whole sample, Chinese supply events explain more of the excess-price changes than
  war shocks: in the regression with both (China events entered as signed dummies for months 0 to +3), the partial
  R-squared of the China block exceeds that of the war block. Test: stationary block bootstrap of the difference
  (mean block 6 months); also reported event by event.
- **H3 (does the premium last?).** After war events, the excess price falls back: e(t+12) - e(t+3) is negative on
  average, where t is the event month. Test: permutation, with pseudo-events drawn from months without a real event
  within 6 months (10,000 draws), one-sided. The decision reading: if H1 and H3 hold, buying after the outbreak paid
  a premium that faded.
- **H4 (rearmament).** Growth in world military spending in year y is positively related to the excess price change
  in year y+1 (annual, 1999-2025; slope test with HAC errors). Expected to have low power; the minimum detectable
  effect is reported beside the result.
- **S1 (daily, secondary).** On days in the top 1% of daily GPR acts shocks, palladium (with Russia as a large
  supplier) and gold outperform copper over the following five sessions (permutation test, research sample to
  2019, confirmed on 2020-2026). This shows whether the daily channel of war runs through supply (palladium) or
  safety (gold) in metals that can be measured daily.
- **Reported without a threshold:** each event's path of e over months -3 to +12; China's share of EU import
  quantity and the China / non-China price spread around each China event; all sensitivities.

Prior expectation: from the 2024-2026 episodes, H2 is likely to hold for both metals and H1 to be weak; a war
premium, if any, is expected to be small and short (H3). A null result is reported as a result.

## Power

Before any hypothesis is read, each test is run on research-sample data that hold a known effect: event effects are
removed (pseudo-series with the real event months shifted at random), and a premium of 10% and of 20% in e over
months 0 to +3 is added at the event months (500 simulations each). The share of rejections is reported beside the
result; for H1 also the slope of the effect on s that would be detected half the time.

## Checks

- **Comext against USGS (tungsten):** correlation of three-month log changes of the Comext price with the USGS
  European APT price 2010-2019 (and concentrate 2003-2009). If it is below 0.3, the tungsten tests become
  exploratory. Not done: only a few levels were compared by eye in the audit.
- **Comext against Fastmarkets:** the four public Fastmarkets points beside the Comext price of the same months.
- **Event rule:** the war-event rule against the UCDP list (see "Events").
- **Sensitivities:** the World Bank control index; a floor of 5% and 20%; one-month and six-month price windows;
  the alternative HS codes; China-only prices; leaving out 2020-03 to 2020-06 (pandemic shipping); the classic GPR
  acts index instead of AI-GPR.
- **Unit tests:** unit values from synthetic value and quantity; the floor; no look-ahead in s_t (data after month
  t leave s_t unchanged); permutation p-values on synthetic data with and without a planted effect.

## Evaluation

- Monthly log changes; Newey-West standard errors (6 lags); permutation and stationary block bootstrap tests as
  stated; Holm within each hypothesis across the two metals.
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
    data.py        Comext, World Bank, USGS MIS parser, GPR, SIPRI, UCDP, Sepp file; SHA-256 manifest
    prices.py      unit values, the floor, three-month prices, the control index, excess prices
    events.py      war shocks and events, China events, rearmament
    tests_stats.py regressions with HAC errors, permutation and block bootstrap, Holm
    power.py       planted-effect simulations
    analysis.py    H1-H4, S1, sensitivities
    guard.py, report.py, cli.py
tests/
results/
PLAN.md, README.md, DETAILS.md
```

README in the usual form: the question, a one-line answer, a table of key results and three figures: (1) the
excess price of tungsten and antimony with war and China events marked; (2) the average path of e after war events
and after China tightening events, months -3 to +12; (3) China's share of EU imports around the China events.

## Open decisions

1. Name of the repository: proposal `commodity-war-premium`.
2. Metals: tungsten and antimony only, or also bismuth, molybdenum or rare earths (more events, less "military")?
   The control list as above, or without copper and nickel?
3. The war-event threshold (97.5th percentile, 6-month merging) and the shock (AI-GPR acts, or classic GPR acts).
4. The China event list: each entry checked against the official notice; mining quotas in or out.
5. Windows: 0 to +3 months for the premium and +3 to +12 for its fade.
6. The daily layer S1: keep or drop.
7. Buy Fastmarkets history for an exact Rotterdam price: no by default.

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
