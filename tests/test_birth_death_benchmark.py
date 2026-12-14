"""Tests for the O13 forecast in force, spans, regimes and source checks."""

from datetime import date
from functools import partial

import numpy as np
import polars as pl
import pytest
from scipy import stats

from ces_revisions.birth_death_benchmark import (
    PRIVATE_SUPERSECTORS,
    REGIMES,
    TOTAL_NONFARM,
    TOTAL_PRIVATE,
    SlopeFit,
    anchor_differences,
    article_forecast_failures,
    contribution_failures,
    fit_proxy,
    fit_total_private,
    fitted,
    forecast_reconciliation,
    forecast_sums,
    forecasts_in_force,
    leave_one_regime_out,
    leave_one_year_out,
    moments,
    month_count_failures,
    ols_hc3,
    proxy_sample,
    run_checks,
    span_year,
    spans,
    supersector_sum_failures,
    total_private_sample,
    variance_decomposition,
    year_refit_summary,
)

THROUGH = date(2026, 8, 1)


def _schedule_value(kind: str, month: date, index: int) -> float:
    base = 10.0 * (index + 1) + month.month + (month.year - 2000)
    return base + (100.0 if kind == "post_benchmark" else 0.0)


def schedule_frame(through: date = THROUGH) -> pl.DataFrame:
    """Post-benchmark April-December and preliminary January-December tables per year."""
    rows = []
    for benchmark_year in range(2003, 2026):
        tables = (
            ("post_benchmark", [date(benchmark_year, m, 1) for m in range(4, 13)]),
            ("preliminary", [date(benchmark_year + 1, m, 1) for m in range(1, 13)]),
        )
        for kind, months in tables:
            for month in months:
                if month > through:
                    continue
                parts = {
                    sector: _schedule_value(kind, month, i)
                    for i, sector in enumerate(PRIVATE_SUPERSECTORS)
                }
                parts[TOTAL_PRIVATE] = sum(parts.values())
                for sector, value in parts.items():
                    rows.append(
                        {
                            "series_kind": "published_schedule",
                            "benchmark_year": benchmark_year,
                            "reference_month": month,
                            "schedule_kind": kind,
                            "sector": sector,
                            "value_thousands": value,
                        }
                    )
    return pl.DataFrame(rows).with_columns(pl.col("benchmark_year").cast(pl.Int32))


def article_rows(
    sums: pl.DataFrame, overrides: dict[int, float] | None = None
) -> pl.DataFrame:
    """Annual article forecasts for 2009-2025 equal to the total private sums."""
    overrides = overrides or {}
    totals = {
        row["benchmark_year"]: row["forecast_sum"]
        for row in sums.filter(pl.col("sector") == TOTAL_PRIVATE).iter_rows(named=True)
    }
    rows = [
        {
            "series_kind": "forecast_vs_realized",
            "benchmark_year": year,
            "frequency": "annual",
            "value_kind": "forecast",
            "sector": TOTAL_PRIVATE,
            "value_thousands": totals[year] + overrides.get(year, 0.0),
        }
        for year in range(2009, 2026)
    ]
    return pl.DataFrame(rows).with_columns(pl.col("benchmark_year").cast(pl.Int32))


def birth_death_frame(schedule: pl.DataFrame, articles: pl.DataFrame) -> pl.DataFrame:
    return pl.concat([schedule, articles], how="diagonal")


def benchmarks_frame(
    article_totals: dict[int, float] | None = None,
    table_5_totals: dict[int, float] | None = None,
    contribution_totals: dict[int, float] | None = None,
) -> pl.DataFrame:
    """Final anchors and 11 contributions for 2003-2025, plus a preliminary anchor."""
    article_totals = article_totals or {}
    table_5_totals = table_5_totals or {}
    contribution_totals = contribution_totals or {}
    sectors = (*PRIVATE_SUPERSECTORS, "90")
    rows = []
    for year in range(2003, 2026):
        article = article_totals.get(year, float(-year))
        contributions = contribution_totals.get(year, article)
        rows.append(
            {
                "benchmark_year": year,
                "benchmark_status": "final",
                "row_kind": "anchor",
                "sector": TOTAL_NONFARM,
                "revision_thousands": table_5_totals.get(year, article),
                "article_revision_thousands": article,
                "discrepancy_status": None,
                "source_locator": None,
            }
        )
        rows.append(
            {
                "benchmark_year": year,
                "benchmark_status": "preliminary",
                "row_kind": "anchor",
                "sector": TOTAL_NONFARM,
                "revision_thousands": 12345.0,
                "article_revision_thousands": None,
                "discrepancy_status": None,
                "source_locator": None,
            }
        )
        for i, sector in enumerate(sectors):
            share = contributions - (len(sectors) - 1) if i == 0 else 1.0
            rows.append(
                {
                    "benchmark_year": year,
                    "benchmark_status": "final",
                    "row_kind": "sector_contribution",
                    "sector": sector,
                    "revision_thousands": share,
                    "article_revision_thousands": None,
                    "discrepancy_status": None,
                    "source_locator": f"table-2-{year}-{sector}",
                }
            )
    return pl.DataFrame(
        rows,
        schema_overrides={
            "benchmark_year": pl.Int32,
            "article_revision_thousands": pl.Float64,
            "discrepancy_status": pl.String,
            "source_locator": pl.String,
        },
    )


