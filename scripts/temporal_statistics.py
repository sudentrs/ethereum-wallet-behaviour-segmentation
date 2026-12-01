"""Statistical helpers for the frozen monthly-state analysis."""
import numpy as np


def holm(p):
    p = np.asarray(p, dtype=float)
    result = np.full(len(p), np.nan)
    valid = np.flatnonzero(np.isfinite(p))
    order = valid[np.argsort(p[valid])]
    result[order] = np.minimum(1., np.maximum.accumulate(p[order] * np.arange(len(order), 0, -1)))
    return result


def transition_stats(a, b, k):
    counts = np.bincount(a.astype(np.int64) * k + b, minlength=k*k).reshape(k, k)
    n = int(counts.sum())
    if not n:
        return counts, np.nan, np.nan, np.nan
    obs = float(np.trace(counts) / n)
    exp = float(counts.sum(1) @ counts.sum(0).astype(float) / n**2)
    return counts, obs, exp, (obs-exp)/(1-exp) if exp < 1 else np.nan


def return_null(s0, s1, s2, k, B, rng):
    """Inputs are restricted to first-step switchers."""
    if not len(s0):
        return np.full(B, np.nan), np.nan
    groups = [np.flatnonzero(s1 == g) for g in np.unique(s1)]
    expected_count = 0.
    for idx in groups:
        expected_count += np.bincount(s0[idx], minlength=k) @ np.bincount(s2[idx], minlength=k).astype(float) / len(idx)
    null = np.empty(B)
    for rep in range(B):
        matches = sum(np.count_nonzero(s0[idx] == rng.permutation(s2[idx])) for idx in groups)
        null[rep] = matches / len(s0)
    return null, expected_count / len(s0)
