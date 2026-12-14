"""Tests for the O11 fiscal-year and deflator functions of `ces_revisions.funding_staffing`."""

from __future__ import annotations

import math
from datetime import date
from functools import cache

import funding_staffing as report_script
import numpy as np
import polars as pl
import pytest
import vintage_data
from archive_inventory import generated_block, replace_generated
from scipy import stats

from ces_revisions.annual.funding_tables import (
    FUNDING_SCHEMA,
    read_funding_table,
    read_gdpdef,
)
from ces_revisions.collection_window import absolute_revisions, five_week_interval
from ces_revisions.funding_staffing import (
    COVARIATES,
    FIT_KEYS,
    FORMS,
    REVISION_COLUMNS,
    covariates,
    fiscal_year,
    fiscal_year_deflator,
    fiscal_year_table,
    funding_fits,
    lapse_table,
    leave_one_year_out,
    pandemic_table,
    real_budget_authority,
    revision_sample,
    ruled_out,
)


def _gdpdef(values: dict[date, float]) -> pl.DataFrame:
    return pl.DataFrame(
        {"quarter_start": list(values), "gdpdef": list(values.values())},
        schema={"quarter_start": pl.Date, "gdpdef": pl.Float64},
    )


def test_fiscal_year_follows_the_reference_month():
    months = [date(2008, 10, 1), date(2009, 9, 1), date(2025, 9, 1)]
    months += [date(2025, 10, 1), date(2026, 7, 1)]
    frame = pl.DataFrame({"month": months}).select(fiscal_year("month"))
    assert frame.to_series().to_list() == [2009, 2009, 2025, 2026, 2026]
    assert frame.to_series().dtype == pl.Int32


def test_the_deflator_averages_q4_of_the_year_before_and_q1_to_q3():
    quarters = [date(2024, 7, 1), date(2024, 10, 1), date(2025, 1, 1)]
    quarters += [date(2025, 4, 1), date(2025, 7, 1)]
    deflators = fiscal_year_deflator(
        _gdpdef(dict(zip(quarters, [9, 1, 2, 3, 4], strict=True)))
    )
    fy2025 = deflators.filter(pl.col("fiscal_year") == 2025).row(0, named=True)
    assert fy2025["quarters"] == 4
    assert fy2025["deflator"] == pytest.approx(2.5)
    fy2024 = deflators.filter(pl.col("fiscal_year") == 2024).row(0, named=True)
    assert fy2024["quarters"] == 1


def test_a_year_missing_a_quarter_has_no_deflator():
    quarters = [date(2025, 10, 1), date(2026, 1, 1), date(2026, 4, 1)]
    deflators = fiscal_year_deflator(_gdpdef(dict.fromkeys(quarters, 1.0)))
    fy2026 = deflators.filter(pl.col("fiscal_year") == 2026).row(0, named=True)
    assert fy2026["quarters"] == 3
    assert fy2026["deflator"] is None


def _keyed(rows: list[tuple[int, str, int]]) -> pl.DataFrame:
    return pl.DataFrame(
        [
            {
                "fiscal_year": year,
                "series": series,
                "value": value,
                "unit": "thousands of dollars",
                "concept": "nominal",
                "reference_date": None,
                "source_file": "",
                "source_locator": "",
                "note": "",
                "owner_ruling": "",
            }
            for year, series, value in rows
        ],
        schema=FUNDING_SCHEMA,
    )


def test_real_budget_authority_subtracts_one_time_and_rebases_to_fy2025():
    table = _keyed(
        [
            (2020, "budget_authority_total", 700),
            (2020, "budget_authority_one_time", 100),
            (2025, "budget_authority_total", 900),
            (2025, "budget_authority_one_time", 50),
            (2026, "budget_authority_total", 950),
            (2026, "budget_authority_one_time", 0),
        ]
    )
    deflators = pl.DataFrame(
        {"fiscal_year": [2020, 2025, 2026], "deflator": [2.0, 4.0, None]},
        schema={"fiscal_year": pl.Int32, "deflator": pl.Float64},
    )
    real = real_budget_authority(table, deflators)
    by_year = {row["fiscal_year"]: row for row in real.iter_rows(named=True)}
    assert by_year[2020]["real_budget_authority"] == pytest.approx(1200.0)
    assert by_year[2025]["real_budget_authority"] == pytest.approx(850.0)
    assert by_year[2026]["budget_authority_total"] == 950
    assert by_year[2026]["real_budget_authority"] is None
    assert real.schema["real_budget_authority"] == pl.Float64