@pytest.fixture(scope="module")
def schedule() -> pl.DataFrame:
    return schedule_frame()


@pytest.fixture(scope="module")
def in_force(schedule: pl.DataFrame) -> pl.DataFrame:
    return forecasts_in_force(schedule)


@pytest.fixture(scope="module")
def sums(in_force: pl.DataFrame) -> pl.DataFrame:
    return forecast_sums(in_force)


def test_span_year_starts_in_april():
    frame = pl.DataFrame(
        {"month": [date(2010, 3, 1), date(2010, 4, 1), date(2010, 12, 1)]}
    )
    assert frame.select(span_year("month")).to_series().to_list() == [2010, 2011, 2011]
    assert frame.select(span_year(pl.col("month"))).to_series().to_list() == [
        2010,
        2011,
        2011,
    ]


def test_post_benchmark_wins_where_it_exists(schedule: pl.DataFrame):
    result = forecasts_in_force(schedule)
    reversed_result = forecasts_in_force(schedule.reverse())
    assert result.equals(reversed_result)

    def pick(frame: pl.DataFrame, month: date, kind: str) -> float:
        return frame.filter(
            (pl.col("reference_month") == month)
            & (pl.col("sector") == "20")
            & (pl.col("schedule_kind") == kind)
        )["value_thousands"].item()

    may = result.filter(
        (pl.col("reference_month") == date(2012, 5, 1)) & (pl.col("sector") == "20")
    )
    assert may.height == 1
    assert may["schedule_kind"].item() == "post_benchmark"
    assert may["forecast"].item() == pick(schedule, date(2012, 5, 1), "post_benchmark")
    assert may["forecast"].item() != pick(schedule, date(2012, 5, 1), "preliminary")
    jan = result.filter(
        (pl.col("reference_month") == date(2012, 1, 1)) & (pl.col("sector") == "20")
    )
    assert jan["schedule_kind"].item() == "preliminary"
    assert jan["forecast"].item() == pick(schedule, date(2012, 1, 1), "preliminary")
    assert not result.select(["reference_month", "sector"]).is_duplicated().any()
    assert result.schema["benchmark_year"] == pl.Int32
    assert result.schema["forecast"] == pl.Float64


def test_a_duplicated_schedule_row_is_refused(schedule: pl.DataFrame):
    duplicate = schedule.filter(
        (pl.col("reference_month") == date(2012, 5, 1))
        & (pl.col("sector") == "20")
        & (pl.col("schedule_kind") == "post_benchmark")
    )
    with pytest.raises(ValueError, match=r"2012-05.*20|20.*2012-05"):
        forecasts_in_force(pl.concat([schedule, duplicate]))


def test_regimes_and_straddles_match_the_spec(in_force: pl.DataFrame):
    result = spans(in_force).filter(pl.col("benchmark_year").is_between(2004, 2026))
    assert result["benchmark_year"].to_list() == list(range(2004, 2027))
    by_year = {row["benchmark_year"]: row for row in result.iter_rows(named=True)}
    expected = {
        **{year: "annual" for year in range(2004, 2012)},
        **{year: "quarterly" for year in range(2012, 2021)},
        **{year: "pandemic" for year in range(2021, 2025)},
        2025: "post_benchmark_sample",
        2026: "post_benchmark_sample",
    }
    assert {year: row["regime"] for year, row in by_year.items()} == expected
    assert {year for year, row in by_year.items() if row["straddles"]} == {
        2011,
        2020,
        2025,
        2026,
    }
    marks = {
        2011: "2011-01",
        2020: "2020-03",
        2025: "2024-04",
        2026: "2026-01",
    }
    assert {year: row["change_marks"] for year, row in by_year.items()} == {
        year: marks.get(year, "") for year in range(2004, 2027)
    }
    assert by_year[2011]["span_start"] == date(2010, 4, 1)
    assert by_year[2011]["span_end"] == date(2011, 3, 1)


def test_a_partial_span_without_a_change_has_no_marks(in_force: pl.DataFrame):
    result = spans(in_force).filter(pl.col("benchmark_year") == 2027)
    assert result["straddles"].item() is False
    assert result["change_marks"].item() == ""


def test_the_preliminary_months_of_span_2025_keep_the_pandemic_regime(
    in_force: pl.DataFrame,
):
    def regimes(month: date) -> list[str]:
        return (
            in_force.filter(
                (pl.col("reference_month") == month)
                & (pl.col("sector") == TOTAL_PRIVATE)
            )["regime"]
            .unique()
            .to_list()
        )

    for month in (date(2025, 1, 1), date(2025, 2, 1), date(2025, 3, 1)):
        assert regimes(month) == ["pandemic"]
    assert regimes(date(2024, 4, 1)) == ["post_benchmark_sample"]
    assert regimes(date(2026, 1, 1)) == ["preliminary_sample"]
    assert regimes(date(2011, 1, 1)) == ["quarterly"]
    assert regimes(date(2010, 12, 1)) == ["annual"]
    assert regimes(date(2020, 2, 1)) == ["quarterly"]
    assert regimes(date(2020, 3, 1)) == ["pandemic"]


