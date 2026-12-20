"""Regressions with Newey-West errors, local projections, Holm, the stationary block bootstrap and permutation of
event dates."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats as sps

from .config import AR_LAGS, MERGE_MONTHS


@dataclass
class Fit:
    coef: pd.Series
    se: pd.Series
    n: int
    k: int

    def t(self, name: str) -> float:
        return float(self.coef[name] / self.se[name])

    def p_greater(self, name: str) -> float:
        return float(sps.t.sf(self.t(name), self.n - self.k))

    def p_less(self, name: str) -> float:
        return float(sps.t.cdf(self.t(name), self.n - self.k))


def newey_west(X: np.ndarray, u: np.ndarray, lags: int) -> np.ndarray:
    """HAC covariance of OLS coefficients, Bartlett kernel."""
    n = X.shape[0]
    xu = X * u[:, None]
    s = xu.T @ xu
    for lag in range(1, min(lags, n - 1) + 1):
        w = 1.0 - lag / (lags + 1.0)
        g = xu[lag:].T @ xu[:-lag]
        s += w * (g + g.T)
    bread = np.linalg.inv(X.T @ X)
    return bread @ s @ bread


class NotEstimable(ValueError):
    pass


def ols(y: pd.Series, X: pd.DataFrame, nw_lags: int) -> Fit:
    """OLS with a constant already in X; columns that are all zero (an event dummy without events in the sample)
    are dropped. Raises NotEstimable when there are fewer months than coefficients or the columns are collinear."""
    X = X.loc[:, (X != 0).any(axis=0)]
    Xa, ya = X.to_numpy(float), y.to_numpy(float)
    if len(ya) <= Xa.shape[1] or np.linalg.matrix_rank(Xa) < Xa.shape[1]:
        raise NotEstimable(f"{len(ya)} months for {Xa.shape[1]} coefficients")
    beta, *_ = np.linalg.lstsq(Xa, ya, rcond=None)
    u = ya - Xa @ beta
    cov = newey_west(Xa, u, nw_lags)
    return Fit(pd.Series(beta, X.columns), pd.Series(np.sqrt(np.diag(cov)), X.columns), len(ya), X.shape[1])


def in_window(idx: pd.PeriodIndex, start: str, end: str) -> np.ndarray:
    return np.asarray((idx >= pd.Period(start, "M")) & (idx <= pd.Period(end, "M")))


def lp_frame(e: pd.Series, regressors: pd.DataFrame, china: pd.DataFrame, h: int, sample: tuple[str, str],
             ar_lags: int = AR_LAGS) -> tuple[pd.Series, pd.DataFrame]:
    """y_t = e(t+h) - e(t-1); X_t = constant, the regressors of month t, lags 1..ar_lags of the change in e and the
    China dummies. A month is kept if t and t+h lie in the sample and every value is present."""
    idx = e.index
    de = e.diff()
    y = (e.shift(-h) - e.shift(1)).rename("y")
    X = pd.DataFrame({"const": 1.0}, index=idx)
    X = X.join(regressors.reindex(idx))
    for k in range(1, ar_lags + 1):
        X[f"de_l{k}"] = de.shift(k)
    X = X.join(china.reindex(idx).fillna(0.0))
    end_ok = pd.Series(idx + h, index=idx) <= pd.Period(sample[1], "M")
    keep = in_window(idx, *sample) & end_ok.to_numpy() & y.notna().to_numpy() & X.notna().all(axis=1).to_numpy()
    return y[keep], X[keep]


def local_projection(e: pd.Series, regressors: pd.DataFrame, china: pd.DataFrame, h: int,
                     sample: tuple[str, str]) -> Fit:
    y, X = lp_frame(e, regressors, china, h, sample)
    return ols(y, X, nw_lags=h + 1)


def holm(pvals: dict[str, float]) -> dict[str, float]:
    """Holm step-down adjusted p-values."""
    keys = sorted(pvals, key=pvals.get)
    m, out, running = len(keys), {}, 0.0
    for i, k in enumerate(keys):
        running = max(running, min(1.0, (m - i) * pvals[k]))
        out[k] = running
    return out


def stationary_bootstrap(n: int, mean_block: float, rng: np.random.Generator, n_out: int | None = None) -> np.ndarray:
    """Politis-Romano: `n_out` (default n) positions in 0..n-1 in blocks of geometric length (mean `mean_block`)
    starting at random, wrapping around."""
    n_out = n if n_out is None else n_out
    starts = rng.random(n_out) < 1.0 / mean_block
    starts[0] = True
    jumps = rng.integers(n, size=n_out)
    block_id = np.cumsum(starts) - 1
    first = np.flatnonzero(starts)
    offset = np.arange(n_out) - first[block_id]
    return (jumps[first][block_id] + offset) % n


def ssr(y: np.ndarray, X: np.ndarray) -> float:
    X = X[:, np.any(X != 0, axis=0)]
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    u = y - X @ beta
    return float(u @ u)


def partial_r2(y: np.ndarray, X: np.ndarray, block: np.ndarray) -> float:
    """(SSR without the block - SSR with all) / SSR without the block; `block` is a boolean mask of columns."""
    full = ssr(y, X)
    restricted = ssr(y, X[:, ~block])
    return (restricted - full) / restricted if restricted > 0 else 0.0


# ------------------------------------------------------------------------------------------- permutation (H3)

def draw_event_sets(eligible: np.ndarray, k: int, n_sets: int, rng: np.random.Generator,
                    gap: int = MERGE_MONTHS) -> np.ndarray:
    """n_sets sets of k positions from `eligible` (integer month positions), each pair more than `gap` apart.
    Returns an (n_sets, k) array."""
    eligible = np.asarray(eligible)
    out = np.empty((n_sets, k), dtype=int)
    for s in range(n_sets):
        for _ in range(1000):
            chosen = []
            for c in rng.permutation(eligible):
                if all(abs(c - x) > gap for x in chosen):
                    chosen.append(c)
                    if len(chosen) == k:
                        break
            if len(chosen) == k:
                out[s] = chosen
                break
        else:
            raise RuntimeError(f"cannot place {k} events {gap} months apart among {len(eligible)} months")
    return out


class EventContrast:
    """d = b(long) - b(short) for an event dummy in two local projections on the same months, with the other
    regressors partialled out once (Frisch-Waugh-Lovell), so that many dummies can be evaluated at once."""

    def __init__(self, y_short: np.ndarray, y_long: np.ndarray, Z: np.ndarray):
        Z = Z[:, np.any(Z != 0, axis=0)]
        self.Z = Z
        self.ZtZ_inv = np.linalg.pinv(Z.T @ Z)
        self.ys = self._resid(y_short[:, None])[:, 0]
        self.yl = self._resid(y_long[:, None])[:, 0]

    def _resid(self, A: np.ndarray) -> np.ndarray:
        return A - self.Z @ (self.ZtZ_inv @ (self.Z.T @ A))

    def contrast(self, D: np.ndarray) -> np.ndarray:
        """D: (n, B) dummies -> (B,) values of d."""
        Dr = self._resid(D)
        den = np.einsum("ij,ij->j", Dr, Dr)
        bs = (Dr.T @ self.ys) / den
        bl = (Dr.T @ self.yl) / den
        return bl - bs

    def coefficients(self, d: np.ndarray) -> tuple[float, float]:
        Dr = self._resid(d[:, None])[:, 0]
        den = Dr @ Dr
        return float(Dr @ self.ys / den), float(Dr @ self.yl / den)


def dummies_from_sets(n: int, sets: np.ndarray) -> np.ndarray:
    D = np.zeros((n, sets.shape[0]))
    D[sets.T, np.arange(sets.shape[0])[None, :]] = 1.0
    return D
