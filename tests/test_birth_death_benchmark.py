"""Tests for the O13 forecast in force, spans, regimes and source checks."""

from datetime import date

import polars as pl
import pytest

from ces_revisions.birth_death_benchmark import (
    PRIVATE_SUPERSECTORS,
    TOTAL_NONFARM,
    TOTAL_PRIVATE,
    anchor_differences,
    article_forecast_failures,
    contribution_failures,
    forecast_reconciliation,
    forecast_sums,
    forecasts_in_force,
    month_count_failures,
    run_checks,
    span_year,
    spans,
    supersector_sum_failures,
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
                }
            )
    return pl.DataFrame(
        rows,
        schema_overrides={
            "benchmark_year": pl.Int32,
            "article_revision_thousands": pl.Float64,
            "discrepancy_status": pl.String,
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