def test_forecast_sums_count_months(sums: pl.DataFrame):
    row = sums.filter(
        (pl.col("benchmark_year") == 2012) & (pl.col("sector") == "20")
    ).row(0, named=True)
    assert row["months"] == 12
    partial = sums.filter(
        (pl.col("benchmark_year") == 2027) & (pl.col("sector") == "20")
    ).row(0, named=True)
    assert partial["months"] == 5
    assert set(sums.columns) == {"benchmark_year", "sector", "forecast_sum", "months"}


def test_supersector_sums_must_match_total_private(in_force: pl.DataFrame):
    assert supersector_sum_failures(in_force) == []
    broken = in_force.with_columns(
        pl.when(
            (pl.col("reference_month") == date(2015, 6, 1)) & (pl.col("sector") == "30")
        )
        .then(pl.col("forecast") + 1)
        .otherwise(pl.col("forecast"))
        .alias("forecast")
    )
    failures = supersector_sum_failures(broken)
    assert len(failures) == 1
    assert "2015-06" in failures[0]


def test_a_span_short_of_twelve_months_fails(in_force: pl.DataFrame):
    assert month_count_failures(in_force) == []
    broken = in_force.filter(
        ~((pl.col("reference_month") == date(2016, 2, 1)) & (pl.col("sector") == "40"))
    )
    failures = month_count_failures(broken)
    assert len(failures) == 1
    assert "2016" in failures[0]
    assert "40" in failures[0]


def test_article_forecast_must_match_from_2011(
    in_force: pl.DataFrame, sums: pl.DataFrame
):
    assert article_forecast_failures(sums, article_rows(sums)) == []
    off_2012 = article_forecast_failures(sums, article_rows(sums, {2012: 1.0}))
    assert len(off_2012) == 1
    assert "2012" in off_2012[0]
    early = article_forecast_failures(
        sums, article_rows(sums, {2009: -6.0, 2010: -5.0})
    )
    assert early == []
    last = article_forecast_failures(sums, article_rows(sums, {2025: 1.0}))
    assert len(last) == 1
    assert "2025" in last[0]
    first = article_forecast_failures(sums, article_rows(sums, {2011: 1.0}))
    assert len(first) == 1
    assert "2011" in first[0]


def test_contributions_check_the_article_total_not_table_5():
    passing = benchmarks_frame(
        article_totals={2019: -505.0},
        table_5_totals={2019: -489.0},
        contribution_totals={2019: -505.0},
    )
    assert contribution_failures(passing) == []
    broken = benchmarks_frame(
        article_totals={2019: -505.0},
        table_5_totals={2019: -489.0},
        contribution_totals={2019: -504.0},
    )
    failures = contribution_failures(broken)
    assert len(failures) == 1
    assert "2019" in failures[0]
    matches_table_5_only = benchmarks_frame(
        article_totals={2019: -505.0},
        table_5_totals={2019: -489.0},
        contribution_totals={2019: -489.0},
    )
    assert len(contribution_failures(matches_table_5_only)) == 1


def test_run_checks_names_each_check(schedule: pl.DataFrame):
    broken_schedule = schedule.with_columns(
        pl.when(
            (pl.col("reference_month") == date(2015, 6, 1))
            & (pl.col("sector") == "30")
            & (pl.col("schedule_kind") == "post_benchmark")
        )
        .then(pl.col("value_thousands") + 1)
        .otherwise(pl.col("value_thousands"))
        .alias("value_thousands")
    ).filter(
        ~(
            (pl.col("reference_month") == date(2016, 2, 1))
            & (pl.col("sector") == "40")
            & (pl.col("schedule_kind") == "preliminary")
        )
    )
    clean_sums = forecast_sums(forecasts_in_force(schedule))
    articles = article_rows(clean_sums, {2012: 1.0})
    birth_death = birth_death_frame(broken_schedule, articles)
    benchmarks = benchmarks_frame(contribution_totals={2010: 1.0})
    assert (
        run_checks(
            birth_death_frame(schedule, article_rows(clean_sums)), benchmarks_frame()
        )
        == []
    )
    failures = run_checks(birth_death, benchmarks)
    prefixes = {message.split(":", 1)[0] for message in failures}
    assert prefixes == {
        "supersector_sum",
        "month_count",
        "article_forecast",
        "contribution",
    }
    assert any("2015-06" in m for m in failures if m.startswith("supersector_sum:"))
    assert any("2016" in m for m in failures if m.startswith("month_count:"))
    assert any("2012" in m for m in failures if m.startswith("article_forecast:"))
    assert any("2010" in m for m in failures if m.startswith("contribution:"))


def test_reconciliation_shows_the_2009_and_2010_gaps(sums: pl.DataFrame):
    used_2009 = sums.filter(
        (pl.col("benchmark_year") == 2009) & (pl.col("sector") == TOTAL_PRIVATE)
    )["forecast_sum"].item()
    articles = article_rows(sums, {2009: 711.0 - used_2009})
    result = forecast_reconciliation(sums, articles)
    assert result["benchmark_year"].to_list() == list(range(2009, 2026))
    assert set(result.columns) == {
        "benchmark_year",
        "used_forecast",
        "article_forecast",
        "difference",
    }
    row_2009 = result.filter(pl.col("benchmark_year") == 2009).row(0, named=True)
    assert row_2009["article_forecast"] == 711.0
    assert row_2009["difference"] == used_2009 - 711.0
    others = result.filter(pl.col("benchmark_year") != 2009)
    assert others["difference"].to_list() == [0.0] * 16