def test_real_budget_authority_needs_the_fy2025_deflator():
    table = _keyed([(2025, "budget_authority_total", 900)])
    table = pl.concat([table, _keyed([(2025, "budget_authority_one_time", 0)])])
    deflators = pl.DataFrame(
        {"fiscal_year": [2025], "deflator": [None]},
        schema={"fiscal_year": pl.Int32, "deflator": pl.Float64},
    )
    with pytest.raises(ValueError, match="2025"):
        real_budget_authority(table, deflators)


def test_the_deflator_is_the_mean_not_a_middle_value():
    quarters = [date(2024, 10, 1), date(2025, 1, 1), date(2025, 4, 1), date(2025, 7, 1)]
    deflators = fiscal_year_deflator(
        _gdpdef(dict(zip(quarters, [1.0, 2.0, 3.0, 10.0], strict=True)))
    )
    assert deflators.row(0, named=True)["deflator"] == pytest.approx(4.0)


def test_a_year_without_a_deflator_row_keeps_its_total():
    table = _keyed(
        [
            (2008, "budget_authority_total", 500),
            (2008, "budget_authority_one_time", 0),
            (2025, "budget_authority_total", 900),
            (2025, "budget_authority_one_time", 0),
        ]
    )
    deflators = pl.DataFrame(
        {"fiscal_year": [2025], "deflator": [4.0]},
        schema={"fiscal_year": pl.Int32, "deflator": pl.Float64},
    )
    real = real_budget_authority(table, deflators)
    assert real["fiscal_year"].to_list() == [2008, 2025]
    assert real["real_budget_authority"].to_list() == [None, 900.0]


# Task 7: samples, fits and tables, on synthetic frames.

STATUSES = ("NSA", "SA")
TRANSITIONS_ = ("F_S", "F_T")


def _month(year: int, month: int) -> date:
    return date(year, month, 1)


def _fy_months(fy: int) -> list[date]:
    return [_month(fy - 1, m) for m in (10, 11, 12)] + [
        _month(fy, m) for m in range(1, 10)
    ]


def _revisions(
    rows: list[tuple[date, float]],
    *,
    lapse: frozenset[date] = frozenset(),
    pandemic: frozenset[date] = frozenset(),
    skip: frozenset[tuple[date, str]] = frozenset(),
) -> pl.DataFrame:
    """Rows in `absolute_revisions`'s layout, one value for every status and transition."""
    return pl.DataFrame(
        [
            {
                "reference_month": month,
                "seasonal_status": status,
                "transition": transition,
                "absolute_revision": value,
                "collection_days": 15,
                "lapse_delayed": month in lapse,
                "period": "pandemic" if month in pandemic else "main",
                "five_week": five_week_interval(month),
            }
            for month, value in rows
            for status in STATUSES
            for transition in TRANSITIONS_
            if (month, transition) not in skip
        ]
    )


def _days(months: list[date]) -> pl.DataFrame:
    return pl.DataFrame(
        {
            "reference_month": months,
            "release_date": [
                date(m.year + (m.month == 12), m.month % 12 + 1, 7) for m in months
            ],
        }
    )


def _sample(rows, **kwargs) -> pl.DataFrame:
    revisions = _revisions(rows, **kwargs)
    return revision_sample(revisions, _days(sorted({month for month, _ in rows})))


def _covariates(values: dict[int, float]) -> pl.DataFrame:
    return pl.DataFrame(
        {
            "fiscal_year": list(values),
            "log_real_budget": list(values.values()),
            "fte_hundreds": list(values.values()),
        },
        schema={
            "fiscal_year": pl.Int32,
            "log_real_budget": pl.Float64,
            "fte_hundreds": pl.Float64,
        },
    )


