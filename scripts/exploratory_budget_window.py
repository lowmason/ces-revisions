"""Exploratory: real budget authority x calendar collection window, total nonfarm.

Outcome: absolute revision in percent of the month's level (O12's sample, main months only).
Fixed effects: fiscal year (absorbs the budget main effect) and calendar month.
Window terms: 5-week indicator (pure calendar) and D_t (business days, mostly calendar).
Controls: window x centered fiscal-year trend. Lapse-delayed months are not main months.
See specs/findings/exploratory-interactions.md. Not pre-registered and not tested.
Interaction: window x centered log real budget. Errors clustered by fiscal year (CR1, t on G-1).
"""

import math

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

LOG10 = math.log(0.9)  # 10% less real budget

days = pl.read_parquet(PANEL_DIR / "collection_days.parquet")
panel = pl.read_parquet(PANEL_DIR / "panel.parquet")
sample = revision_sample(absolute_revisions(panel, days), days, latest_levels(panel))
d = annual_raw.RAW_DIR
covs = covariates(
    read_long_table(d), read_funding_table(d), read_gdpdef(d)[1], read_ophnfb(d)[1]
)
rows = sample.filter(pl.col("sample") == "main").join(
    covs.select("fiscal_year", "log_budget"), on="fiscal_year", how="left"
)
assert rows["log_budget"].null_count() == 0


def fit(group: pl.DataFrame, spec: str):
    fy = group["fiscal_year"].to_numpy()
    month = group["reference_month"].dt.month().to_numpy()
    lb = group["log_budget"].to_numpy()
    lb = lb - lb.mean()
    t = (fy - fy.mean()) / 10.0  # decades
    five = group["five_week"].to_numpy().astype(float)
    dt = group["collection_days"].to_numpy().astype(float)
    dt = dt - dt.mean()
    y = group["revision_percent"].to_numpy()
    names, cols = ["const"], [np.ones(len(y))]
    for name, col in [
        ("five", five),
        ("five_x_budget", five * lb),
        ("five_x_trend", five * t),
    ]:
        names.append(name)
        cols.append(col)
    if spec == "days":
        for name, col in [
            ("days", dt),
            ("days_x_budget", dt * lb),
            ("days_x_trend", dt * t),
        ]:
            names.append(name)
            cols.append(col)
    cols += [(fy == y_).astype(float) for y_ in np.unique(fy)[1:]]
    cols += [(month == m).astype(float) for m in range(2, 13)]
    x = np.column_stack(cols)
    beta, se = ols_clustered(y, x, fy)
    g = len(np.unique(fy))
    q = stats.t.ppf(0.975, g - 1)
    out = {}
    for i, name in enumerate(names):
        out[name] = (beta[i], se[i])
    return out, g, len(y), q, y.mean()


for first in (1979, 2009):
    print(f"\n=== FY{first}-FY2025, main months ===")
    for spec in ("five", "days"):
        for (status, transition), group in sorted(
            rows.filter(pl.col("fiscal_year") >= first)
            .group_by("seasonal_status", "transition")
            .__iter__(),
            key=lambda kv: kv[0],
        ):
            group = group.sort("reference_month")
            res, g, n, q, ybar = fit(group, spec)
            b, s = res["five_x_budget"]
            lo5, hi5 = sorted(((b - q * s) * LOG10, (b + q * s) * LOG10))
            line = (
                f"{spec:4s} {status:3s} {transition}  n={n} G={g} mean={ybar:.3f} | "
                f"5wk={res['five'][0]:+.4f}({res['five'][1]:.4f}) "
                f"5wk x -10%budget={b * LOG10:+.4f} [{lo5:+.4f},{hi5:+.4f}]"
            )
            if spec == "days":
                b2, s2 = res["days_x_budget"]
                lo, hi = sorted(((b2 - q * s2) * LOG10 * 7, (b2 + q * s2) * LOG10 * 7))
                line += (
                    f" | 7days={res['days'][0] * 7:+.4f}"
                    f" 7days x -10%budget={b2 * LOG10 * 7:+.4f} [{lo:+.4f},{hi:+.4f}]"
                )
            print(line)

# budget variation check: sd of centered log budget by span
for first in (1979, 2009):
    v = covs.filter(pl.col("fiscal_year").is_between(first, 2025))["log_budget"]
    print(
        f"FY{first}-2025 log real budget: sd={v.std():.3f} range={v.min():.3f}..{v.max():.3f}"
    )

# identifying variation: log budget's deviation from a linear fiscal-year trend
for first in (1979, 2009):
    sub = covs.filter(pl.col("fiscal_year").is_between(first, 2025))
    fy_ = sub["fiscal_year"].to_numpy().astype(float)
    lb_ = sub["log_budget"].to_numpy()
    coef = np.polyfit(fy_, lb_, 1)
    resid = lb_ - np.polyval(coef, fy_)
    print(
        f"FY{first}-2025 detrended log real budget: residual sd={resid.std(ddof=2):.3f}, max |dev|={np.abs(resid).max():.3f}"
    )