def test_reconciliation_difference_is_used_less_article(sums: pl.DataFrame):
    used_2009 = sums.filter(
        (pl.col("benchmark_year") == 2009) & (pl.col("sector") == TOTAL_PRIVATE)
    )["forecast_sum"].item()
    result = forecast_reconciliation(sums, article_rows(sums, {2009: -6.0}))
    row = result.filter(pl.col("benchmark_year") == 2009).row(0, named=True)
    assert row["used_forecast"] == used_2009
    assert row["article_forecast"] == used_2009 - 6.0
    assert row["difference"] == 6.0


def test_anchor_differences_list_only_differing_years():
    frame = benchmarks_frame(
        article_totals={2019: -505.0, 2025: -862.0},
        table_5_totals={2019: -489.0, 2025: -861.0},
    ).with_columns(
        pl.when((pl.col("benchmark_year") == 2025) & (pl.col("row_kind") == "anchor"))
        .then(pl.lit("unexplained"))
        .otherwise(pl.col("discrepancy_status"))
        .alias("discrepancy_status")
    )
    result = anchor_differences(frame)
    assert result.columns == [
        "benchmark_year",
        "article_total",
        "table_5_total",
        "difference",
        "discrepancy_status",
    ]
    assert result.rows() == [
        (2019, -505.0, -489.0, -16.0, None),
        (2025, -862.0, -861.0, -1.0, "unexplained"),
    ]


def _bump(frame: pl.DataFrame, month: date, sector: str, column: str) -> pl.DataFrame:
    return frame.with_columns(
        pl.when((pl.col("reference_month") == month) & (pl.col("sector") == sector))
        .then(pl.col(column) + 1)
        .otherwise(pl.col(column))
        .alias(column)
    )


def test_the_supersector_check_covers_spans_2004_to_2026_only(in_force: pl.DataFrame):
    first = supersector_sum_failures(
        _bump(in_force, date(2003, 6, 1), "30", "forecast")
    )
    last = supersector_sum_failures(_bump(in_force, date(2025, 6, 1), "30", "forecast"))
    assert len(first) == 1
    assert "2003-06" in first[0]
    assert len(last) == 1
    assert "2025-06" in last[0]
    after = supersector_sum_failures(
        _bump(in_force, date(2026, 6, 1), "30", "forecast")
    )
    assert after == []


def test_a_month_of_total_private_off_by_one_fails(in_force: pl.DataFrame):
    failures = supersector_sum_failures(
        _bump(in_force, date(2015, 6, 1), TOTAL_PRIVATE, "forecast")
    )
    assert len(failures) == 1
    assert "2015-06" in failures[0]


def test_the_month_count_check_covers_spans_2004_to_2026(in_force: pl.DataFrame):
    def drop(month: date, sector: str) -> pl.DataFrame:
        return in_force.filter(
            ~((pl.col("reference_month") == month) & (pl.col("sector") == sector))
        )

    first = month_count_failures(drop(date(2003, 6, 1), "10"))
    last = month_count_failures(drop(date(2025, 6, 1), TOTAL_PRIVATE))
    assert len(first) == 1
    assert "2004" in first[0]
    assert len(last) == 1
    assert "2026" in last[0]
    assert TOTAL_PRIVATE in last[0]
    outside = month_count_failures(drop(date(2026, 6, 1), "10"))
    assert outside == []


def test_a_missing_sector_fails_the_month_count_check(in_force: pl.DataFrame):
    failures = month_count_failures(in_force.filter(pl.col("sector") != "55"))
    assert len(failures) == 2026 - 2004 + 1
    assert all("55" in message for message in failures)


def test_forecast_sums_add_the_forecasts_in_force(
    in_force: pl.DataFrame, sums: pl.DataFrame
):
    expected = (
        in_force.filter(
            pl.col("reference_month").is_between(date(2011, 4, 1), date(2012, 3, 1))
        )
        .filter(pl.col("sector") == "20")["forecast"]
        .to_list()
    )
    row = sums.filter(
        (pl.col("benchmark_year") == 2012) & (pl.col("sector") == "20")
    ).row(0, named=True)
    assert len(expected) == 12
    assert row["forecast_sum"] == sum(expected)
    assert row["forecast_sum"] != max(expected)


def test_an_unknown_schedule_kind_is_refused(schedule: pl.DataFrame):
    odd = schedule.head(1).with_columns(pl.lit("revised").alias("schedule_kind"))
    with pytest.raises(ValueError, match="revised"):
        forecasts_in_force(pl.concat([schedule, odd]))


def test_a_duplicated_preliminary_row_is_refused(schedule: pl.DataFrame):
    duplicate = schedule.filter(
        (pl.col("reference_month") == date(2013, 2, 1))
        & (pl.col("sector") == "30")
        & (pl.col("schedule_kind") == "preliminary")
    )
    with pytest.raises(ValueError, match=r"2013-02.*30"):
        forecasts_in_force(pl.concat([schedule, duplicate]))


def test_the_contribution_check_covers_2003_to_2025():
    for year in (2003, 2025):
        failures = contribution_failures(
            benchmarks_frame(contribution_totals={year: 1.0})
        )
        assert len(failures) == 1
        assert str(year) in failures[0]