COVARIATE = {2010: 1.0, 2011: 4.0, 2012: 2.0, 2013: 7.0}


def _exact_rows(trend: float = 0.0, shift: dict[int, float] | None = None):
    shift = shift or {}
    return [
        (
            month,
            3 * value
            + 0.5 * month.month
            + 5 * five_week_interval(month)
            + trend * fy
            + shift.get(fy, 0.0),
        )
        for fy, value in COVARIATE.items()
        for month in _fy_months(fy)
    ]


def _noisy_rows() -> list[tuple[date, float]]:
    """The exact outcome plus noise that no month or year effect absorbs."""
    return [
        (month, value + ((month.year * 13 + month.month * 7) % 11) / 4)
        for month, value in _exact_rows()
    ]


def test_revision_sample_labels_each_month():
    months = [_month(2008, 9), _month(2008, 10), _month(2013, 9), _month(2020, 5)]
    months += [_month(2025, 12), _month(2026, 1)]
    sample = _sample(
        [(month, 1.0) for month in months],
        lapse=frozenset({_month(2013, 9), _month(2026, 1)}),
        pandemic=frozenset({_month(2020, 5)}),
    )
    labels = dict(
        sample.filter(pl.col("seasonal_status") == "NSA", pl.col("transition") == "F_S")
        .select("reference_month", "sample")
        .iter_rows()
    )
    assert labels == {
        _month(2008, 10): "main",
        _month(2013, 9): "lapse",
        _month(2020, 5): "pandemic",
        _month(2025, 12): "fy2026",
        _month(2026, 1): "lapse",
    }
    assert (
        sample.filter(pl.col("reference_month") == _month(2008, 10))[
            "fiscal_year"
        ].to_list()
        == [2009] * 4
    )
    assert sample["release_date"].null_count() == 0


def _fit(fits: pl.DataFrame, covariate: str, form: str) -> dict:
    return fits.filter(
        pl.col("seasonal_status") == "NSA",
        pl.col("transition") == "F_S",
        pl.col("covariate") == covariate,
        pl.col("form") == form,
    ).row(0, named=True)


# An exact fit leaves no residual, so its CR1 variance can round below zero.
@pytest.mark.filterwarnings("ignore:invalid value encountered in sqrt:RuntimeWarning")
def test_fits_recover_an_exact_slope():
    fits = funding_fits(_sample(_exact_rows()), _covariates(COVARIATE))
    assert fits.height == 16
    for covariate in COVARIATES:
        for form in FORMS:
            fit = _fit(fits, covariate, form)
            assert fit["coefficient"] == pytest.approx(3)
            assert (fit["n"], fit["clusters"]) == (48, 4)
    trended = funding_fits(_sample(_exact_rows(trend=2.0)), _covariates(COVARIATE))
    assert _fit(trended, "budget", "trend")["coefficient"] == pytest.approx(3)


def test_contrasts_and_their_intervals():
    noisy = _noisy_rows()
    fits = funding_fits(_sample(noisy), _covariates(COVARIATE))
    budget = _fit(fits, "budget", "no_trend")
    fte = _fit(fits, "fte", "no_trend")
    assert budget["contrast"] == pytest.approx(budget["coefficient"] * math.log(0.9))
    assert fte["contrast"] == pytest.approx(-fte["coefficient"])
    for fit, factor in ((budget, abs(math.log(0.9))), (fte, 1.0)):
        assert fit["se"] > 0
        assert fit["contrast_se"] == pytest.approx(factor * fit["se"])
        half = stats.t.ppf(0.975, fit["clusters"] - 1) * fit["contrast_se"]
        assert fit["contrast_low"] == pytest.approx(fit["contrast"] - half)
        assert fit["contrast_high"] == pytest.approx(fit["contrast"] + half)


