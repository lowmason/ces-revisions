"""O13: the CES net birth-death forecast against the benchmark revision.

`report` (offline) reads the built data/annual/panel/ (`birth_death.parquet` and
`benchmarks.parquet`), runs the four source checks of `ces_revisions.birth_death_benchmark`,
and stops on any failure before it writes. Otherwise it fits the total-private association and
the supersector proxy with their leave-one-out refits, and rewrites the seven generated blocks
of the O13 findings file. Build the panel first with
`uv run python scripts/annual_sources.py build`.
"""

import argparse
import sys
import time
from datetime import date

import polars as pl
from archive_inventory import replace_generated

from ces_revisions.annual.raw import PANEL_DIR
from ces_revisions.birth_death_benchmark import (
    METHOD_CHANGES,
    PRIVATE_SUPERSECTORS,
    SUPERSECTOR_NAMES,
    SlopeFit,
    anchor_differences,
    fit_proxy,
    fit_total_private,
    fitted,
    forecast_reconciliation,
    forecast_sums,
    forecasts_in_force,
    leave_one_regime_out,
    leave_one_year_out,
    moments,
    proxy_sample,
    run_checks,
    span_year,
    total_private_sample,
    variance_decomposition,
    year_refit_summary,
)
from ces_revisions.vintages.raw import ROOT

FINDINGS = ROOT / "specs" / "findings" / "ces-revision-drivers-stage-5-findings.md"
INPUTS = ("birth_death.parquet", "benchmarks.parquet")
NO_VALUE = "–"
MINUS = "−"
BLOCKS = (
    "o13-total-private-by-year",
    "o13-total-private-fit",
    "o13-total-private-leave-one-out",
    "o13-proxy-by-year",
    "o13-proxy-fits",
    "o13-method-changes",
    "o13-reconciliation",
)
PRIMARY = "Primary (supersector and benchmark-year effects)"
SECONDARY = "Secondary (supersector effects only)"
ERROR_YEAR_LABEL = 2011


def _number(value: float | None, decimals: int) -> str:
    if value is None:
        return NO_VALUE
    text = f"{abs(value):,.{decimals}f}"
    return f"{MINUS}{text}" if round(value, decimals) < 0 else text


def _whole(value: float | None) -> str:
    return _number(value, 0)


def _two(value: float | None) -> str:
    return _number(value, 2)


def _p(value: float | None) -> str:
    return _number(value, 3)


def _interval(low: float | None, high: float | None) -> str:
    if low is None or high is None:
        return NO_VALUE
    return f"{_two(low)} to {_two(high)}"


def _table(header: list[str], rows: list[list[str]], align: str) -> str:
    """A Markdown table whose columns align as `align` says, one `l` or `r` per column."""
    if len(align) != len(header):
        raise ValueError(f"{len(header)} columns but {len(align)} alignments")
    rule = "".join("---|" if side == "l" else "---:|" for side in align)
    lines = [f"| {' | '.join(header)} |", "|" + rule]
    lines.extend(f"| {' | '.join(cells)} |" for cells in rows)
    return "\n".join(lines)


def _marks(row: dict) -> str:
    if row["straddles"]:
        return f"straddles {row['change_marks']}"
    return row["change_marks"] or NO_VALUE


def render_total_private_by_year(sample: pl.DataFrame) -> str:
    """Table 1: total private by benchmark year, with the 2026 mark labeled total nonfarm."""
    header = [
        "Benchmark year",
        "Span",
        "Regime",
        "Change marks",
        "Forecast",
        "Realized",
        "Error",
        "Private revision",
        "Remainder",
        "Total nonfarm anchor",
        "Government",
    ]
    rows = []
    for row in sample.sort("benchmark_year").iter_rows(named=True):
        if row["private_revision"] is None and (
            row["total_nonfarm_preliminary"] is not None
        ):
            revision = (
                f"{_whole(row['total_nonfarm_preliminary'])} "
                "(total nonfarm, preliminary)"
            )
        else:
            revision = _whole(row["private_revision"])
        rows.append(
            [
                str(row["benchmark_year"]),
                f"{row['span_start']:%Y-%m} to {row['span_end']:%Y-%m}",
                row["regime"],
                _marks(row),
                _whole(row["forecast"]),
                _whole(row["realized"]),
                _whole(row["error"]),
                revision,
                _whole(row["remainder"]),
                _whole(row["total_nonfarm_anchor"]),
                _whole(row["government"]),
            ]
        )
    return _table(header, rows, "llll" + "r" * 7)


def _fit_row(label: str, fit: SlopeFit, *, baseline: bool) -> list[str]:
    cells = [
        label,
        str(fit.n),
        _two(fit.slope),
        _two(fit.se),
        _interval(fit.low, fit.high),
        _p(fit.p_zero),
    ]
    cells.append(_p(fit.p_one) if baseline else NO_VALUE)
    cells.append(NO_VALUE if fit.r_squared is None else _two(fit.r_squared))
    return cells


