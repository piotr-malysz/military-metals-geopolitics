# Wars, rearmament or Beijing: what moves the prices of military metals?

**Question.** When a war breaks out, do tungsten and antimony become dearer than other industrial metals, or are
their large moves driven by Chinese export policy? And does a war premium last, so that a European buyer should
stock up after an outbreak, or fade?

**Answer.** In the prices EU importers paid from 1999 to 2026, wars did not make tungsten or antimony dearer
relative to copper and zinc in a way a buyer could act on. In 1999-2019 the 3-month responses to war shocks are
within ±2% and none is significant, although a 5% response would have been found in 78-93% of simulations. In
2020-2026 only antimony after geopolitical acts rose (+4.5%, Holm p 0.04), partly because copper and zinc fell, and
not in every sensitivity. The largest moves came with China's export measures: antimony's excess price rose by 0.95
in logs in the year after its two tightening steps of 2024 and fell back after the US ban was suspended in 2025.
But the registered test of policy against war (H2) did not pass (for antimony the China measures explain 13% of
monthly changes against 4% for war, p 0.21), and neither did the fade of a war premium (H3) or rearmament (H4).

| test | tungsten | antimony | registered rule | result |
|---|---|---|---|---|
| H1, 1999-2019: response at 3 months to a 1-s.d. shock, threats / acts | -1.7% / +1.4% | +1.5% / -0.7% | one-sided, Holm, 5% | not supported |
| H1, holdout 2020-2026 | +2.1% / +4.6% | -1.4% / **+4.5%** | sign and Holm p < 0.10 | antimony acts passes (Holm p 0.04), the others not |
| H3, 1999-2019: change from 3 to 12 months after war events | -14 pp (p 0.13) | -15 pp (p 0.05) | permutation, Holm, 5% | not supported |
| H3, holdout | +45 pp (p 1.00) | -3 pp (p 0.32) | d < 0 and Holm p < 0.10 | not confirmed |
| H2, 2009-2026: share of monthly changes explained, China / war | 3% / 5% (p 0.80) | 13% / 4% (p 0.21) | bootstrap, Holm, 5% | not supported |
| H4, annual: slope on world military spending growth | 0.28 (p 0.42) | 4.45 (p 0.06) | HAC, Holm, 5% | not supported |
| Power: H1 with a planted 5% response / H3 with a planted 20% premium that fades | 82-84% / 44% | 78-93% / 50% | | |
| Check: Comext against USGS prices (quarterly changes) | corr 0.33 | | exploratory below 0.3 | tungsten tests stand |

![Excess price with events](figures/fig1_excess_price.png)
![Average paths after events](figures/fig2_average_paths.png)
![China's share of EU imports](figures/fig3_china_share.png)

Not investment advice.

## How it was done

- The plan was registered on 2026-12-20 ([PLAN.md](PLAN.md), commit 9ab51ff), before any price series was built;
  the literature behind it is in [LITERATURE.md](LITERATURE.md).
- Prices: three-month value-weighted unit values of EU27 imports from outside the EU (Eurostat Comext), for
  tungstates (HS 284180) and unwrought antimony (HS 811010), against copper and zinc measured the same way.
- War: the Caldara-Iacoviello geopolitical risk index (threats and acts); dated war events where its shock passes
  the 97.5th percentile of 1999-2019. China: eight export measures checked against the official notices.
- Tests: local projections with Newey-West errors (H1), event-date permutation (H3), bootstrap of partial
  R-squared (H2), annual regression on SIPRI military spending (H4); power from planted effects. The code is the
  `warmetals` package; [DETAILS.md](DETAILS.md) has the choices, the full results and the checks.

## Reproduce

```
pip install -r requirements-lock.txt && pip install -e . --no-deps
python -m warmetals data                       # download into data/ (not committed) with SHA-256 in a manifest
python -m warmetals run --sample research      # about 75 seconds
python -m warmetals run --sample holdout       # scores the holdout once; a second run needs --force
python -m warmetals figures                     # the three figures and their data
pytest -q
```

## Data and credits

Eurostat Comext (dataset DS-045409); Caldara and Iacoviello (2022) and Iacoviello and Tong (2026) geopolitical risk
indexes; SIPRI Military Expenditure Database; UCDP/PRIO Armed Conflict Dataset 26.1; OECD Inventory of Export
Restrictions on Critical Raw Materials; World Bank and ECB; USGS Mineral Industry Surveys; Fastmarkets public
figures. No source file is redistributed; see DETAILS.md for the citations.

## License

MIT