def test_only_main_rows_enter_the_fits():
    noisy = _noisy_rows()
    plain = funding_fits(_sample(noisy), _covariates(COVARIATE))
    sample = pl.concat(
        [
            _sample(noisy),
            _sample(
                [
                    (_month(2025, 12), 999.0),
                    (_month(2020, 5), 999.0),
                    (_month(2013, 9), 999.0),
                ],
                lapse=frozenset({_month(2013, 9)}),
                pandemic=frozenset({_month(2020, 5)}),
            ),
        ]
    )
    covariates = _covariates(COVARIATE | {2014: 1.5, 2020: 2.5, 2026: 3.5})
    assert funding_fits(sample, covariates).equals(plain)


# An exact fit leaves no residual, so its CR1 variance can round below zero.
@pytest.mark.filterwarnings("ignore:invalid value encountered in sqrt:RuntimeWarning")
def test_leave_one_year_out_names_the_year_that_moves_the_contrast_most():
    values = COVARIATE | {2014: 3.0, 2015: 5.0}
    rows = [
        (month, 3 * value + 0.5 * month.month + (40.0 if fy == 2013 else 0.0))
        for fy, value in values.items()
        for month in _fy_months(fy)
    ]
    loo = leave_one_year_out(_sample(rows), _covariates(values))
    assert loo.height == 16
    row = loo.filter(
        pl.col("seasonal_status") == "NSA",
        pl.col("transition") == "F_S",
        pl.col("covariate") == "fte",
        pl.col("form") == "no_trend",
    ).row(0, named=True)
    assert row["influential_year"] == 2013
    assert row["min_contrast"] <= row["max_contrast"]
    assert row["influential_contrast"] == pytest.approx(-3)
    assert set(loo["refit_clusters"]) == {5}


def test_ruled_out_spans_both_intervals():
    fits = pl.DataFrame(
        {
            "seasonal_status": ["NSA", "NSA"],
            "transition": ["F_S", "F_S"],
            "covariate": ["budget", "budget"],
            "form": ["no_trend", "trend"],
            "contrast_low": [-3.0, -1.0],
            "contrast_high": [1.0, 4.0],
        }
    )
    row = ruled_out(fits).row(0, named=True)
    assert (row["low"], row["high"]) == (-3.0, 4.0)


def _full_covariates() -> pl.DataFrame:
    rows = [
        (year, "budget_authority_total", 600_000 + year) for year in range(2009, 2027)
    ]
    rows += [(year, "budget_authority_one_time", 0) for year in range(2009, 2027)]
    rows += [(year, "fte_actual", 2000 + year) for year in range(2009, 2026)]
    rows += [(2026, "fte_plan", 1773)]
    table = _keyed(rows)
    quarters = [date(2008, 10, 1)]
    while quarters[-1] < date(2026, 4, 1):
        q = quarters[-1]
        quarters.append(date(q.year + (q.month == 10), (q.month + 2) % 12 + 1, 1))
    gdpdef = _gdpdef({q: 100.0 for q in quarters})
    return covariates(table, fiscal_year_deflator(gdpdef))


def test_fy2026_takes_the_plan_and_is_marked():
    frame = _full_covariates()
    assert frame["fiscal_year"].to_list() == list(range(2009, 2027))
    plan = frame.filter(pl.col("fte_is_plan"))
    assert plan["fiscal_year"].to_list() == [2026]
    assert plan["fte"].to_list() == [1773]
    assert frame.filter(pl.col("fiscal_year") == 2025)["fte"].to_list() == [4025]
    fy2026 = frame.filter(pl.col("fiscal_year") == 2026).row(0, named=True)
    assert fy2026["deflator_quarters"] == 3
    assert fy2026["real_budget_authority"] is None
    fy2025 = frame.filter(pl.col("fiscal_year") == 2025).row(0, named=True)
    assert fy2025["log_real_budget"] == pytest.approx(math.log(602_025))
    assert fy2025["fte_hundreds"] == pytest.approx(40.25)
    assert frame["opm_headcount"].null_count() == 18