def render_total_private_fit(sample: pl.DataFrame) -> str:
    """Table 2: the fit with both tests and R², then the variance decomposition."""
    fit = fit_total_private(sample)
    fit_table = _table(
        ["Fit", "n", "Slope", "SE", "95% CI", "p (slope = 0)", "p (slope = 1)", "R²"],
        [_fit_row("Revision on error", fit, baseline=True)],
        "l" + "r" * 7,
    )
    decomposition = variance_decomposition(sample)
    shares = {row["term"]: row for row in decomposition.iter_rows(named=True)}
    spread = {row["series"]: row for row in moments(sample).iter_rows(named=True)}
    series = {"Var(R)": "revision", "Var(e)": "error", "Var(u)": "remainder"}
    rows = []
    for term, row in shares.items():
        stats = spread.get(series.get(term, ""))
        rows.append(
            [
                term,
                _whole(stats["mean"]) if stats else NO_VALUE,
                _whole(stats["sd"]) if stats else NO_VALUE,
                _whole(row["value"]),
                _two(row["share"]),
            ]
        )
    decomposition_table = _table(
        ["Term", "Mean", "SD", "Variance", "Share of Var(R)"], rows, "l" + "r" * 4
    )
    return f"{fit_table}\n\n{decomposition_table}"


def _year_rows(
    refits: pl.DataFrame, full: SlopeFit, *, prefix: str, with_g: bool
) -> list[list[str]]:
    """Smallest slope, largest slope and the year that moves the slope most."""
    summary = year_refit_summary(refits, full)
    count = f"({summary['refits']} refits)"
    by_slope = {row["slope"]: row for row in refits.iter_rows(named=True)}
    picks = [
        ("smallest", by_slope[summary["min_slope"]]),
        ("largest", by_slope[summary["max_slope"]]),
        ("moves most", by_slope[summary["influential_slope"]]),
    ]
    rows = []
    for kind, row in picks:
        label = f"{prefix}Without each year {count}: {kind}, without {row['benchmark_year']}"
        if with_g:
            rows.append(
                [label, str(row["n"]), str(row["clusters"]), NO_VALUE]
                + [_two(row["slope"]), _interval(row["low"], row["high"])]
            )
        else:
            rows.append(
                [
                    label,
                    str(row["n"]),
                    _two(row["slope"]),
                    _interval(row["low"], row["high"]),
                ]
            )
    return rows


def render_total_private_leave_one_out(sample: pl.DataFrame) -> str:
    """Table 3: the four regime refits, the year summary, then the refit without 2011."""
    full = fit_total_private(sample)
    rows = [
        [
            f"Without {row['regime']}",
            str(row["n"]),
            _two(row["slope"]),
            _interval(row["low"], row["high"]),
        ]
        for row in leave_one_regime_out(fitted(sample), fit_total_private).iter_rows(
            named=True
        )
    ]
    year_refits = leave_one_year_out(fitted(sample), fit_total_private)
    rows += _year_rows(year_refits, full, prefix="", with_g=False)
    row = year_refits.filter(pl.col("benchmark_year") == ERROR_YEAR_LABEL).row(
        0, named=True
    )
    rows.append(
        [
            f"Without {ERROR_YEAR_LABEL}",
            str(row["n"]),
            _two(row["slope"]),
            _interval(row["low"], row["high"]),
        ]
    )
    return _table(["Refit", "n", "Slope", "95% CI"], rows, "lrrr")


def render_proxy_by_year(sample: pl.DataFrame) -> str:
    """Table 4: the forecast sum and the revision of each supersector, by benchmark year."""
    header = [
        "Benchmark year",
        "Regime",
        "Change marks",
        *(
            f"{SUPERSECTOR_NAMES[code]} (forecast sum / revision)"
            for code in PRIVATE_SUPERSECTORS
        ),
    ]
    rows = []
    for year, group in sample.sort("benchmark_year", "supersector").group_by(
        "benchmark_year", maintain_order=True
    ):
        cells = {row["supersector"]: row for row in group.iter_rows(named=True)}
        first = group.row(0, named=True)
        rows.append(
            [
                str(year[0]),
                first["regime"],
                _marks(first),
                *(
                    f"{_whole(cells[code]['forecast_sum'])} / "
                    f"{_whole(cells[code]['revision'])}"
                    for code in PRIVATE_SUPERSECTORS
                ),
            ]
        )
    return _table(header, rows, "lll" + "r" * len(PRIVATE_SUPERSECTORS))


def _proxy_rows(
    label: str, sample: pl.DataFrame, *, year_effects: bool
) -> list[list[str]]:
    def fit(frame: pl.DataFrame) -> SlopeFit:
        return fit_proxy(frame, year_effects=year_effects)

    full = fit(sample)
    rows = [
        [
            label,
            "Full fit",
            str(full.n),
            str(full.clusters),
            _two(full.se),
            _two(full.slope),
            _interval(full.low, full.high),
        ]
    ]
    for row in leave_one_regime_out(sample, fit).iter_rows(named=True):
        rows.append(
            [
                label,
                f"Without {row['regime']}",
                str(row["n"]),
                str(row["clusters"]),
                NO_VALUE,
                _two(row["slope"]),
                _interval(row["low"], row["high"]),
            ]
        )
    year_refits = leave_one_year_out(sample, fit)
    for cells in _year_rows(year_refits, full, prefix="", with_g=True):
        # _year_rows puts the label first, then n, G, a blank SE, the slope and the interval.
        rows.append([label, *cells])
    return rows


