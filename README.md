# Wars, rearmament or Beijing: what moves the prices of military metals?

**Question.** When a war breaks out, do tungsten and antimony become dearer than other industrial metals, or are
their large moves driven by Chinese export policy? And does a war premium last, so that a European buyer should
stock up after an outbreak, or fade?

**Answer so far (research sample, 1999-2019).** War shocks did not raise the price that EU buyers paid for tungsten or
antimony relative to copper and zinc: the 3-month responses are within ±2% and none is significant, although the
design would have seen a 5% response in 78-93% of simulations. After the dated war events (four for tungsten, three
for antimony) the excess price was 14-16% higher three months on and back near zero after a year, but with so few
events this fade is not significant (p 0.13 and 0.05; Holm 0.13 and 0.11). The holdout (2020-01 to 2026-10), which
holds the Chinese export controls and the tests of policy against war (H2) and of rearmament (H4), has not been scored
yet.

| test (research sample) | tungsten | antimony | registered rule | result |
|---|---|---|---|---|
| H1: response of the excess price at 3 months to a 1-s.d. shock, threats / acts | -1.7% / +1.4% | +1.5% / -0.7% | one-sided, Holm, 5% | not supported (Holm p >= 0.77) |
| H3: change in the response from 3 to 12 months after war events | -14 pp (p 0.13) | -15 pp (p 0.05) | permutation, Holm, 5% | not supported (Holm p 0.13, 0.11) |
| Power: H1 with a planted 5% response / H3 with a planted 20% premium that fades | 82-84% / 44% | 78-93% / 50% | | |
| Check: Comext against USGS prices (quarterly changes) | corr 0.33 | | exploratory below 0.3 | tungsten tests stand |

Not investment advice.

## How it was done

- The plan was registered on 2026-12-20 ([PLAN.md](PLAN.md), commit 610696a), before any price series was built;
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
pytest -q
```

## Data and credits

Eurostat Comext (dataset DS-045409); Caldara and Iacoviello (2022) and Iacoviello and Tong (2026) geopolitical risk
indexes; SIPRI Military Expenditure Database; UCDP/PRIO Armed Conflict Dataset 26.1; OECD Inventory of Export
Restrictions on Critical Raw Materials; World Bank and ECB; USGS Mineral Industry Surveys; Fastmarkets public
figures. No source file is redistributed; see DETAILS.md for the citations.

## License

MIT