def test_a_year_without_months_keeps_its_row():
    rows = [(month, 1.0) for fy in (2020, 2022) for month in _fy_months(fy)]
    table = fiscal_year_table(_sample(rows), _full_covariates())
    assert table.height == 18
    fy2021 = table.filter(pl.col("fiscal_year") == 2021).row(0, named=True)
    assert (fy2021["n_f_s"], fy2021["n_f_t"]) == (0, 0)
    assert all(fy2021[column] is None for column in REVISION_COLUMNS)
    fy2022 = table.filter(pl.col("fiscal_year") == 2022).row(0, named=True)
    assert (fy2022["n_f_s"], fy2022["NSA_F_S"]) == (12, 1.0)


def test_fiscal_year_table_refuses_unequal_nsa_and_sa_counts():
    sample = _sample([(month, 1.0) for month in _fy_months(2022)])
    sample = sample.filter(
        ~(
            (pl.col("seasonal_status") == "SA")
            & (pl.col("reference_month") == _month(2022, 3))
        )
    )
    with pytest.raises(ValueError, match="2022"):
        fiscal_year_table(sample, _full_covariates())


def test_pandemic_table_counts_months_by_fiscal_year():
    rows = [(_month(2020, 5), 2.0), (_month(2020, 6), 4.0), (_month(2020, 11), 6.0)]
    sample = _sample(rows, pandemic=frozenset(month for month, _ in rows))
    table = pandemic_table(sample)
    assert table["fiscal_year"].to_list() == [2020, 2021]
    assert table["months"].to_list() == [2, 1]
    assert table["NSA_F_S"].to_list() == [3.0, 6.0]


def test_lapse_table_keeps_missing_revisions_null():
    month = _month(2025, 11)
    sample = _sample(
        [(month, 2.0)], lapse=frozenset({month}), skip=frozenset({(month, "F_T")})
    )
    [row] = lapse_table(sample).rows(named=True)
    assert row["reference_month"] == month
    assert row["fiscal_year"] == 2026
    assert row["release_date"] == date(2025, 12, 7)
    assert (row["NSA_F_S"], row["SA_F_S"]) == (2.0, 2.0)
    assert row["NSA_F_T"] is None
    assert row["SA_F_T"] is None


def test_errors_cluster_by_fiscal_year():
    sample = _sample(_noisy_rows())
    fit = _fit(funding_fits(sample, _covariates(COVARIATE)), "fte", "no_trend")
    rows = sample.filter(
        pl.col("seasonal_status") == "NSA", pl.col("transition") == "F_S"
    ).sort("reference_month")
    month = rows["reference_month"].dt.month().to_numpy()
    years = rows["fiscal_year"].to_numpy()
    x = np.column_stack(
        [
            np.ones(rows.height),
            [COVARIATE[y] for y in years],
            rows["five_week"].to_numpy(),
            *(month == later for later in range(2, 13)),
        ]
    ).astype(float)
    y = rows["absolute_revision"].to_numpy()
    bread = np.linalg.inv(x.T @ x)
    residuals = y - x @ (bread @ x.T @ y)
    scores = np.stack(
        [x[years == g].T @ residuals[years == g] for g in np.unique(years)]
    )
    n, k = x.shape
    factor = 4 / 3 * (n - 1) / (n - k)
    se = np.sqrt(np.diag(factor * bread @ (scores.T @ scores) @ bread))[1]
    assert fit["se"] == pytest.approx(se)


# The report command (Task 8). It reads the built panel and the committed O11 sources.

BLOCKS = (
    "o11-by-year",
    "o11-sources",
    "o11-fits",
    "o11-leave-one-out",
    "o11-pandemic",
    "o11-lapse",
)


def _findings(tmp_path) -> str:
    text = "Intro text.\n\n" + "".join(
        f"<!-- BEGIN GENERATED {name} -->\nold\n<!-- END GENERATED {name} -->\n\nBetween {name}.\n\n"
        for name in BLOCKS
    )
    (tmp_path / "findings.md").write_text(text, encoding="utf-8")
    return text


def _built_panel(tmp_path, monkeypatch) -> None:
    panel = tmp_path / "panel"
    panel.mkdir()
    vintage_data.table_changes().write_parquet(panel / "panel.parquet")
    vintage_data.collection_days().write_parquet(panel / "collection_days.parquet")
    monkeypatch.setattr(report_script, "PANEL_DIR", panel)
    monkeypatch.setattr(report_script, "FINDINGS", tmp_path / "findings.md")


