"""Constants shared by the statistics scripts (permutation tests, bootstrap intervals, power simulations).

Each value is defined here once; the scripts import it, so a page that quotes a p-value, an interval or a power reads
the same setting everywhere.
"""

from __future__ import annotations

#: Seed of every random generator, so a rerun on the same data gives the same p-values, intervals and powers (the
#: tables on the pages were produced with it). Any fixed integer would do; James's decision is only that it is fixed.
SEED = 1

#: Significance level of one test: the conventional two-sided 5 % (Fisher), also the false discovery rate that
#: Benjamini-Hochberg controls.
ALPHA = 0.05

#: Power a study should reach: the conventional 80 % (Cohen 1988).
TARGET_POWER = 0.8

#: Central 95 % interval of a bootstrap or shift-null distribution, as percentiles (the 2.5th and 97.5th).
CI_LOW_PCT, CI_HIGH_PCT = 2.5, 97.5

#: Slack (in the statistic's own units) when a permuted value is compared with the observed one, so values that are
#: equal up to floating-point rounding count as ties, not as "more extreme". It is far below any rounding the tables
#: show (3 to 4 decimals).
PERM_TOLERANCE = 1e-12