def test_ten_contributions_fail_even_when_they_sum_to_the_total():
    frame = benchmarks_frame()
    rebalanced = frame.with_columns(
        pl.when(
            (pl.col("benchmark_year") == 2010)
            & (pl.col("row_kind") == "sector_contribution")
            & (pl.col("sector") == "10")
        )
        .then(pl.col("revision_thousands") + 1.0)
        .otherwise(pl.col("revision_thousands"))
        .alias("revision_thousands")
    ).filter(
        ~(
            (pl.col("benchmark_year") == 2010)
            & (pl.col("row_kind") == "sector_contribution")
            & (pl.col("sector") == "90")
        )
    )
    failures = contribution_failures(rebalanced)
    assert len(failures) == 1
    assert "2010" in failures[0]


def test_a_year_with_no_article_total_fails_the_contribution_check():
    frame = benchmarks_frame().with_columns(
        pl.when((pl.col("benchmark_year") == 2012) & (pl.col("row_kind") == "anchor"))
        .then(None)
        .otherwise(pl.col("article_revision_thousands"))
        .cast(pl.Float64)
        .alias("article_revision_thousands")
    )
    failures = contribution_failures(frame)
    assert len(failures) == 1
    assert "2012" in failures[0]


def test_anchor_differences_ignore_preliminary_anchors():
    frame = benchmarks_frame(
        article_totals={2019: -505.0}, table_5_totals={2019: -489.0}
    )
    frame = frame.with_columns(
        pl.when(
            (pl.col("benchmark_status") == "preliminary")
            & (pl.col("benchmark_year") == 2015)
        )
        .then(1.0)
        .otherwise(pl.col("article_revision_thousands"))
        .alias("article_revision_thousands")
    )
    assert anchor_differences(frame)["benchmark_year"].to_list() == [2019]


# --- the total-private sample and fit ---

E6 = [-3.0, -1.0, 0.0, 2.0, 5.0, 1.0]
R6 = [-2.0, 0.5, 1.0, 2.5, 6.0, 0.0]


def six_year_sample(errors=E6, revisions=R6) -> pl.DataFrame:
    return pl.DataFrame(
        {
            "benchmark_year": list(range(2009, 2009 + len(errors))),
            "error": errors,
            "private_revision": revisions,
            "remainder": [r - e for r, e in zip(revisions, errors, strict=True)],
        }
    )


def test_hc3_matches_an_independent_fit():
    fit = fit_total_private(six_year_sample())
    assert fit.n == 6
    assert fit.clusters is None
    assert fit.slope == pytest.approx(0.941964, abs=1e-6)
    assert fit.se == pytest.approx(0.212357, abs=1e-6)
    assert fit.low == pytest.approx(0.352365, abs=1e-6)
    assert fit.high == pytest.approx(1.531563, abs=1e-6)
    assert fit.p_zero == pytest.approx(0.011371, abs=1e-6)
    assert fit.p_one == pytest.approx(0.798159, abs=1e-6)
    assert fit.r_squared == pytest.approx(0.899341, abs=1e-6)


def test_variance_decomposition_adds_up():
    table = variance_decomposition(six_year_sample())
    value = dict(zip(table["term"], table["value"], strict=True))
    share = dict(zip(table["term"], table["share"], strict=True))
    assert table["term"].to_list() == ["Var(R)", "Var(e)", "Var(u)", "2 Cov(e, u)"]
    assert value["Var(R)"] == pytest.approx(7.366667, abs=1e-6)
    assert value["Var(e)"] == pytest.approx(7.466667, abs=1e-6)
    assert value["Var(u)"] == pytest.approx(0.766667, abs=1e-6)
    assert value["2 Cov(e, u)"] == pytest.approx(-0.866667, abs=1e-6)
    parts = value["Var(e)"] + value["Var(u)"] + value["2 Cov(e, u)"]
    assert parts == pytest.approx(value["Var(R)"], abs=1e-12)
    assert share["Var(R)"] == 1.0
    assert sum(share[t] for t in ("Var(e)", "Var(u)", "2 Cov(e, u)")) == pytest.approx(
        1.0, abs=1e-12
    )


def test_an_exact_slope_is_recovered():
    errors = np.array([-3.0, -1.0, 0.0, 2.0, 5.0, 1.0])
    x = np.column_stack([np.ones(6), errors])
    beta, se = ols_hc3(2 * errors + 3, x)
    assert beta[1] == pytest.approx(2.0, abs=1e-9)
    assert beta[0] == pytest.approx(3.0, abs=1e-9)
    assert se[1] == pytest.approx(0.0, abs=1e-9)
    fit = fit_total_private(six_year_sample(revisions=(2 * errors + 3).tolist()))
    assert fit.slope == pytest.approx(2.0, abs=1e-9)
    assert fit.se == pytest.approx(0.0, abs=1e-9)


def test_moments_use_the_sample_divisor():
    table = moments(six_year_sample())
    assert table["series"].to_list() == ["revision", "error", "remainder"]
    mean = dict(zip(table["series"], table["mean"], strict=True))
    sd = dict(zip(table["series"], table["sd"], strict=True))
    assert mean["error"] == pytest.approx(4.0 / 6)
    assert sd["revision"] == pytest.approx(7.366667**0.5, abs=1e-6)
    assert sd["error"] == pytest.approx(7.466667**0.5, abs=1e-6)
    assert sd["remainder"] == pytest.approx(0.766667**0.5, abs=1e-6)
    assert mean["remainder"] == pytest.approx(mean["revision"] - mean["error"])


