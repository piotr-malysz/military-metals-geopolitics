# Results

`research/` holds the run on the research sample (1999-2019) at the commit recorded in `summary.json`; `holdout/`
holds the single scoring of 2020-01 to 2026-10 (commit 9e36bb6, recorded in `.scored_holdout`), with the registered
H2 and H4 tests (`h2.csv`, `h4.csv`, the latter with the European NATO sensitivity). The figures and their data are
in `../figures`.

| file | content |
|---|---|
| summary.json | commit, war-event threshold and events, H1, H3, the H2 and H4 design checks, the USGS check, floors |
| h1.csv | H1: responses at 3 months, one-sided p, Holm p, verdict |
| h3.csv | H3: events used, b(3), b(12), d, permutation p, Holm p, verdict |
| h2_design.csv, h4_design.csv | H2 and H4 on the research years only (the registered tests run with the holdout) |
| responses.csv | responses of e and of both legs to both shocks, horizons 0-12 |
| event_paths.csv | e, both legs, China's import share and the non-China / China spread, months -3 to +12 around each event |
| power_h1.csv, power_h3.csv | rejection rates with planted effects |
| sensitivities.csv | H1 and H3 under each registered sensitivity |
| war_events.csv, war_events_expected.csv | dated war events; the expected episodes and whether each was flagged |
| check_*.csv | Fastmarkets points, CN8 lines, UCDP episodes, OECD Inventory measures |

Responses are differences of logs. Prices are computed from Eurostat Comext; no third-party price series is
stored here.