def render_proxy_fits(sample: pl.DataFrame) -> str:
    """Table 5: the primary and the secondary proxy fit, each with its leave-one-out refits."""
    header = ["Fit", "Refit", "n", "G", "SE", "Slope per 100 thousand", "95% CI"]
    rows = _proxy_rows(PRIMARY, sample, year_effects=True)
    rows += _proxy_rows(SECONDARY, sample, year_effects=False)
    return _table(header, rows, "ll" + "r" * 5)


def render_method_changes() -> str:
    """Table 6: each date, what changed, the span it falls in and the regime rule."""
    header = ["Date", "What changed", "Applies to", "Span it falls in", "Regime rule"]
    rows = []
    for change in sorted(METHOD_CHANGES, key=lambda c: c.effective):
        year = int(pl.select(span_year(pl.lit(change.effective, dtype=pl.Date))).item())
        rows.append(
            [
                f"{change.effective:%Y-%m}",
                change.description,
                ", ".join(f"`{name}`" for name in sorted(change.schedules)),
                f"{year} ({date(year - 1, 4, 1):%Y-%m} to {date(year, 3, 1):%Y-%m})",
                (
                    f"Regime `{change.regime}` from this month, for those forecasts. "
                    "A span takes the regime of its first month."
                ),
            ]
        )
    return _table(header, rows, "lllll")


def render_reconciliation(reconciliation: pl.DataFrame, anchors: pl.DataFrame) -> str:
    """Table 7: the forecast used against the article's, then the article against Table 5."""
    used = _table(
        ["Benchmark year", "Forecast used", "Article forecast", "Difference"],
        [
            [
                str(row["benchmark_year"]),
                _whole(row["used_forecast"]),
                _whole(row["article_forecast"]),
                _whole(row["difference"]),
            ]
            for row in reconciliation.sort("benchmark_year").iter_rows(named=True)
        ],
        "lrrr",
    )
    table_5 = _table(
        ["Benchmark year", "Article total", "Table 5 total", "Difference", "Status"],
        [
            [
                str(row["benchmark_year"]),
                _whole(row["article_total"]),
                _whole(row["table_5_total"]),
                _whole(row["difference"]),
                row["discrepancy_status"] or NO_VALUE,
            ]
            for row in anchors.sort("benchmark_year").iter_rows(named=True)
        ],
        "lrrrl",
    )
    return f"{used}\n\n{table_5}"


def report() -> int:
    started = time.perf_counter()
    missing = [name for name in INPUTS if not (PANEL_DIR / name).exists()]
    if missing:
        print(
            f"missing {', '.join(missing)} in {PANEL_DIR}: run "
            "`uv run python scripts/annual_sources.py build` first",
            file=sys.stderr,
        )
        return 1
    birth_death = pl.read_parquet(PANEL_DIR / "birth_death.parquet")
    benchmarks = pl.read_parquet(PANEL_DIR / "benchmarks.parquet")
    failures = run_checks(birth_death, benchmarks)
    if failures:
        print("O13 source checks failed, nothing written:", file=sys.stderr)
        for failure in failures:
            print(f"  {failure}", file=sys.stderr)
        return 1
    in_force = forecasts_in_force(birth_death)
    total = total_private_sample(birth_death, benchmarks, in_force)
    proxy = proxy_sample(in_force, benchmarks)
    blocks = {
        "o13-total-private-by-year": render_total_private_by_year(total),
        "o13-total-private-fit": render_total_private_fit(total),
        "o13-total-private-leave-one-out": render_total_private_leave_one_out(total),
        "o13-proxy-by-year": render_proxy_by_year(proxy),
        "o13-proxy-fits": render_proxy_fits(proxy),
        "o13-method-changes": render_method_changes(),
        "o13-reconciliation": render_reconciliation(
            forecast_reconciliation(forecast_sums(in_force), birth_death),
            anchor_differences(benchmarks),
        ),
    }
    document = FINDINGS.read_text(encoding="utf-8")
    for name in BLOCKS:
        # Blank lines keep each table a block of its own beside the HTML-comment markers.
        document = replace_generated(document, name, f"\n{blocks[name]}\n\n")
    FINDINGS.write_text(document, encoding="utf-8")
    elapsed = time.perf_counter() - started
    print(
        f"report: total private n {fitted(total).height}, proxy n {proxy.height}, "
        f"{elapsed:.1f} s"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["report"])
    parser.parse_args(argv)
    return report()


if __name__ == "__main__":
    raise SystemExit(main())