def synthetic_inputs(outlier_year: int | None = None):
    schedule = schedule_frame()
    sums = forecast_sums(forecasts_in_force(schedule))
    articles = article_rows(sums)
    totals = {
        row["benchmark_year"]: row["value_thousands"]
        for row in articles.iter_rows(named=True)
    }
    extra = []
    for year in range(2009, 2026):
        error = float((year * 7) % 11 - 5)
        if year == outlier_year:
            error += 200.0
        for kind, value in (
            ("realized", totals[year] + error),
            ("realized_minus_forecast", error),
        ):
            extra.append(
                {
                    "series_kind": "forecast_vs_realized",
                    "benchmark_year": year,
                    "frequency": "annual",
                    "value_kind": kind,
                    "sector": TOTAL_PRIVATE,
                    "value_thousands": value,
                }
            )
    birth_death = pl.concat(
        [
            birth_death_frame(schedule, articles),
            pl.DataFrame(extra).with_columns(pl.col("benchmark_year").cast(pl.Int32)),
        ],
        how="diagonal",
    )
    benchmarks = pl.concat(
        [
            benchmarks_frame(),
            pl.DataFrame(
                [
                    {
                        "benchmark_year": 2026,
                        "benchmark_status": "preliminary",
                        "row_kind": "anchor",
                        "sector": TOTAL_NONFARM,
                        "revision_thousands": -79.0,
                        "article_revision_thousands": None,
                        "discrepancy_status": None,
                    }
                ]
            ).with_columns(
                pl.col("benchmark_year").cast(pl.Int32),
                pl.col("article_revision_thousands").cast(pl.Float64),
                pl.col("discrepancy_status").cast(pl.String),
            ),
        ],
        how="diagonal",
    )
    return birth_death, benchmarks, forecasts_in_force(schedule), sums


def synthetic_sample(outlier_year: int | None = None) -> pl.DataFrame:
    birth_death, benchmarks, in_force, _ = synthetic_inputs(outlier_year)
    return total_private_sample(birth_death, benchmarks, in_force)


def test_total_private_sample_rows():
    birth_death, benchmarks, in_force, sums = synthetic_inputs()
    sample = total_private_sample(birth_death, benchmarks, in_force)
    assert sample["benchmark_year"].to_list() == list(range(2009, 2027))
    assert sample.columns == [
        "benchmark_year",
        "span_start",
        "span_end",
        "regime",
        "straddles",
        "change_marks",
        "forecast",
        "realized",
        "error",
        "private_revision",
        "remainder",
        "total_nonfarm_anchor",
        "government",
        "total_nonfarm_preliminary",
    ]
    row = sample.filter(pl.col("benchmark_year") == 2015).row(0, named=True)
    forecast = sums.filter(
        (pl.col("benchmark_year") == 2015) & (pl.col("sector") == TOTAL_PRIVATE)
    )["forecast_sum"][0]
    assert row["forecast"] == pytest.approx(forecast)
    assert row["error"] == pytest.approx(float((2015 * 7) % 11 - 5))
    assert row["realized"] == pytest.approx(forecast + row["error"])
    # Ten private contributions sum to c - 1 and government is 1 (c = -year).
    assert row["private_revision"] == pytest.approx(-2015.0 - 1.0)
    assert row["government"] == pytest.approx(1.0)
    assert row["total_nonfarm_anchor"] == pytest.approx(-2015.0)
    assert row["remainder"] == pytest.approx(row["private_revision"] - row["error"])
    assert row["total_nonfarm_preliminary"] is None
    assert row["regime"] == "quarterly"
    last = sample.filter(pl.col("benchmark_year") == 2026).row(0, named=True)
    forecast_2026 = sums.filter(
        (pl.col("benchmark_year") == 2026) & (pl.col("sector") == TOTAL_PRIVATE)
    )["forecast_sum"][0]
    assert last["forecast"] == pytest.approx(forecast_2026)
    assert last["total_nonfarm_preliminary"] == pytest.approx(-79.0)
    for column in (
        "realized",
        "error",
        "private_revision",
        "remainder",
        "total_nonfarm_anchor",
        "government",
    ):
        assert last[column] is None
    assert fitted(sample).height == 17


def test_the_2026_row_never_enters_the_fit():
    base = synthetic_sample()
    outlying = base.with_columns(
        *(
            pl.when(pl.col("benchmark_year") == 2026)
            .then(1e6)
            .otherwise(pl.col(column))
            .alias(column)
            for column in ("forecast", "total_nonfarm_preliminary")
        )
    )
    assert fit_total_private(outlying) == fit_total_private(base)
    assert fit_total_private(base).n == 17


def test_leave_one_regime_out_drops_each_regime():
    sample = fitted(synthetic_sample())
    table = leave_one_regime_out(sample, fit_total_private)
    assert table["regime"].to_list() == [
        regime for regime in REGIMES if regime in set(sample["regime"])
    ]
    assert table["regime"].to_list() == [
        "annual",
        "quarterly",
        "pandemic",
        "post_benchmark_sample",
    ]
    assert table["n"].to_list() == [14, 8, 13, 16]
    assert table.columns == ["regime", "n", "clusters", "slope", "low", "high"]
    outside = sample.filter(pl.col("regime") != "annual")
    assert table["slope"][0] == pytest.approx(fit_total_private(outside).slope)


