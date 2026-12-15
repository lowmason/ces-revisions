"""Exploratory: the other interactions whose terms BLS does not control, total nonfarm.

Outcome: absolute revision in percent of the month's level (O12's main months), FY1979-FY2025.
A. Recession x 5-week interval      (FY and calendar-month fixed effects)
B. Recession x detrended real budget (no FY fixed effects: trend, month effects, 5-week)
C. Holiday in final week x budget    (FY and calendar-month fixed effects)
Recession months are NBER's: the month after each peak through the trough (Wikipedia's list,
which cites NBER's chronology). A holiday in the final week is a release whose window to the
release date is 3 business days longer than its window to first closing, not 4.
Errors clustered by fiscal year (CR1), t on G-1 degrees of freedom.
See specs/findings/exploratory-interactions.md. Not pre-registered and not tested.
"""

import math
from datetime import date

import numpy as np
import polars as pl
from scipy import stats

from ces_revisions.annual import raw as annual_raw
from ces_revisions.annual.funding_tables import read_funding_table, read_gdpdef
from ces_revisions.annual.funding_tables_long import read_long_table, read_ophnfb
from ces_revisions.collection_window import absolute_revisions, ols_clustered
from ces_revisions.funding_staffing_long import (
    covariates,
    latest_levels,
    revision_sample,
)
from ces_revisions.vintages.raw import PANEL_DIR

LESS_10 = math.log(0.9)
NBER = [  # (peak, trough)
    ((1980, 1), (1980, 7)),
    ((1981, 7), (1982, 11)),
    ((1990, 7), (1991, 3)),
    ((2001, 3), (2001, 11)),
    ((2007, 12), (2009, 6)),
    ((2020, 2), (2020, 4)),
]


def in_recession(month: date) -> bool:
    key = (month.year, month.month)
    return any(peak < key <= trough for peak, trough in NBER)


days = pl.read_parquet(PANEL_DIR / "collection_days.parquet")
panel = pl.read_parquet(PANEL_DIR / "panel.parquet")
sample = revision_sample(absolute_revisions(panel, days), days, latest_levels(panel))
d = annual_raw.RAW_DIR
covs = covariates(
    read_long_table(d), read_funding_table(d), read_gdpdef(d)[1], read_ophnfb(d)[1]
).filter(pl.col("fiscal_year").is_between(1979, 2025))
fy_all = covs["fiscal_year"].to_numpy().astype(float)
coef = np.polyfit(fy_all, covs["log_budget"].to_numpy(), 1)
covs = covs.with_columns(
    budget_dev=pl.col("log_budget") - (coef[0] * pl.col("fiscal_year") + coef[1])
)
rows = (
    sample.filter(pl.col("sample") == "main", pl.col("fiscal_year") <= 2025)
    .join(covs.select("fiscal_year", "budget_dev"), on="fiscal_year", how="left")
    .join(days.select("reference_month", "first_closing_days"), on="reference_month")
    .with_columns(
        recession=pl.col("reference_month").map_elements(
            in_recession, return_dtype=pl.Boolean
        ),
        holiday=(pl.col("collection_days") - pl.col("first_closing_days")) == 3,
    )
)
assert rows["budget_dev"].null_count() == 0


def run(group: pl.DataFrame, spec: str):
    fy = group["fiscal_year"].to_numpy()
    month = group["reference_month"].dt.month().to_numpy()
    t = (fy - fy.mean()) / 10.0
    b = group["budget_dev"].to_numpy()
    five = group["five_week"].to_numpy().astype(float)
    rec = group["recession"].to_numpy().astype(float)
    hol = group["holiday"].to_numpy().astype(float)
    y = group["revision_percent"].to_numpy()
    terms = {"const": np.ones(len(y))}
    if spec == "A":
        terms |= {
            "five": five,
            "five_x_trend": five * t,
            "rec": rec,
            "rec_x_five": rec * five,
        }
        fy_fe = True
    elif spec == "B":
        terms |= {
            "trend": t,
            "budget": b,
            "five": five,
            "rec": rec,
            "rec_x_budget": rec * b,
        }
        fy_fe = False
    else:
        terms |= {
            "five": five,
            "five_x_trend": five * t,
            "hol": hol,
            "hol_x_trend": hol * t,
            "hol_x_budget": hol * b,
        }
        fy_fe = True
    cols = list(terms.values())
    if fy_fe:
        cols += [(fy == v).astype(float) for v in np.unique(fy)[1:]]
    cols += [(month == m).astype(float) for m in range(2, 13)]
    beta, se = ols_clustered(y, np.column_stack(cols), fy)
    g = len(np.unique(fy))
    q = stats.t.ppf(0.975, g - 1)
    return {k: (beta[i], se[i]) for i, k in enumerate(terms)}, q, y.mean(), len(y), g


def show(value, se, q, scale=1.0):
    lo, hi = sorted(((value - q * se) * scale, (value + q * se) * scale))
    return f"{value * scale:+.4f} [{lo:+.4f}, {hi:+.4f}]"


print(
    f"recession months in sample: {int(rows.filter(pl.col('seasonal_status') == 'NSA', pl.col('transition') == 'F_S')['recession'].sum())}, "
    f"holiday releases: {int(rows.filter(pl.col('seasonal_status') == 'NSA', pl.col('transition') == 'F_S')['holiday'].sum())}"
)
for (status, transition), group in sorted(
    rows.group_by("seasonal_status", "transition").__iter__(), key=lambda kv: kv[0]
):
    group = group.sort("reference_month")
    a, q, ybar, n, g = run(group, "A")
    bb, qb, *_ = run(group, "B")
    c, qc, *_ = run(group, "C")
    print(f"\n{status} {transition}  n={n} G={g} mean={ybar:.3f}")
    print(
        f"  A recession={show(*a['rec'], q)}  recession x 5wk={show(*a['rec_x_five'], q)}"
    )
    print(
        f"  B recession={show(*bb['rec'], qb)}  recession x (-10% budget)={show(*bb['rec_x_budget'], qb, LESS_10)}"
    )
    print(
        f"  C holiday={show(*c['hol'], qc)}  holiday x (-10% budget)={show(*c['hol_x_budget'], qc, LESS_10)}"
    )
