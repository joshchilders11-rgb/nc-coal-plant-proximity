"""Census Bureau approximations for margins of error (90% level) of aggregated ACS estimates.

Formulas: Census Bureau, "Understanding and Using American Community Survey Data"
(2020), chapter 8. They ignore the covariance between areas, so they are approximate.
"""
import numpy as np

Z90 = 1.645


def moe_sum(moes, weights=None, estimates=None):
    """Margin of error of a (weighted) sum.

    With `estimates`, only the largest margin among the zero estimates is kept, as the
    Census Bureau advises: zero counts share one large default margin.
    """
    moes = np.asarray(moes, float)
    weights = np.ones_like(moes) if weights is None else np.asarray(weights, float)
    scaled = weights * moes
    if estimates is not None:
        zero = np.asarray(estimates, float) == 0
        if zero.any():
            scaled = np.append(scaled[~zero], scaled[zero].max())
    return float(np.sqrt(np.sum(scaled ** 2)))


def moe_proportion(num, den, moe_num, moe_den):
    p = num / den
    inside = moe_num ** 2 - p ** 2 * moe_den ** 2
    if inside < 0:                                    # Census fallback: ratio formula
        inside = moe_num ** 2 + p ** 2 * moe_den ** 2
    return float(np.sqrt(inside) / den)


def grouped_quantile(counts, edges, q):
    """Quantile by straight-line interpolation inside income brackets."""
    counts = np.asarray(counts, float)
    cumulative = np.concatenate([[0], np.cumsum(counts)]) / counts.sum()
    i = min(int(np.searchsorted(cumulative, q, side="left")), len(counts))
    i = max(i, 1)
    share = cumulative[i] - cumulative[i - 1]
    part = 0 if share == 0 else (q - cumulative[i - 1]) / share
    return float(edges[i - 1] + part * (edges[i] - edges[i - 1]))


def grouped_median_with_moe(counts, moes, edges):
    """Median and an approximate 90% interval.

    The margin of error of the share of households below the median is carried
    through the same interpolation.
    """
    counts, moes = np.asarray(counts, float), np.asarray(moes, float)
    median = grouped_quantile(counts, edges, 0.5)
    i = int(np.searchsorted(edges, median, side="right")) - 1
    below, total = counts[:i].sum(), counts.sum()
    inside = (median - edges[i]) / (edges[i + 1] - edges[i])
    num_moe = np.sqrt(np.sum(moes[:i] ** 2) + (inside * moes[i]) ** 2)
    p_moe = moe_proportion(below + inside * counts[i], total, num_moe, moe_sum(moes))
    lo = grouped_quantile(counts, edges, max(0.5 - p_moe, 0.001))
    hi = grouped_quantile(counts, edges, min(0.5 + p_moe, 0.999))
    return median, (hi - lo) / 2, lo, hi