def test_leave_one_year_out_names_the_outlier():
    full_sample = synthetic_sample(outlier_year=2011)
    sample = fitted(full_sample)
    table = leave_one_year_out(sample, fit_total_private)
    assert table.height == 17
    assert table["n"].to_list() == [16] * 17
    assert 2026 not in table["benchmark_year"].to_list()
    assert 2011 in table["benchmark_year"].to_list()
    assert table["benchmark_year"].to_list() == sorted(table["benchmark_year"])
    full = fit_total_private(full_sample)
    summary = year_refit_summary(table, full)
    assert summary["influential_year"] == 2011
    assert summary["refits"] == 17
    assert summary["min_slope"] <= summary["max_slope"]
    assert summary["min_slope"] == pytest.approx(table["slope"].min())
    assert summary["max_slope"] == pytest.approx(table["slope"].max())
    row = table.filter(pl.col("benchmark_year") == 2011).row(0, named=True)
    assert summary["influential_slope"] == pytest.approx(row["slope"])
    assert isinstance(full, SlopeFit)


def proxy_frame(forecast_sum, revision, supersectors=3, years=4) -> pl.DataFrame:
    """A supersector-major sample with the proxy's columns that the fits read."""
    codes = PRIVATE_SUPERSECTORS[:supersectors]
    return pl.DataFrame(
        {
            "supersector": [code for code in codes for _ in range(years)],
            "benchmark_year": [2004 + k for _ in codes for k in range(years)],
            "forecast_sum": [float(value) for value in forecast_sum],
            "revision": [float(value) for value in revision],
        }
    ).with_columns(pl.col("benchmark_year").cast(pl.Int32))


GOLDEN_FORECAST_SUM = [500, 700, 300, 900, 200, 400, 800, 600, 100, 300, 200, 700]
GOLDEN_REVISION = [1, -2, 0.5, 3, -1, 2, 1, -0.5, 0.2, 1.5, -2, 1]


def test_proxy_fits_match_an_independent_fit():
    sample = proxy_frame(GOLDEN_FORECAST_SUM, GOLDEN_REVISION)
    primary = fit_proxy(sample, year_effects=True)
    secondary = fit_proxy(sample, year_effects=False)
    assert primary.slope == pytest.approx(0.173620, abs=1e-6)
    assert primary.se == pytest.approx(0.365894, abs=1e-6)
    assert secondary.slope == pytest.approx(0.220988, abs=1e-6)
    assert secondary.se == pytest.approx(0.144672, abs=1e-6)
    for result in (primary, secondary):
        assert result.clusters == 4
        assert result.n == 12
        assert result.p_one is None
        assert result.r_squared is None


def test_an_exact_theta_is_recovered_after_dropping_the_reference_year():
    forecast = [500.0, 700, 300, 900, 200, 400, 800, 600, 100, 300, 200, 700]
    supersector_effect = [0.0] * 4 + [2.0] * 4 + [-1.0] * 4
    year_effect = [0.0, 1.5, -2.0, 0.7] * 3
    revision = [
        a + g + 0.3 * f / 100
        for a, g, f in zip(supersector_effect, year_effect, forecast, strict=True)
    ]
    sample = proxy_frame(forecast, revision)
    assert fit_proxy(sample, year_effects=True).slope == pytest.approx(0.3)
    subset = sample.filter(pl.col("benchmark_year") != 2004)
    refit = fit_proxy(subset, year_effects=True)
    assert refit.slope == pytest.approx(0.3)
    for year in (2005, 2006, 2007):
        leave_out = sample.filter(pl.col("benchmark_year") != year)
        slope = fit_proxy(leave_out, year_effects=True).slope
        assert np.isfinite(slope)
        assert slope == pytest.approx(0.3)


def synthetic_proxy_inputs(skip: tuple[str, int] | None = None):
    in_force = forecasts_in_force(schedule_frame())
    benchmarks = benchmarks_frame()
    if skip is not None:
        code, year = skip
        benchmarks = benchmarks.filter(
            ~(
                (pl.col("sector") == code)
                & (pl.col("benchmark_year") == year)
                & (pl.col("row_kind") == "sector_contribution")
            )
        )
    return in_force, benchmarks


def synthetic_proxy_sample() -> pl.DataFrame:
    return proxy_sample(*synthetic_proxy_inputs())


def test_proxy_sample_has_220_rows_on_a_full_input():
    sample = synthetic_proxy_sample()
    assert sample.height == 220
    assert sample["supersector"].n_unique() == 10
    assert sorted(sample["benchmark_year"].unique().to_list()) == list(
        range(2004, 2026)
    )
    assert "90" not in sample["supersector"].to_list()
    assert sample.columns == [
        "benchmark_year",
        "supersector",
        "forecast_sum",
        "revision",
        "source_locator",
        "regime",
        "straddles",
        "change_marks",
    ]
    row = sample.filter(
        (pl.col("benchmark_year") == 2015) & (pl.col("supersector") == "20")
    ).row(0, named=True)
    assert row["revision"] == pytest.approx(1.0)
    assert row["source_locator"] == "table-2-2015-20"
    assert row["regime"] == "quarterly"
    assert row["forecast_sum"] == pytest.approx(
        forecast_sums(forecasts_in_force(schedule_frame())).filter(
            (pl.col("benchmark_year") == 2015) & (pl.col("sector") == "20")
        )["forecast_sum"][0]
    )