@cache
def _real_frames():
    days = vintage_data.collection_days()
    sample = revision_sample(
        absolute_revisions(vintage_data.table_changes(), days), days
    )
    keyed = read_funding_table()
    covs = covariates(keyed, fiscal_year_deflator(read_gdpdef()[1]))
    return sample, keyed, covs


def _row(block: str, year: int) -> str:
    return next(line for line in block.splitlines() if line.startswith(f"| {year} |"))


def test_report_refuses_without_a_built_panel(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(report_script, "PANEL_DIR", tmp_path)
    assert report_script.main(["report"]) == 1
    assert "scripts/vintage_sources.py build" in capsys.readouterr().err


def test_report_fills_every_generated_block(tmp_path, monkeypatch, capsys):
    before = _findings(tmp_path)
    _built_panel(tmp_path, monkeypatch)
    assert report_script.main(["report"]) == 0
    document = (tmp_path / "findings.md").read_text(encoding="utf-8")
    sample, keyed, covs = _real_frames()
    expected = {
        "o11-by-year": report_script.render_by_year(fiscal_year_table(sample, covs)),
        "o11-sources": report_script.render_sources(keyed),
        "o11-fits": report_script.render_fits(funding_fits(sample, covs)),
        "o11-leave-one-out": report_script.render_leave_one_out(
            leave_one_year_out(sample, covs)
        ),
        "o11-pandemic": report_script.render_pandemic(pandemic_table(sample)),
        "o11-lapse": report_script.render_lapse(lapse_table(sample)),
    }
    for name in BLOCKS:
        assert generated_block(document, name) == f"\n{expected[name]}\n\n"
        document = replace_generated(document, name, generated_block(before, name))
    assert document == before
    assert capsys.readouterr().out.startswith("report: ")


def test_by_year_rows_for_fy2021_and_fy2026():
    sample, _, covs = _real_frames()
    block = report_script.render_by_year(fiscal_year_table(sample, covs))
    assert _row(block, 2021).startswith("| 2021 | 0 | 0 | – | – | – | – |")
    fy2026 = _row(block, 2026)
    assert fy2026.startswith("| 2026 | 7 | 6 |")
    assert "1,773 (plan)" in fy2026


def test_without_opm_the_column_shows_a_dash():
    sample, keyed, _ = _real_frames()
    assert "opm_headcount" not in set(keyed["series"])
    covs = covariates(keyed, fiscal_year_deflator(read_gdpdef()[1]))
    block = report_script.render_by_year(fiscal_year_table(sample, covs))
    rows = [line for line in block.splitlines() if line[2:4] == "20"]
    assert len(rows) == 18
    assert all(row.endswith("| – |") for row in rows)


def test_a_year_without_a_deflator_is_marked():
    sample, _, covs = _real_frames()
    partial = covs.with_columns(
        real_budget_authority=pl.when(pl.col("fiscal_year") == 2026)
        .then(None)
        .otherwise(pl.col("real_budget_authority")),
        deflator_quarters=pl.when(pl.col("fiscal_year") == 2026)
        .then(3)
        .otherwise(pl.col("deflator_quarters")),
    )
    block = report_script.render_by_year(fiscal_year_table(sample, partial))
    assert "| – (3 quarters) |" in _row(block, 2026)
    assert "quarters" not in _row(block, 2025)


# Coefficient and CR1 standard error of each fit, from statsmodels 0.15.0's
# `OLS(...).fit(cov_type="cluster", cov_kwds={"groups": fiscal_year})` on the same design,
# run once outside the project (plan 17, Task 8 Step 7).
STATSMODELS_FITS = {
    ("NSA", "F_S", "budget", "no_trend"): (-11.36715472475878, 30.72788064127173),
    ("NSA", "F_S", "budget", "trend"): (3.5791252469913317, 180.54458370522903),
    ("NSA", "F_S", "fte", "no_trend"): (0.6605082501303778, 1.5301995592295203),
    ("NSA", "F_S", "fte", "trend"): (3.342035466749208, 2.4389978275647053),
    ("NSA", "F_T", "budget", "no_trend"): (-33.94290714244338, 35.415534757501135),
    ("NSA", "F_T", "budget", "trend"): (-31.607407130560127, 156.5701140590976),
    ("NSA", "F_T", "fte", "no_trend"): (-0.8457831506963644, 1.7055671097395901),
    ("NSA", "F_T", "fte", "trend"): (1.3183540830043514, 2.1307364236014834),
    ("SA", "F_S", "budget", "no_trend"): (8.823236267740187, 34.12004070181837),
    ("SA", "F_S", "budget", "trend"): (82.07820483719607, 108.12030787843554),
    ("SA", "F_S", "fte", "no_trend"): (1.2262172169382033, 1.1813008785595642),
    ("SA", "F_S", "fte", "trend"): (3.3191287323329393, 2.038830683482464),
    ("SA", "F_T", "budget", "no_trend"): (22.33733408156899, 65.00884189837433),
    ("SA", "F_T", "budget", "trend"): (-39.78163159742306, 113.48365809824935),
    ("SA", "F_T", "fte", "no_trend"): (1.9971892432718794, 1.9341434258100825),
    ("SA", "F_T", "fte", "trend"): (2.764071310620912, 4.41311053171791),
}


def test_fits_match_an_independent_statsmodels_fit():
    sample, _, covs = _real_frames()
    fits = funding_fits(sample, covs)
    assert fits.height == len(STATSMODELS_FITS)
    for row in fits.iter_rows(named=True):
        key = tuple(row[name] for name in FIT_KEYS)
        coefficient, se = STATSMODELS_FITS[key]
        assert row["coefficient"] == pytest.approx(coefficient, abs=1e-6), key
        assert row["se"] == pytest.approx(se, abs=1e-6), key


def test_report_tables_hold_the_figures_the_findings_quote():
    sample, keyed, covs = _real_frames()
    by_year = report_script.render_by_year(fiscal_year_table(sample, covs))
    assert _row(by_year, 2009) == (
        "| 2009 | 12 | 12 | 47.7 | 51.3 | 37.2 | 74.8 | 597,182 | 0 | 863,128 | 2,210 | – |"
    )
    fits = report_script.render_fits(funding_fits(sample, covs))
    assert (
        "| NSA | F→S | 100 fewer FTE | 179 | 16 | -0.7 | 1.5 | -3.9 to 2.6 "
        "| -3.3 | 2.4 | -8.5 to 1.9 | -8.5 to 2.6 |"
    ) in fits.splitlines()
    refits = report_script.render_leave_one_out(leave_one_year_out(sample, covs))
    assert (
        "| NSA | F→S | Real budget −10% | Trend | -0.4 | -22.2 | 13.7 | FY2013 | -22.2 |"
    ) in refits.splitlines()
    pandemic = report_script.render_pandemic(pandemic_table(sample))
    assert _row(pandemic, 2020) == "| 2020 | 7 | 104.9 | 197.6 | 98.1 | 190.1 |"
    lapse = report_script.render_lapse(lapse_table(sample))
    assert "| 2013-09 | 2013 | 2013-10-22 | 14.0 | 2.0 | 15.0 | 27.0 |" in lapse
    sources = report_script.render_sources(keyed).splitlines()
    assert sources[1] == "|---|---|---:|---|---|---|"
    assert any(
        line.startswith("| 2009 | `budget_authority_total` | 597,182 | ")
        for line in sources
    )


def test_fits_refuse_forms_that_do_not_pair():
    sample, _, covs = _real_frames()
    fits = funding_fits(sample, covs)
    unequal = fits.with_columns(
        n=pl.when((pl.col("form") == "trend") & (pl.col("covariate") == "fte"))
        .then(pl.col("n") - 1)
        .otherwise(pl.col("n"))
    )
    with pytest.raises(ValueError, match="forms do not pair"):
        report_script.render_fits(unequal)
