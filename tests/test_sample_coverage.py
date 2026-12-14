"""Tests for the O14 revision sample and checks of `ces_revisions.sample_coverage`."""

from __future__ import annotations

import itertools
from datetime import date

import numpy as np
import polars as pl
import pytest
from scipy import stats

from ces_revisions.collection_window import five_week_interval
from ces_revisions.sample_coverage import (
    BENCHMARK_MONTHS,
    COVARIATES,
    FIT_KEYS,
    FORMS,
    GOVERNMENT,
    READINGS,
    REVISION_COLUMNS,
    SECTORS,
    SUPERSECTORS,
    apart_table,
    association_fits,
    benchmark_month_failures,
    benchmark_month_refits,
    benchmark_year,
    covariates,
    coverage_failures,
    fit_contrast,
    fit_frame,
    key_failures,
    leave_one_out,
    revision_sample,
    rse_failures,
    ruled_out,
    run_checks,
    sector_year_table,
    span_failures,
)

CHANGE_SCHEMA = {
    "source": pl.String,
    "sector": pl.String,
    "reference_month": pl.Date,
    "seasonal_status": pl.String,
    "release_stage": pl.String,
    "release_month": pl.Date,
    "vintage_id": pl.String,
    "status": pl.String,
    "change_thousands": pl.Int64,
}
PANEL_SCHEMA = {
    "source": pl.String,
    "sector": pl.String,
    "reference_month": pl.Date,
    "seasonal_status": pl.String,
    "measure": pl.String,
    "release_stage": pl.String,
    "value_thousands": pl.Int64,
}


def _change(
    stage,
    value,
    *,
    sector="20",
    month=date(2015, 6, 1),
    status="NSA",
    source="cesvinall",
    state="observed",
    release=None,
):
    return {
        "source": source,
        "sector": sector,
        "reference_month": month,
        "seasonal_status": status,
        "release_stage": stage,
        "release_month": release or month,
        "vintage_id": f"{source}:{release or month}",
        "status": state,
        "change_thousands": value,
    }


def _changes(rows):
    return pl.DataFrame(rows, schema=CHANGE_SCHEMA)


def _level(value, *, sector="20", month=date(2015, 6, 1), status="NSA", stage="F"):
    return {
        "source": "cesvinall",
        "sector": sector,
        "reference_month": month,
        "seasonal_status": status,
        "measure": "level",
        "release_stage": stage,
        "value_thousands": value,
    }


def _panel(rows):
    return pl.DataFrame(rows, schema=PANEL_SCHEMA)


def _days(*months, lapse=()):
    return pl.DataFrame(
        {
            "reference_month": list(months),
            "lapse_delayed": [m in lapse for m in months],
        },
        schema={"reference_month": pl.Date, "lapse_delayed": pl.Boolean},
    )


def _first_to_later(month, *, stage="S", first=30, later=45, level=6000, **kwargs):
    """An F and a later change for one month, with the F level."""
    changes = _changes(
        [
            _change("F", first, month=month, **kwargs),
            _change(
                stage,
                later,
                month=month,
                release=_later_release(month, stage),
                **kwargs,
            ),
        ]
    )
    panel = _panel(
        [
            _level(
                level, month=month, **{k: v for k, v in kwargs.items() if k != "source"}
            )
        ]
    )
    return changes, panel, _days(month)