def test_a_missing_contribution_is_refused():
    in_force, benchmarks = synthetic_proxy_inputs(skip=("30", 2010))
    with pytest.raises(ValueError, match=r"2010.*30|30.*2010"):
        proxy_sample(in_force, benchmarks)


def test_a_missing_forecast_sum_is_refused():
    in_force, benchmarks = synthetic_proxy_inputs()
    short = in_force.filter(
        ~((pl.col("sector") == "40") & (pl.col("benchmark_year") == 2012))
    )
    with pytest.raises(ValueError, match=r"2012.*40|40.*2012"):
        proxy_sample(short, benchmarks)


def _null_contribution(benchmarks: pl.DataFrame, code: str, year: int) -> pl.DataFrame:
    return benchmarks.with_columns(
        pl.when(
            (pl.col("sector") == code)
            & (pl.col("benchmark_year") == year)
            & (pl.col("row_kind") == "sector_contribution")
        )
        .then(None)
        .otherwise(pl.col("revision_thousands"))
        .alias("revision_thousands")
    )


def test_a_footnoted_zero_contribution_counts_as_zero():
    in_force, benchmarks = synthetic_proxy_inputs()
    sample = proxy_sample(in_force, _null_contribution(benchmarks, "10", 2023))
    assert sample.height == 220
    row = sample.filter(
        (pl.col("benchmark_year") == 2023) & (pl.col("supersector") == "10")
    ).row(0, named=True)
    assert row["revision"] == 0.0


@pytest.mark.parametrize(("code", "year"), [("10", 2022), ("20", 2023), ("10", 2024)])
def test_any_other_null_contribution_is_still_refused(code, year):
    in_force, benchmarks = synthetic_proxy_inputs()
    with pytest.raises(ValueError, match=rf"{year} supersector {code}"):
        proxy_sample(in_force, _null_contribution(benchmarks, code, year))


def test_proxy_leave_one_out_reuses_the_helpers():
    sample = synthetic_proxy_sample().with_columns(
        ((pl.col("benchmark_year") * 3 + pl.col("supersector").cast(pl.Int32) * 5) % 7)
        .cast(pl.Float64)
        .alias("revision"),
        (
            pl.col("forecast_sum")
            + (
                (pl.col("benchmark_year") * 11 + pl.col("supersector").cast(pl.Int32))
                % 13
            )
            * 3.0
        ).alias("forecast_sum"),
    )
    fit = partial(fit_proxy, year_effects=True)
    regimes = leave_one_regime_out(sample, fit)
    assert regimes["clusters"].to_list() == [14, 13, 18, 21]
    years = leave_one_year_out(sample, fit)
    assert years.height == 22
    assert years["clusters"].to_list() == [21] * 22


def test_no_proxy_name_says_error():
    sample = synthetic_proxy_sample()
    assert not [column for column in sample.columns if "error" in column]


def test_proxy_interval_and_p_value_use_t_on_clusters_minus_one():
    sample = proxy_frame(GOLDEN_FORECAST_SUM, GOLDEN_REVISION)
    result = fit_proxy(sample, year_effects=True)
    quantile = stats.t.ppf(0.975, 3)
    assert result.low == pytest.approx(result.slope - quantile * result.se)
    assert result.high == pytest.approx(result.slope + quantile * result.se)
    statistic = result.slope / result.se
    assert result.p_zero == pytest.approx(2 * stats.t.sf(abs(statistic), 3))


def test_the_proxy_uses_final_contributions_only():
    in_force, benchmarks = synthetic_proxy_inputs()
    preliminary = benchmarks.filter(
        (pl.col("benchmark_status") == "final")
        & (pl.col("row_kind") == "sector_contribution")
        & (pl.col("sector") == "20")
        & (pl.col("benchmark_year") == 2015)
    ).with_columns(
        pl.lit("preliminary").alias("benchmark_status"),
        pl.lit(999.0).alias("revision_thousands"),
        pl.lit("table-3-prelim").alias("source_locator"),
    )
    sample = proxy_sample(in_force, pl.concat([benchmarks, preliminary]))
    assert sample.height == 220
    row = sample.filter(
        (pl.col("benchmark_year") == 2015) & (pl.col("supersector") == "20")
    ).row(0, named=True)
    assert row["revision"] == pytest.approx(1.0)
    assert row["source_locator"] == "table-2-2015-20"


def test_proxy_rows_carry_their_spans_regime_and_marks():
    sample = synthetic_proxy_sample()
    rows = sample.filter(pl.col("supersector") == "10").sort("benchmark_year")
    by_year = {row["benchmark_year"]: row for row in rows.iter_rows(named=True)}
    assert by_year[2011]["straddles"] is True
    assert by_year[2011]["change_marks"] == "2011-01"
    assert by_year[2011]["regime"] == "annual"
    assert by_year[2012]["straddles"] is False
    assert by_year[2012]["change_marks"] == ""
    assert by_year[2012]["regime"] == "quarterly"
