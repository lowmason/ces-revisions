"""Exploratory: does BLS funding predict CES sample quality? The mediation check.

Under the owner's rule (BLS has no control over either term), coverage, C1 and RSE are
partly under BLS's control, so they are candidate mediators between funding and revision
size, not moderators. This script fits only the first link, funding -> sample quality,
one row per fiscal year, total nonfarm. The second link is measured elsewhere: coverage
and RSE in Stage 6 (O14), C1 in Stage 9 (O4).

Regressors: O12's log real budget authority and log actual direct FTE. Contrast: 10% less.
Outcomes (percentage points):
  C1         LABSTAT's first-closing collection rate, mean over each complete fiscal year.
  coverage   Table 1 coverage for benchmark year b (March of b, so FY b); 2012 is missing.
  rse_level  RSE of the level, 2002-2009 (published as 0.1 or 0.2 only).
  rse_change RSE of the one-month change, 2016-2025 (published as 0.1 or 0.2 only).
Forms:
  levels     y on x and a linear fiscal-year trend; Newey-West errors (Bartlett, 2 lags).
  diff       dy on dx and a constant over consecutive years; Newey-West errors (1 lag).
Spans are declared before any fit. See specs/findings/exploratory-interactions.md.
Not pre-registered and not tested.
"""

import math

import numpy as np
import polars as pl
from scipy import stats

from ces_revisions.annual import raw as annual_raw
from ces_revisions.annual.funding_tables import read_funding_table, read_gdpdef
from ces_revisions.annual.funding_tables_long import read_long_table, read_ophnfb
from ces_revisions.first_closing import C1_SERIES
from ces_revisions.funding_staffing import fiscal_year
from ces_revisions.funding_staffing_long import covariates
from ces_revisions.vintages.collection_rates import LABSTAT_SOURCE
from ces_revisions.vintages.raw import PANEL_DIR

LESS_10 = math.log(0.9)
TOTAL_NONFARM = "00"
LAST_FY = 2025
REGRESSORS = {"budget": "log_budget", "fte": "log_fte"}
# (outcome, first fiscal year, last fiscal year), declared before any fit.
SPANS = [
    ("c1", 1982, LAST_FY),
    ("c1", 2004, LAST_FY),
    ("coverage", 2002, LAST_FY),
    ("rse_level", 2002, 2009),
    ("rse_change", 2016, LAST_FY),
]


def newey_west(y: np.ndarray, x: np.ndarray, lags: int):
    """OLS coefficients and Newey-West (Bartlett) standard errors, small-sample scaled."""
    n, k = x.shape
    xtx_inv = np.linalg.inv(x.T @ x)
    beta = xtx_inv @ x.T @ y
    score = x * (y - x @ beta)[:, None]
    meat = score.T @ score
    for lag in range(1, lags + 1):
        weight = 1 - lag / (lags + 1)
        cross = score[lag:].T @ score[:-lag]
        meat += weight * (cross + cross.T)
    cov = xtx_inv @ meat @ xtx_inv * n / (n - k)
    return beta, np.sqrt(np.diag(cov)), n - k


def c1_by_fiscal_year() -> pl.DataFrame:
    rates = pl.read_parquet(PANEL_DIR / "collection_rates.parquet")
    return (
        rates.filter(
            (pl.col("source") == LABSTAT_SOURCE) & (pl.col("series_id") == C1_SERIES)
        )
        .group_by(fiscal_year("reference_month").alias("fiscal_year"))
        .agg(months=pl.len(), c1=pl.col("value").mean())
        .filter(pl.col("months") == 12)
        .drop("months")
    )


def sample_quality_by_fiscal_year() -> pl.DataFrame:
    panel = pl.read_parquet(annual_raw.PANEL_DIR / "sample_panel.parquet")
    return panel.filter(pl.col("sector") == TOTAL_NONFARM).select(
        fiscal_year=fiscal_year("reference_month"),
        coverage="coverage_percent",
        rse_level=pl.when(pl.col("rse_measure") == "level").then("rse_value"),
        rse_change=pl.when(pl.col("rse_measure") == "one_month_change").then(
            "rse_value"
        ),
    )


def fit(rows: pl.DataFrame, outcome: str, regressor: str, form: str):
    fy = rows["fiscal_year"].to_numpy().astype(float)
    y = rows[outcome].to_numpy()
    x = rows[regressor].to_numpy()
    if form == "levels":
        design = np.column_stack([np.ones(len(y)), x, (fy - fy.mean()) / 10.0])
        lags = 2
    else:
        consecutive = np.diff(fy) == 1  # a difference across a missing year is dropped
        y, x = np.diff(y)[consecutive], np.diff(x)[consecutive]
        design = np.column_stack([np.ones(len(y)), x])
        lags = 1
    beta, se, df = newey_west(y, design, lags)
    q = stats.t.ppf(0.975, df)
    lo, hi = sorted(((beta[1] - q * se[1]) * LESS_10, (beta[1] + q * se[1]) * LESS_10))
    return beta[1] * LESS_10, lo, hi, len(y), df


def main() -> None:
    d = annual_raw.RAW_DIR
    covs = covariates(
        read_long_table(d), read_funding_table(d), read_gdpdef(d)[1], read_ophnfb(d)[1]
    ).select("fiscal_year", *REGRESSORS.values())
    quality = sample_quality_by_fiscal_year().join(
        c1_by_fiscal_year(), on="fiscal_year", how="full", coalesce=True
    )
    data = quality.join(covs, on="fiscal_year", how="inner").sort("fiscal_year")

    print("Contrast: 10% less budget or FTE; outcome in percentage points.")
    for outcome, first, last in SPANS:
        rows = data.filter(
            pl.col("fiscal_year").is_between(first, last), pl.col(outcome).is_not_null()
        )
        assert (
            rows.select(pl.col(*REGRESSORS.values()).null_count()).sum_horizontal()[0]
            == 0
        )
        years = rows["fiscal_year"].to_list()
        sd = rows[outcome].std()
        print(
            f"\n{outcome} FY{first}-FY{last}: {len(years)} years "
            f"({years[0]}-{years[-1]}), mean {rows[outcome].mean():.3f}, sd {sd:.3f}"
        )
        for name, column in REGRESSORS.items():
            for form in ("levels", "diff"):
                est, lo, hi, n, df = fit(rows, outcome, column, form)
                print(
                    f"  {name:6s} {form:6s} n={n:2d} df={df:2d}  "
                    f"{est:+.3f} ({lo:+.3f} to {hi:+.3f})"
                )


if __name__ == "__main__":
    main()