def _later_release(month, stage):
    """A release one or two months on, as a monthly release schedule would give."""
    months = 1 if stage == "S" else 2
    total = month.year * 12 + month.month - 1 + months
    return date(total // 12, total % 12 + 1, 1)


def _sample_panel():
    """12 sectors by 2002-2025, shaped like the real table."""
    rows = []
    for year in range(2002, 2026):
        for sector in SECTORS:
            level_year = year <= 2009 and sector != GOVERNMENT
            change_year = year >= 2016 and not (
                year in (2016, 2017) and sector in SUPERSECTORS and sector != GOVERNMENT
            )
            published = level_year or change_year
            rows.append(
                {
                    "benchmark_year": year,
                    "sector": sector,
                    "coverage_percent": None if year == 2012 else 40.0,
                    "rse_value": 0.2 if published else None,
                    "rse_measure": "level" if year <= 2009 else "one_month_change",
                }
            )
    return pl.DataFrame(
        rows,
        schema={
            "benchmark_year": pl.Int32,
            "sector": pl.String,
            "coverage_percent": pl.Float64,
            "rse_value": pl.Float64,
            "rse_measure": pl.String,
        },
    )


def _sample_row(
    month, *, year=None, transition="F_T", first=None, later=None, flag=None
):
    first = first or date(month.year, month.month, 1)
    later = later or date(month.year + 1, 2, 1)
    return {
        "sector": "20",
        "reference_month": month,
        "seasonal_status": "NSA",
        "transition": transition,
        "first_release_month": first,
        "later_release_month": later,
        "benchmark_year": year if year is not None else month.year - (month.month < 4),
        "benchmark_month": flag if flag is not None else later.year > first.year,
    }


def _sample(*rows):
    schema = {
        "sector": pl.String,
        "reference_month": pl.Date,
        "seasonal_status": pl.String,
        "transition": pl.String,
        "first_release_month": pl.Date,
        "later_release_month": pl.Date,
        "benchmark_year": pl.Int32,
        "benchmark_month": pl.Boolean,
    }
    return pl.DataFrame(rows, schema=schema)


def test_benchmark_year_starts_in_april():
    months = [date(2010, 3, 1), date(2010, 4, 1), date(2003, 5, 1), date(2026, 1, 1)]
    frame = pl.DataFrame({"month": months}).select(benchmark_year("month"))
    assert frame.to_series().to_list() == [2009, 2010, 2003, 2025]
    assert frame.to_series().dtype == pl.Int32


def test_revision_is_scaled_by_the_first_print_level():
    changes, panel, days = _first_to_later(date(2015, 6, 1))
    sample = revision_sample(changes, panel, days)
    assert sample["revision"].to_list() == [pytest.approx(0.25)]
    assert sample["first_level"].to_list() == [6000]

    month = date(2015, 6, 1)
    changes = _changes(
        [
            _change("F", 30, month=month, status="SA"),
            _change("S", 45, month=month, status="SA", release=date(2015, 7, 1)),
            _change("F", 0, month=month, status="NSA"),
            _change("S", 99, month=month, status="NSA", release=date(2015, 7, 1)),
        ]
    )
    panel = _panel([_level(6000, month=month, status="SA"), _level(1000, month=month)])
    sample = revision_sample(changes, panel, _days(month)).sort("seasonal_status")
    assert sample["seasonal_status"].to_list() == ["NSA", "SA"]
    assert sample["revision"].to_list() == [pytest.approx(9.9), pytest.approx(0.25)]


def test_cesnaicsrev_and_unobserved_rows_never_enter():
    month = date(2015, 6, 1)
    changes = _changes(
        [
            _change("F", 30, month=month),
            _change("S", 45, month=month, release=date(2015, 7, 1)),
            _change("F", 30, month=month, sector="10", source="cesnaicsrev"),
            _change("S", 45, month=month, sector="10", source="cesnaicsrev"),
            _change("F", 30, month=month, sector="30"),
            _change("S", None, month=month, sector="30", state="right_censored"),
        ]
    )
    panel = _panel([_level(6000, month=month), _level(6000, month=month, sector="30")])
    sample = revision_sample(changes, panel, _days(month))
    assert sample.select("sector", "transition").rows() == [("20", "F_S")]


def test_dropped_months_leave_before_the_key_check():
    changes = _changes(
        [
            _change("F", 30, month=date(2025, 10, 1)),
            _change("S", None, month=date(2025, 9, 1), state="missing_vintage"),
        ]
    )
    panel = _panel([_level(None, month=date(2025, 10, 1))])
    assert key_failures(changes, panel) == []
    assert revision_sample(changes, panel, _days()).height == 0


def test_samples_are_labelled():
    months = [date(2013, 10, 1), date(2020, 6, 1), date(2019, 6, 1)]
    parts = [_first_to_later(m) for m in months]
    changes = pl.concat(p[0] for p in parts)
    panel = pl.concat(p[1] for p in parts)
    days = _days(*months, lapse=(date(2013, 10, 1),))
    sample = revision_sample(changes, panel, days).sort("reference_month")
    assert dict(zip(sample["reference_month"], sample["sample"], strict=True)) == {
        date(2013, 10, 1): "lapse",
        date(2019, 6, 1): "main",
        date(2020, 6, 1): "pandemic",
    }


def test_a_missing_collection_days_row_raises():
    changes, panel, _ = _first_to_later(date(2015, 6, 1))
    with pytest.raises(ValueError, match="2015-06"):
        revision_sample(changes, panel, _days())


def test_benchmark_month_rule():
    cases = [
        (date(2015, 12, 1), "S", True),
        (date(2015, 11, 1), "T", True),
        (date(2015, 12, 1), "T", True),
        (date(2015, 10, 1), "T", False),
        (date(2015, 11, 1), "S", False),
    ]
    for month, stage, expected in cases:
        sample = revision_sample(*_first_to_later(month, stage=stage))
        assert sample["transition"].to_list() == [f"F_{stage}"]
        assert sample["benchmark_month"].to_list() == [expected], (month, stage)


def test_a_duplicated_change_fails_the_key_check():
    month = date(2015, 6, 1)
    changes = _changes(
        [
            _change("F", 30, month=month),
            _change("S", 45, month=month),
            _change("S", 46, month=month),
        ]
    )
    failures = key_failures(changes, _panel([_level(6000, month=month)]))
    assert len(failures) == 1
    assert "20" in failures[0]
    assert "2015-06" in failures[0]


def test_a_missing_first_level_fails_the_key_check():
    month = date(2015, 6, 1)
    changes = _changes([_change("F", 30, month=month)])
    failures = key_failures(changes, _panel([_level(None, month=month)]))
    assert len(failures) == 1
    assert "2015-06" in failures[0]


def test_coverage_check():
    assert coverage_failures(_sample_panel()) == []
    panel = _sample_panel().with_columns(
        coverage_percent=pl.when(
            (pl.col("benchmark_year") == 2012) & (pl.col("sector") == "20")
        )
        .then(30.0)
        .otherwise(pl.col("coverage_percent"))
    )
    failures = coverage_failures(panel)
    assert len(failures) == 1
    assert "2012" in failures[0]
    panel = _sample_panel().with_columns(
        coverage_percent=pl.when(
            (pl.col("benchmark_year") == 2014) & (pl.col("sector") == "40")
        )
        .then(None)
        .otherwise(pl.col("coverage_percent"))
    )
    failures = coverage_failures(panel)
    assert len(failures) == 1
    assert "2014" in failures[0]
    assert "40" in failures[0]


def test_rse_check():
    assert rse_failures(_sample_panel()) == []
    level_for_government = _sample_panel().with_columns(
        rse_value=pl.when(
            (pl.col("benchmark_year") == 2005) & (pl.col("sector") == GOVERNMENT)
        )
        .then(0.4)
        .otherwise(pl.col("rse_value"))
    )
    failures = rse_failures(level_for_government)
    assert len(failures) == 1
    assert "2005" in failures[0]
    assert GOVERNMENT in failures[0]
    missing = _sample_panel().with_columns(
        rse_value=pl.when(
            (pl.col("benchmark_year") == 2018) & (pl.col("sector") == "70")
        )
        .then(None)
        .otherwise(pl.col("rse_value"))
    )
    failures = rse_failures(missing)
    assert len(failures) == 1
    assert "2018" in failures[0]
    assert "70" in failures[0]


def test_span_check():
    good = _sample(_sample_row(date(2011, 4, 1)), _sample_row(date(2011, 3, 1)))
    assert span_failures(good) == []
    bad = _sample(_sample_row(date(2011, 3, 1), year=2011))
    failures = span_failures(bad)
    assert len(failures) == 1
    assert "2011-03" in failures[0]
    outside = _sample(_sample_row(date(2002, 5, 1)))
    assert "2002-05" in span_failures(outside)[0]


def test_benchmark_month_check():
    december = _sample_row(
        date(2015, 12, 1), first=date(2015, 12, 1), later=date(2016, 2, 1)
    )
    assert december["benchmark_month"] is True
    assert benchmark_month_failures(_sample(december)) == []
    broken = _sample(
        _sample_row(
            date(2015, 12, 1),
            first=date(2015, 12, 1),
            later=date(2016, 2, 1),
            flag=False,
        )
    )
    failures = benchmark_month_failures(broken)
    assert len(failures) == 1
    assert "2015-12" in failures[0]


def test_run_checks_names_each_check():
    month = date(2015, 6, 1)
    changes = _changes(
        [
            _change("F", 30, month=month),
            _change("S", 1, month=month),
            _change("S", 2, month=month),
        ]
    )
    panel = _panel([_level(6000, month=month)])
    sample_panel = _sample_panel().with_columns(
        coverage_percent=pl.when(
            (pl.col("benchmark_year") == 2014) & (pl.col("sector") == "40")
        )
        .then(None)
        .otherwise(pl.col("coverage_percent")),
        rse_value=pl.when(
            (pl.col("benchmark_year") == 2018) & (pl.col("sector") == "70")
        )
        .then(None)
        .otherwise(pl.col("rse_value")),
    )
    sample = _sample(
        _sample_row(date(2011, 3, 1), year=2011),
        _sample_row(
            date(2015, 12, 1),
            first=date(2015, 12, 1),
            later=date(2016, 2, 1),
            flag=False,
        ),
    )
    failures = run_checks(changes, panel, sample_panel, sample)
    prefixes = {f.split(":")[0] for f in failures}
    assert prefixes == {"keys", "coverage", "rse", "spans", "benchmark months"}
    assert (
        run_checks(changes.head(0), panel.head(0), _sample_panel(), sample.head(0))
        == []
    )


def test_a_downward_revision_has_a_positive_size():
    changes, panel, days = _first_to_later(date(2015, 6, 1), first=45, later=30)
    assert revision_sample(changes, panel, days)["revision"].to_list() == [
        pytest.approx(0.25)
    ]


def test_pandemic_months_include_both_boundaries():
    months = [date(2020, 2, 1), date(2020, 3, 1), date(2021, 12, 1), date(2022, 1, 1)]
    parts = [_first_to_later(m) for m in months]
    changes = pl.concat(p[0] for p in parts)
    panel = pl.concat(p[1] for p in parts)
    sample = revision_sample(changes, panel, _days(*months))
    labels = dict(zip(sample["reference_month"], sample["sample"], strict=True))
    assert [labels[m] for m in months] == ["main", "pandemic", "pandemic", "main"]


def test_the_five_week_flag_follows_the_calendar():
    months = [date(2015, 6, 1), date(2015, 7, 1)]
    parts = [_first_to_later(m) for m in months]
    changes = pl.concat(p[0] for p in parts)
    panel = pl.concat(p[1] for p in parts)
    sample = revision_sample(changes, panel, _days(*months)).sort("reference_month")
    assert sample["five_week"].to_list() == [five_week_interval(m) for m in months]
    assert sample["five_week"].to_list() == [False, True]


def test_sectors_outside_the_sample_never_enter():
    changes, panel, days = _first_to_later(date(2015, 6, 1), sector="99")
    assert revision_sample(changes, panel, days).height == 0
    assert key_failures(changes, panel) == []


def test_two_first_levels_fail_the_key_check():
    month = date(2015, 6, 1)
    changes = _changes([_change("F", 30, month=month)])
    panel = _panel([_level(6000, month=month), _level(6001, month=month)])
    failures = key_failures(changes, panel)
    assert len(failures) == 1
    assert "2015-06" in failures[0]


def test_two_change_rows_do_not_hide_in_other_statuses():
    month = date(2015, 6, 1)
    changes = _changes(
        [
            _change("F", 30, month=month),
            _change("S", 45, month=month),
            _change("S", 46, month=month, status="SA"),
        ]
    )
    panel = _panel([_level(6000, month=month)])
    assert key_failures(changes, panel) == []


def test_a_cesnaicsrev_sector_with_levels_still_never_enters():
    month = date(2015, 6, 1)
    changes = _changes(
        [
            _change("F", 30, month=month, sector="10", source="cesnaicsrev"),
            _change("S", 45, month=month, sector="10", source="cesnaicsrev"),
        ]
    )
    panel = _panel([_level(6000, month=month, sector="10")])
    assert revision_sample(changes, panel, _days(month)).height == 0
    assert key_failures(changes, panel) == []


def test_span_check_accepts_the_last_table_year_and_rejects_the_next():
    last = _sample(_sample_row(date(2025, 6, 1)), _sample_row(date(2026, 1, 1)))
    assert span_failures(last) == []
    beyond = _sample(_sample_row(date(2026, 4, 1)))
    assert "2026-04" in span_failures(beyond)[0]


def test_benchmark_month_check_flags_a_true_flag_within_one_year():
    same_year = _sample_row(
        date(2015, 6, 1), first=date(2015, 6, 1), later=date(2015, 7, 1), flag=False
    )
    assert benchmark_month_failures(_sample(same_year)) == []
    wrongly_true = _sample_row(
        date(2015, 6, 1), first=date(2015, 6, 1), later=date(2015, 7, 1), flag=True
    )
    assert "2015-06" in benchmark_month_failures(_sample(wrongly_true))[0]


def _covariate_panel():
    """The synthetic sample panel with a coverage that names its year and a break in 2016."""
    return _sample_panel().with_columns(
        coverage_percent=pl.when(pl.col("benchmark_year") == 2012)
        .then(None)
        .otherwise(pl.col("benchmark_year").cast(pl.Float64)),
        rse_definition_break=pl.col("benchmark_year") == 2016,
    )


def _revision_row(
    month, revision, *, status="NSA", transition="F_S", sample="main", sector="20"
):
    return {
        "sector": sector,
        "reference_month": month,
        "seasonal_status": status,
        "transition": transition,
        "revision": revision,
        "benchmark_year": month.year - (month.month < 4),
        "sample": sample,
    }


def _revisions(*rows):
    schema = {
        "sector": pl.String,
        "reference_month": pl.Date,
        "seasonal_status": pl.String,
        "transition": pl.String,
        "revision": pl.Float64,
        "benchmark_year": pl.Int32,
        "sample": pl.String,
    }
    return pl.DataFrame(rows, schema=schema)


def _both_statuses(month, revision, **kwargs):
    return [
        _revision_row(month, revision, status=status, **kwargs)
        for status in ("NSA", "SA")
    ]


def _cell(table, sector, year):
    return table.filter(
        (pl.col("sector") == sector) & (pl.col("benchmark_year") == year)
    ).row(0, named=True)


def test_covariates_split_the_rse_regimes():
    result = covariates(_covariate_panel())
    early = result.filter(
        (pl.col("sector") == "20") & (pl.col("benchmark_year") == 2005)
    ).row(0, named=True)
    late = result.filter(
        (pl.col("sector") == "20") & (pl.col("benchmark_year") == 2019)
    ).row(0, named=True)
    gap = result.filter(
        (pl.col("sector") == "20") & (pl.col("benchmark_year") == 2012)
    ).row(0, named=True)
    assert (early["rse_level"], early["rse_change"]) == (0.2, None)
    assert (late["rse_level"], late["rse_change"]) == (None, 0.2)
    assert gap["coverage"] is None
    assert early["coverage"] == 2005.0
    assert result.height == 24 * 12
    assert result.schema["coverage"] == pl.Float64


def test_sector_year_table_has_every_cell():
    sample = _revisions(*_both_statuses(date(2015, 6, 1), 0.1))
    table = sector_year_table(sample, covariates(_covariate_panel()))
    assert table.height == 276
    assert set(table["sector"]) == set(SECTORS)
    assert set(table["benchmark_year"]) == set(range(2003, 2026))
    assert _cell(table, "20", 2020)["months_f_s"] == 0
    gap = _cell(table, "20", 2012)
    assert gap["coverage"] is None
    assert "no table" in gap["marks"]
    assert _cell(table, "20", 2015)["months_f_s"] == 1


def test_rse_marks():
    table = sector_year_table(_revisions(), covariates(_covariate_panel()))
    assert _cell(table, "20", 2011)["marks"] == "no RSE"
    assert _cell(table, "20", 2012)["marks"] == "no table, no RSE"
    assert _cell(table, "00", 2016)["marks"] == "RSE break"
    assert _cell(table, "20", 2016)["marks"] == "RSE break, no RSE"
    assert _cell(table, "20", 2019)["marks"] == ""
    government = _cell(table, GOVERNMENT, 2005)
    assert government["marks"] == "no RSE"
    assert government["coverage"] == 2005.0
    assert government["rse_value"] is None
    private_2016 = _cell(table, "20", 2016)
    assert private_2016["rse_value"] is None


def test_mean_and_counts():
    month = date(2019, 6, 1)
    sample = _revisions(
        *_both_statuses(month, 0.1),
        *_both_statuses(date(2019, 7, 1), 0.3),
        *_both_statuses(month, 0.5, transition="F_T"),
    )
    row = _cell(sector_year_table(sample, covariates(_covariate_panel())), "20", 2019)
    assert row["NSA_F_S"] == pytest.approx(0.2)
    assert row["SA_F_S"] == pytest.approx(0.2)
    assert row["months_f_s"] == 2
    assert row["NSA_F_T"] == pytest.approx(0.5)
    assert row["months_f_t"] == 1
    assert row["coverage"] == 2019.0
    assert row["rse_value"] == 0.2
    assert row["rse_measure"] == "one_month_change"
    assert REVISION_COLUMNS == ("NSA_F_S", "NSA_F_T", "SA_F_S", "SA_F_T")


def test_apart_table_keeps_pandemic_and_lapse_apart():
    sample = _revisions(
        *_both_statuses(date(2020, 6, 1), 0.4, sample="pandemic"),
        *_both_statuses(date(2013, 1, 1), 0.7, sample="lapse"),
        *_both_statuses(date(2015, 6, 1), 0.1),
    )
    cov = covariates(_covariate_panel())
    main = sector_year_table(sample, cov)
    assert main["months_f_s"].sum() == 1
    apart = apart_table(sample, cov)
    assert apart.height == 24
    pandemic = apart.filter(
        (pl.col("sector") == "20") & (pl.col("group") == "pandemic")
    ).row(0, named=True)
    lapse = apart.filter((pl.col("sector") == "20") & (pl.col("group") == "lapse")).row(
        0, named=True
    )
    assert pandemic["months"] == 1
    assert pandemic["NSA_F_S"] == pytest.approx(0.4)
    assert pandemic["coverage"] == 2020.0
    assert lapse["NSA_F_S"] == pytest.approx(0.7)
    assert lapse["months"] == 1
    assert lapse["coverage"] is None


def test_uneven_nsa_and_sa_counts_raise_naming_the_year():
    sample = _revisions(
        _revision_row(date(2015, 6, 1), 0.1, status="NSA"),
    )
    with pytest.raises(ValueError, match="2015"):
        sector_year_table(sample, covariates(_covariate_panel()))


def test_apart_coverage_is_the_mean_of_the_months_with_a_table():
    sample = _revisions(
        *_both_statuses(date(2020, 6, 1), 0.4, sample="pandemic"),
        *_both_statuses(date(2021, 6, 1), 0.6, sample="pandemic"),
        *_both_statuses(date(2013, 1, 1), 0.7, sample="lapse"),
        *_both_statuses(date(2014, 6, 1), 0.9, sample="lapse"),
        *_both_statuses(date(2014, 6, 1), 0.5, sample="lapse", transition="F_T"),
    )
    apart = apart_table(sample, covariates(_covariate_panel()))
    pandemic = apart.filter(
        (pl.col("sector") == "20") & (pl.col("group") == "pandemic")
    ).row(0, named=True)
    lapse = apart.filter((pl.col("sector") == "20") & (pl.col("group") == "lapse")).row(
        0, named=True
    )
    assert pandemic["coverage"] == 2020.5
    assert pandemic["NSA_F_S"] == pytest.approx(0.5)
    assert lapse["months"] == 2
    assert lapse["coverage"] == 2014.0
    assert lapse["NSA_F_T"] == pytest.approx(0.5)
    empty = apart.filter(pl.col("sector") == "00")
    assert empty["months"].to_list() == [0, 0]
    assert empty["NSA_F_S"].to_list() == [None, None]


def test_the_mean_is_not_the_median():
    sample = _revisions(
        *_both_statuses(date(2019, 6, 1), 0.1),
        *_both_statuses(date(2019, 7, 1), 0.2),
        *_both_statuses(date(2019, 8, 1), 0.6),
    )
    row = _cell(sector_year_table(sample, covariates(_covariate_panel())), "20", 2019)
    assert row["NSA_F_S"] == pytest.approx(0.3)
    assert row["SA_F_S"] == pytest.approx(0.3)


@pytest.mark.parametrize(
    "rows",
    [
        [_revision_row(date(2015, 6, 1), 0.1, status="SA")],
        [
            *_both_statuses(date(2015, 6, 1), 0.1),
            _revision_row(date(2015, 6, 1), 0.2, status="SA", transition="F_T"),
        ],
        [
            *_both_statuses(date(2015, 6, 1), 0.1, transition="F_T"),
            _revision_row(date(2015, 7, 1), 0.2, status="NSA", transition="F_T"),
        ],
    ],
    ids=["sa-only", "f_t-sa-extra", "f_t-nsa-extra"],
)
def test_every_uneven_shape_raises(rows):
    with pytest.raises(ValueError, match="2015"):
        sector_year_table(_revisions(*rows), covariates(_covariate_panel()))


def test_a_null_coverage_outside_2012_is_not_marked_no_table():
    panel = _covariate_panel().with_columns(
        coverage_percent=pl.when(pl.col("benchmark_year") == 2008)
        .then(None)
        .otherwise(pl.col("coverage_percent"))
    )
    row = _cell(sector_year_table(_revisions(), covariates(panel)), "20", 2008)
    assert row["coverage"] is None
    assert "no table" not in row["marks"]


def test_coverage_is_float64_whatever_the_input_type():
    panel = _covariate_panel().with_columns(pl.col("coverage_percent").cast(pl.Int64))
    assert covariates(panel).schema["coverage"] == pl.Float64


def test_coverage_follows_the_sector_in_both_tables():
    panel = _covariate_panel().with_columns(
        coverage_percent=pl.when(pl.col("sector") == "30")
        .then(pl.col("coverage_percent") + 1)
        .otherwise(pl.col("coverage_percent"))
    )
    cov = covariates(panel)
    sample = _revisions(
        *_both_statuses(date(2020, 6, 1), 0.4, sample="pandemic", sector="30"),
        *_both_statuses(date(2019, 6, 1), 0.4, sector="30"),
    )
    assert _cell(sector_year_table(sample, cov), "30", 2019)["coverage"] == 2020.0
    assert _cell(sector_year_table(sample, cov), "20", 2019)["coverage"] == 2019.0
    apart = apart_table(sample, cov)
    thirty = apart.filter(
        (pl.col("sector") == "30") & (pl.col("group") == "pandemic")
    ).row(0, named=True)
    assert thirty["coverage"] == 2021.0


def test_the_status_columns_keep_nsa_and_sa_apart():
    month = date(2019, 6, 1)
    sample = _revisions(
        _revision_row(month, 0.1, status="NSA"),
        _revision_row(month, 0.5, status="SA"),
        _revision_row(month, 0.2, status="NSA", transition="F_T"),
        _revision_row(month, 0.9, status="SA", transition="F_T"),
    )
    row = _cell(sector_year_table(sample, covariates(_covariate_panel())), "20", 2019)
    assert row["NSA_F_S"] == pytest.approx(0.1)
    assert row["SA_F_S"] == pytest.approx(0.5)
    assert row["NSA_F_T"] == pytest.approx(0.2)
    assert row["SA_F_T"] == pytest.approx(0.9)


FIT_SECTORS = ("10", "20", "30", "40")
# Six benchmark years in each RSE regime, so that every covariate has rows to fit.
FIT_YEARS = (*range(2004, 2010), *range(2018, 2024))
STATUSES = ("NSA", "SA")
FIT_TRANSITIONS = ("F_S", "F_T")
FIT_SAMPLE_SCHEMA = {
    "sector": pl.String,
    "reference_month": pl.Date,
    "seasonal_status": pl.String,
    "transition": pl.String,
    "revision": pl.Float64,
    "benchmark_year": pl.Int32,
    "five_week": pl.Boolean,
    "benchmark_month": pl.Boolean,
    "sample": pl.String,
}
# An exact fit leaves no residual, so its CR1 variance can round below zero.
EXACT = pytest.mark.filterwarnings(
    "ignore:invalid value encountered in sqrt:RuntimeWarning"
)


def _calendar_month(year, month):
    """The reference month of calendar month `month` in benchmark year `year`."""
    return date(year if month >= 4 else year + 1, month, 1)


def _covariate_value(sector_index, year_index):
    """A covariate that no sum of a sector effect and a year effect reproduces."""
    return 60.0 + sector_index + 0.5 * year_index + 2.0 * sector_index * year_index


def _fit_covariates(value=_covariate_value):
    rows = [
        {
            "benchmark_year": year,
            "sector": sector,
            "coverage": value(si, yi),
            "rse_level": value(si, yi) / 100,
            "rse_change": value(si, yi) / 100,
        }
        for si, sector in enumerate(FIT_SECTORS)
        for yi, year in enumerate(FIT_YEARS)
    ]
    return pl.DataFrame(
        rows,
        schema={
            "benchmark_year": pl.Int32,
            "sector": pl.String,
            "coverage": pl.Float64,
            "rse_level": pl.Float64,
            "rse_change": pl.Float64,
        },
    )


def _fit_sample(revision, *, sectors=FIT_SECTORS, years=FIT_YEARS):
    """Every status and transition of `sectors` by `years` by 12 months.

    `revision(sector_index, year_index, calendar_month, five_week)` gives each row's revision.
    """
    rows = []
    for si, sector in enumerate(sectors):
        for yi, year in enumerate(years):
            for month in range(1, 13):
                reference = _calendar_month(year, month)
                five = five_week_interval(reference)
                for status, transition in itertools.product(STATUSES, FIT_TRANSITIONS):
                    rows.append(
                        {
                            "sector": sector,
                            "reference_month": reference,
                            "seasonal_status": status,
                            "transition": transition,
                            "revision": revision(si, yi, month, five),
                            "benchmark_year": year,
                            "five_week": five,
                            "benchmark_month": month in BENCHMARK_MONTHS[transition],
                            "sample": "main",
                        }
                    )
    return pl.DataFrame(rows, schema=FIT_SAMPLE_SCHEMA)


def _exact_revision(si, yi, month, five):
    """Sector, year and month effects, 0.2 per 5-week month and 0.004 per coverage point."""
    return (
        0.3 * si
        + 0.1 * yi**2
        + 0.05 * month
        + 0.2 * five
        + 0.004 * _covariate_value(si, yi)
    )


def _noisy_revision():
    rng = np.random.default_rng(14)
    return lambda si, yi, month, five: (
        _exact_revision(si, yi, month, five) + float(rng.normal(0, 0.3))
    )


def _group(frame, status="NSA", transition="F_S"):
    return frame.filter(
        pl.col("seasonal_status") == status, pl.col("transition") == transition
    )


def _fit_row(fits, covariate="coverage", status="NSA", transition="F_S", **keys):
    keys = {
        "covariate": covariate,
        "seasonal_status": status,
        "transition": transition,
        "reading": "within",
        "form": "year",
        **keys,
    }
    return fits.filter(*(pl.col(name) == value for name, value in keys.items())).row(
        0, named=True
    )


def _same_keys(fits, row):
    return fits.filter(*(pl.col(name) == row[name] for name in FIT_KEYS)).row(
        0, named=True
    )


def _coverage_group(sample):
    return _group(fit_frame(sample, _fit_covariates(), "coverage"))


@EXACT
def test_the_year_form_recovers_an_exact_slope():
    fit = fit_contrast(
        _coverage_group(_fit_sample(_exact_revision)),
        "coverage",
        reading="within",
        form="year",
    )
    assert fit.contrast == pytest.approx(0.04, abs=1e-9)
    assert np.isfinite(fit.se)


@EXACT
def test_refits_without_december_or_the_first_year_or_sector_stay_exact():
    group = _coverage_group(_fit_sample(_exact_revision))
    for refit in (
        group.filter(pl.col("reference_month").dt.month() != 12),
        group.filter(pl.col("benchmark_year") != FIT_YEARS[0]),
        group.filter(pl.col("sector") != FIT_SECTORS[0]),
    ):
        fit = fit_contrast(refit, "coverage", reading="within", form="year")
        assert fit.contrast == pytest.approx(0.04, abs=1e-9)


def test_fit_frame_keeps_each_covariate_in_its_years():
    # Benchmark year 2020 lies wholly in the pandemic months.
    rows = [
        _revision_row(
            _calendar_month(year, 6),
            0.1,
            sector=sector,
            sample="pandemic" if year == 2020 else "main",
        )
        for year in range(2002, 2026)
        for sector in SECTORS
    ]
    rows.append(_revision_row(date(2019, 7, 1), 0.1, sample="lapse"))
    sample = _revisions(*rows).with_columns(
        five_week=pl.lit(False), benchmark_month=pl.lit(False)
    )
    cov = covariates(_covariate_panel())
    rse_level = fit_frame(sample, cov, "rse_level")
    assert set(rse_level["benchmark_year"]) == set(range(2003, 2010))
    assert set(rse_level["sector"]) == set(SUPERSECTORS) - {GOVERNMENT}
    rse_change = fit_frame(sample, cov, "rse_change")
    assert set(rse_change["benchmark_year"]) == {2018, 2019, *range(2021, 2026)}
    assert set(rse_change["sector"]) == set(SUPERSECTORS)
    coverage = fit_frame(sample, cov, "coverage")
    assert set(coverage["benchmark_year"]) == set(range(2003, 2026)) - {2012, 2020}
    assert set(coverage["sector"]) == set(SUPERSECTORS)
    assert set(coverage["sample"]) == {"main"}
    assert coverage.height == 21 * 11
    assert (
        coverage.filter(pl.col("benchmark_year") == 2019)["x"].to_list()
        == [2019.0] * 11
    )


def test_association_fits_has_48_rows():
    sample = _fit_sample(_noisy_revision())
    fits = association_fits(sample, _fit_covariates())
    assert fits.height == 48
    assert fits.select(FIT_KEYS).n_unique() == 48
    assert fits.equals(fits.sort(FIT_KEYS))
    assert set(fits["reading"]) == set(READINGS)
    assert set(fits["form"]) == set(FORMS)
    for covariate in COVARIATES:
        frame = fit_frame(sample, _fit_covariates(), covariate)
        for status, transition in itertools.product(STATUSES, FIT_TRANSITIONS):
            group = _group(frame, status, transition)
            rows = fits.filter(
                pl.col("covariate") == covariate,
                pl.col("seasonal_status") == status,
                pl.col("transition") == transition,
            )
            assert rows.height == 4
            assert set(rows["clusters"]) == {group["benchmark_year"].n_unique()}
            assert set(rows["n"]) == {group.height}
    assert set(fits.filter(pl.col("covariate") == "coverage")["clusters"]) == {12}
    assert set(fits.filter(pl.col("covariate") == "rse_level")["clusters"]) == {6}


@EXACT
def test_rse_contrast_is_per_tenth_of_a_point():
    sample = _fit_sample(
        lambda si, yi, month, five: 0.5 * _covariate_value(si, yi) / 100
    )
    group = _group(fit_frame(sample, _fit_covariates(), "rse_change"))
    for reading, form in itertools.product(READINGS, FORMS):
        fit = fit_contrast(group, "rse_change", reading=reading, form=form)
        assert fit.contrast == pytest.approx(0.05, abs=1e-9)


def test_sector_year_interval_uses_its_own_clusters():
    sample = _fit_sample(_noisy_revision())
    fits = association_fits(sample, _fit_covariates())
    group = _coverage_group(sample)
    row = _fit_row(fits)
    sector_years = group.select("sector", "benchmark_year").n_unique()
    assert row["sector_year_clusters"] == sector_years == 48
    fit = fit_contrast(
        group, "coverage", reading="within", form="year", cluster="sector_year"
    )
    assert fit.clusters == sector_years
    assert fit.contrast == pytest.approx(row["contrast"])
    assert row["sector_year_low"] == pytest.approx(fit.low)
    assert row["sector_year_high"] == pytest.approx(fit.high)
    half = stats.t.ppf(0.975, sector_years - 1) * fit.se
    assert fit.high - fit.contrast == pytest.approx(half)
    assert fit.contrast - fit.low == pytest.approx(half)


def test_the_year_interval_uses_t_on_the_years_less_one():
    group = _coverage_group(_fit_sample(_noisy_revision()))
    fit = fit_contrast(group, "coverage", reading="across", form="trend")
    assert (fit.n, fit.clusters) == (group.height, 12)
    assert fit.se > 0
    half = stats.t.ppf(0.975, 11) * fit.se
    assert fit.high == pytest.approx(fit.contrast + half)
    assert fit.low == pytest.approx(fit.contrast - half)


def test_ruled_out_spans_both_forms():
    keys = {"covariate": "coverage", "seasonal_status": "NSA", "transition": "F_S"}
    fits = pl.DataFrame(
        [
            {**keys, "reading": "within", "form": "trend", "low": -1.0, "high": 2.0},
            {**keys, "reading": "within", "form": "year", "low": 0.0, "high": 3.0},
            {**keys, "reading": "across", "form": "year", "low": -9.0, "high": 9.0},
        ]
    )
    result = ruled_out(fits)
    assert result.height == 1
    row = result.row(0, named=True)
    assert (row["low"], row["high"]) == (-1.0, 3.0)
    assert {k: row[k] for k in keys} == keys


def test_benchmark_month_refits_drop_the_rule_months():
    sample = _fit_sample(_noisy_revision())
    refits = benchmark_month_refits(sample, _fit_covariates())
    assert refits.height == 24
    assert set(refits["reading"]) == {"within"}
    for row in refits.iter_rows(named=True):
        frame = _group(
            fit_frame(sample, _fit_covariates(), row["covariate"]),
            row["seasonal_status"],
            row["transition"],
        )
        assert row["n"] == frame.height
        assert row["refit_n"] == row["n"] - frame["benchmark_month"].sum()
    coverage = _fit_row(refits, transition="F_T")
    assert (coverage["n"], coverage["refit_n"]) == (576, 480)
    assert _fit_row(refits)["refit_n"] == 528


def _planted(year_index=None, sector_index=None):
    """The exact revision, with an extra slope of 0.05 in one year or one supersector."""

    def revision(si, yi, month, five):
        extra = yi == year_index or si == sector_index
        return _exact_revision(si, yi, month, five) + extra * 0.05 * _covariate_value(
            si, yi
        )

    return revision


def _loo_row(table, dropped):
    return _fit_row(table, dropped=dropped)


@EXACT
def test_leave_one_out_names_the_influential_unit():
    by_year = leave_one_out(_fit_sample(_planted(year_index=3)), _fit_covariates())
    assert by_year.height == 48
    assert set(by_year["reading"]) == {"within"}
    row = _loo_row(by_year, "benchmark_year")
    assert row["influential"] == str(FIT_YEARS[3])
    assert row["refits"] == len(FIT_YEARS)
    assert row["influential_contrast"] == pytest.approx(0.04, abs=1e-9)
    assert row["influential_contrast"] in (row["min_contrast"], row["max_contrast"])
    by_sector = leave_one_out(_fit_sample(_planted(sector_index=3)), _fit_covariates())
    row = _loo_row(by_sector, "supersector")
    assert row["influential"] == FIT_SECTORS[3]
    assert row["refits"] == len(FIT_SECTORS)
    assert row["influential_contrast"] == pytest.approx(0.04, abs=1e-9)


def _least_squares_contrast(group, reading, form):
    """10 times the slope on `x` of a design built apart from the module's."""
    frame = group.select(
        "x",
        "sector",
        "benchmark_year",
        five_week=pl.col("five_week").cast(pl.Float64),
        month=pl.col("reference_month").dt.month(),
        trend=pl.col("benchmark_year").cast(pl.Float64),
    )
    dummies = ["month", *(["sector"] if reading == "within" else [])]
    if form == "year":
        dummies.append("benchmark_year")
    unused = ["trend"] if form == "year" else ["benchmark_year"]
    if reading == "across":
        unused.append("sector")
    design = frame.drop(unused).to_dummies(dummies, drop_first=True)
    x = np.column_stack(
        [np.ones(design.height), design.select(pl.all().cast(pl.Float64)).to_numpy()]
    )
    beta = np.linalg.lstsq(x, group["revision"].to_numpy(), rcond=None)[0]
    return 10 * beta[1]


def _year_clustered_se(group):
    """10 times the CR1 standard error on `x`, within year form, clustered by year."""
    sector = group["sector"].to_numpy()
    month = group["reference_month"].dt.month().to_numpy()
    year = group["benchmark_year"].to_numpy()
    x = np.column_stack(
        [
            np.ones(group.height),
            group["x"].to_numpy(),
            *(sector == s for s in FIT_SECTORS[1:]),
            *(month == m for m in range(2, 13)),
            group["five_week"].to_numpy(),
            *(year == y for y in FIT_YEARS[1:]),
        ]
    ).astype(float)
    y = group["revision"].to_numpy()
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    residual = y - x @ beta
    bread = np.linalg.pinv(x.T @ x)
    meat = sum(
        np.outer(
            x[year == g].T @ residual[year == g], x[year == g].T @ residual[year == g]
        )
        for g in FIT_YEARS
    )
    n, k, clusters = len(y), x.shape[1], len(FIT_YEARS)
    factor = clusters / (clusters - 1) * (n - 1) / (n - k)
    return 10 * np.sqrt(factor * (bread @ meat @ bread)[1, 1])


def test_each_reading_and_form_matches_a_least_squares_fit():
    group = _coverage_group(_fit_sample(_noisy_revision()))
    contrasts = set()
    for reading, form in itertools.product(READINGS, FORMS):
        fit = fit_contrast(group, "coverage", reading=reading, form=form)
        assert fit.contrast == pytest.approx(
            _least_squares_contrast(group, reading, form), abs=1e-9
        )
        contrasts.add(round(fit.contrast, 9))
    assert len(contrasts) == 4


@EXACT
def test_the_across_reading_and_the_trend_form_miss_the_exact_slope():
    group = _coverage_group(_fit_sample(_exact_revision))
    for reading, form in (("across", "year"), ("within", "trend")):
        fit = fit_contrast(group, "coverage", reading=reading, form=form)
        assert abs(fit.contrast - 0.04) > 1e-3


@EXACT
def test_rse_level_contrast_is_per_tenth_of_a_point():
    sample = _fit_sample(
        lambda si, yi, month, five: 0.5 * _covariate_value(si, yi) / 100
    )
    group = _group(fit_frame(sample, _fit_covariates(), "rse_level"))
    assert set(group["benchmark_year"]) == set(range(2004, 2010))
    fit = fit_contrast(group, "rse_level", reading="within", form="year")
    assert fit.contrast == pytest.approx(0.05, abs=1e-9)


def test_association_fits_report_the_year_clustered_fit():
    sample = _fit_sample(_noisy_revision())
    fits = association_fits(sample, _fit_covariates())
    for row in fits.iter_rows(named=True):
        group = _group(
            fit_frame(sample, _fit_covariates(), row["covariate"]),
            row["seasonal_status"],
            row["transition"],
        )
        fit = fit_contrast(
            group, row["covariate"], reading=row["reading"], form=row["form"]
        )
        assert (row["n"], row["clusters"]) == (fit.n, fit.clusters)
        for name in ("contrast", "se", "low", "high"):
            assert row[name] == pytest.approx(getattr(fit, name), abs=1e-12)
        assert (
            row["sector_year_clusters"]
            == group.select("sector", "benchmark_year").n_unique()
        )
        assert row["sector_year_high"] - row["sector_year_low"] != pytest.approx(
            row["high"] - row["low"]
        )


def test_benchmark_month_refits_match_their_fits():
    sample = _fit_sample(_noisy_revision())
    fits = association_fits(sample, _fit_covariates())
    refits = benchmark_month_refits(sample, _fit_covariates())
    assert refits.equals(refits.sort(FIT_KEYS))
    for row in refits.iter_rows(named=True):
        main = _same_keys(fits, row)
        for name in ("n", "contrast", "low", "high"):
            assert row[name] == pytest.approx(main[name], abs=1e-12)
        group = _group(
            fit_frame(sample, _fit_covariates(), row["covariate"]),
            row["seasonal_status"],
            row["transition"],
        ).filter(~pl.col("benchmark_month"))
        refit = fit_contrast(
            group, row["covariate"], reading="within", form=row["form"]
        )
        assert row["refit_n"] == refit.n
        for name in ("contrast", "low", "high"):
            assert row[f"refit_{name}"] == pytest.approx(
                getattr(refit, name), abs=1e-12
            )
        assert row["refit_contrast"] != pytest.approx(row["contrast"])


def test_leave_one_out_starts_from_the_full_within_fit():
    sample = _fit_sample(_noisy_revision())
    fits = association_fits(sample, _fit_covariates())
    loo = leave_one_out(sample, _fit_covariates())
    assert loo.equals(loo.sort([*FIT_KEYS, "dropped"]))
    for row in loo.iter_rows(named=True):
        assert row["contrast"] == pytest.approx(_same_keys(fits, row)["contrast"])
        assert row["min_contrast"] < row["max_contrast"]
        assert row["influential_contrast"] in (row["min_contrast"], row["max_contrast"])
        expected = 6 if row["covariate"] != "coverage" else 12
        units = expected if row["dropped"] == "benchmark_year" else len(FIT_SECTORS)
        assert row["refits"] == units


@EXACT
def test_leave_one_out_names_a_unit_whose_removal_lowers_the_contrast():
    # A negative extra slope in one year raises the full contrast above 0.04, so the
    # refit without that year is the smallest, not the largest.
    def raised(si, yi, month, five):
        extra = (yi == 3) * -0.05 * _covariate_value(si, yi)
        return _exact_revision(si, yi, month, five) + extra

    row = _loo_row(
        leave_one_out(_fit_sample(raised), _fit_covariates()), "benchmark_year"
    )
    assert row["contrast"] > 0.04
    assert row["influential"] == str(FIT_YEARS[3])
    assert row["influential_contrast"] == pytest.approx(0.04, abs=1e-9)
    assert row["influential_contrast"] == row["min_contrast"]


def test_leave_one_out_drops_the_named_unit():
    sample = _fit_sample(_noisy_revision())
    loo = leave_one_out(sample, _fit_covariates())
    group = _coverage_group(sample)
    year = _loo_row(loo, "benchmark_year")
    sector = _loo_row(loo, "supersector")
    for row, column in ((year, "benchmark_year"), (sector, "sector")):
        unit = row["influential"]
        value = int(unit) if column == "benchmark_year" else unit
        refit = fit_contrast(
            group.filter(pl.col(column) != value),
            "coverage",
            reading="within",
            form="year",
        )
        assert row["influential_contrast"] == pytest.approx(refit.contrast)


def test_ruled_out_keeps_each_status_and_transition_apart():
    rows = []
    for status, transition, low in (
        ("NSA", "F_S", -1.0),
        ("NSA", "F_T", -2.0),
        ("SA", "F_S", -3.0),
    ):
        for form, shift in (("trend", 0.0), ("year", 1.0)):
            rows.append(
                {
                    "covariate": "coverage",
                    "seasonal_status": status,
                    "transition": transition,
                    "reading": "within",
                    "form": form,
                    "low": low + shift,
                    "high": -low + shift,
                }
            )
    rows.append({**rows[0], "covariate": "rse_level", "low": -7.0, "high": 7.0})
    result = ruled_out(pl.DataFrame(rows))
    assert result.select(
        "covariate", "seasonal_status", "transition", "low", "high"
    ).rows() == [
        ("coverage", "NSA", "F_S", -1.0, 2.0),
        ("coverage", "NSA", "F_T", -2.0, 3.0),
        ("coverage", "SA", "F_S", -3.0, 4.0),
        ("rse_level", "NSA", "F_S", -7.0, 7.0),
    ]


def test_se_is_on_the_scale_of_the_contrast():
    group = _coverage_group(_fit_sample(_noisy_revision()))
    fit = fit_contrast(group, "coverage", reading="within", form="year")
    assert fit.se == pytest.approx(_year_clustered_se(group), rel=1e-9)
    half = stats.t.ppf(0.975, len(FIT_YEARS) - 1) * _year_clustered_se(group)
    assert fit.low == pytest.approx(fit.contrast - half, rel=1e-9)


def _outside_inputs():
    """Seed 78 puts the full trend-form contrast below every refit without a supersector.

    Coverage and the revisions of 2004-2007 are random. The years 2018-2021 carry only
    `rse_change`, so that every covariate has rows to fit.
    """
    rng = np.random.default_rng(78)
    early, late = FIT_YEARS[:4], FIT_YEARS[6:10]
    values = {(s, y): float(rng.lognormal(0, 1)) for s in FIT_SECTORS for y in early}
    noise = rng.standard_t(2, len(values) * 12)
    cell = rng.normal(0, 3, len(values))

    def revision(si, yi, month, five):
        if yi >= len(early):
            return _exact_revision(si, yi, month, five)
        k = si * len(early) + yi
        return float(noise[k * 12 + month - 1] + cell[k])

    covariate_rows = [
        {
            "benchmark_year": year,
            "sector": sector,
            "coverage": values.get((sector, year)),
            "rse_level": values.get((sector, year)),
            "rse_change": _covariate_value(si, yi) / 100 if year in late else None,
        }
        for si, sector in enumerate(FIT_SECTORS)
        for yi, year in enumerate((*early, *late))
    ]
    cov = pl.DataFrame(covariate_rows, schema=_fit_covariates().schema)
    return _fit_sample(revision, years=(*early, *late)), cov


@EXACT
def test_min_and_max_contrast_span_the_refits_alone():
    sample, cov = _outside_inputs()
    loo = leave_one_out(sample, cov)
    row = _fit_row(loo, form="trend", dropped="supersector")
    group = _group(fit_frame(sample, cov, "coverage"))
    refits = [
        fit_contrast(
            group.filter(pl.col("sector") != sector),
            "coverage",
            reading="within",
            form="trend",
        ).contrast
        for sector in FIT_SECTORS
    ]
    assert row["contrast"] < min(refits)
    assert row["min_contrast"] == pytest.approx(min(refits))
    assert row["max_contrast"] == pytest.approx(max(refits))
