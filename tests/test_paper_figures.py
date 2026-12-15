import json
import math
import shutil
import statistics
from dataclasses import replace
from functools import cache
from pathlib import Path

import numpy as np
import polars as pl
import pytest
from paper_data import paper_inputs

from ces_revisions import birth_death_benchmark as bd
from ces_revisions import funding_staffing as stage4
from ces_revisions import funding_staffing_long as stage11
from ces_revisions import sample_coverage as sc
from ces_revisions.annual.funding_tables import read_funding_table, read_gdpdef
from ces_revisions.annual.funding_tables_long import read_long_table, read_ophnfb
from ces_revisions.collection_window import (
    CONFIDENCE,
    CONTRAST_DAYS,
    absolute_revisions,
    days_regression,
)
from ces_revisions.first_closing import (
    MAIN,
    RATE_CONTRAST_POINTS,
    WINDOW_CONTRAST_DAYS,
    month_sample,
    rate_regression,
    revision_regression,
    revision_sample,
    window_regressions,
)
from ces_revisions.paper.figures import (
    PaperInputs,
    _excluding_zero,
    _fit_sample,
    birth_death_figures,
    collection_chain_figures,
    funding_figures,
    input_paths,
    load_inputs,
    news_share_figures,
    o1_figures,
    review_figures,
    sample_coverage_figures,
    scale_model_figures,
    seasonal_share_figures,
)
from ces_revisions.paper.render import render_entry
from ces_revisions.seasonal_share import seasonal_shares

ROOT = Path(__file__).resolve().parents[1]
SCALE_DIR = ROOT / "docs" / "runs" / "stage-1-scale-model"


def committed_inputs_without_panels() -> PaperInputs:
    empty = pl.DataFrame()
    return PaperInputs(
        panel=empty,
        collection_days=empty,
        collection_rates=empty,
        stage_changes=empty,
        accounting_decomposition=empty,
        birth_death=empty,
        benchmarks=empty,
        sample_panel=empty,
        annual_raw_dir=ROOT / "data" / "annual" / "raw",
        news_shares=json.loads(
            (ROOT / "docs" / "runs" / "stage-6" / "news-shares.json").read_text()
        ),
        scale_model_dir=SCALE_DIR,
        review_text=(ROOT / "docs" / "ces-revisions-review.md").read_text(),
    )


def matching(contrasts, status, transition):
    return next(
        c for c in contrasts if c.series == f"{status} {transition.replace('_', '→')}"
    )


def entry_interval(figures, prefix):
    names = [
        n
        for n, e in figures.entries.items()
        if n.startswith(prefix) and n.endswith("-interval") and e["kind"] == "interval"
    ]
    assert len(names) == 1, names
    entry = figures.entries[names[0]]
    return entry["low"], entry["high"]


def test_scale_model_matches_the_committed_report():
    figures = scale_model_figures(committed_inputs_without_panels())
    nsa_fs = next(c for c in figures.contrasts if c.series == "NSA F→S")
    assert nsa_fs.unit == "ratio" and nsa_fs.mean_abs is None
    assert nsa_fs.low == pytest.approx(math.exp(7 * -0.10671667407961806))  # ≈ 0.47
    assert nsa_fs.high == pytest.approx(math.exp(7 * 0.04616405663154868))  # ≈ 1.38
    point = next(
        e for n, e in figures.entries.items() if n.startswith("o1-scale-nsa-f-s-point")
    )
    assert point["value"] == pytest.approx(0.8363266069674269)


def test_scale_model_refuses_a_failed_sensitivity(tmp_path):
    shutil.copytree(SCALE_DIR, tmp_path, dirs_exist_ok=True)
    sensitivity = json.loads((tmp_path / "sensitivity.json").read_text())
    sensitivity["SA:F_T"]["passed"] = False
    (tmp_path / "sensitivity.json").write_text(json.dumps(sensitivity))
    with pytest.raises(ValueError, match="SA"):
        scale_model_figures(
            replace(committed_inputs_without_panels(), scale_model_dir=tmp_path)
        )


@pytest.mark.slow
def test_o1_matches_days_regression():
    inputs = paper_inputs()
    revisions = absolute_revisions(inputs.panel, inputs.collection_days)
    fits = days_regression(revisions, interval_control=True)
    figures = o1_figures(inputs)
    for row in fits.iter_rows(named=True):
        contrast = matching(
            figures.contrasts, row["seasonal_status"], row["transition"]
        )
        assert (contrast.low, contrast.high) == (
            row["contrast_low"],
            row["contrast_high"],
        )
        assert contrast.mean_n == contrast.fit_n == row["n"]
        assert contrast.mean_clusters == contrast.fit_clusters == row["clusters"]


def test_scale_model_has_four_rows_and_the_kept_prior_figures():
    figures = scale_model_figures(committed_inputs_without_panels())
    assert [c.series for c in figures.contrasts] == [
        "NSA F→S",
        "NSA F→T",
        "SA F→S",
        "SA F→T",
    ]
    assert {c.outcome for c in figures.contrasts} == {"O1 scale model"}
    assert {c.sample for c in figures.contrasts} == {"2003 on"}
    entry = figures.entries["o1-scale-nsa-f-s-interval"]
    assert entry["kind"] == "interval"
    assert entry["level"] == 0.95
    assert entry["low"] == pytest.approx(math.exp(7 * -0.10671667407961806))
    assert entry["high"] == pytest.approx(math.exp(7 * 0.04616405663154868))


def test_scale_model_uses_the_series_own_interval():
    # SA F→T differs from NSA F→S: each series reads its own fit and summary.
    figures = scale_model_figures(committed_inputs_without_panels())
    fit = json.loads((SCALE_DIR / "sa-f_t" / "fit-beta0.1.json").read_text())
    low, high = fit["estimates"]["beta"]["eti95"]
    sa_ft = next(c for c in figures.contrasts if c.series == "SA F→T")
    assert (sa_ft.low, sa_ft.high) == pytest.approx(
        (math.exp(7 * low), math.exp(7 * high))
    )
    summary = pl.read_csv(SCALE_DIR / "sa-f_t" / "summary.csv")
    mean = summary.filter(pl.col("") == "scale_ratio")["mean"][0]
    assert figures.entries["o1-scale-sa-f-t-point"]["value"] == pytest.approx(mean)


def write_tree(root: Path) -> None:
    """A toy root that holds every file `load_inputs` reads."""
    for relative in input_paths(ROOT):
        target = root / relative.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        if relative.suffix == ".parquet":
            pl.DataFrame({"a": [1]}).write_parquet(target)
        else:
            shutil.copy(relative, target)


def test_load_inputs_reads_every_listed_file(tmp_path):
    write_tree(tmp_path)
    inputs = load_inputs(tmp_path)
    assert inputs.panel.columns == ["a"]
    assert inputs.news_shares["interval_prob"] == 0.9
    assert inputs.scale_model_dir == tmp_path / "docs" / "runs" / "stage-1-scale-model"
    assert inputs.annual_raw_dir == tmp_path / "data" / "annual" / "raw"
    assert inputs.review_text.startswith("#")


def test_input_paths_lists_the_scale_model_files():
    names = {
        p.relative_to(SCALE_DIR).as_posix()
        for p in input_paths(ROOT)
        if SCALE_DIR in p.parents
    }
    assert "sensitivity.json" in names
    for series in ("nsa-f_s", "nsa-f_t", "sa-f_s", "sa-f_t"):
        assert f"{series}/summary.csv" in names
        assert f"{series}/fit-beta0.1.json" in names
    assert all(p.is_absolute() for p in input_paths(ROOT))


@pytest.mark.parametrize(
    ("missing", "command"),
    [
        ("data/panel/panel.parquet", "scripts/vintage_sources.py build"),
        ("data/annual/panel/sample_panel.parquet", "scripts/annual_sources.py build"),
    ],
)
def test_load_inputs_names_the_missing_file_and_build(tmp_path, missing, command):
    write_tree(tmp_path)
    (tmp_path / missing).unlink()
    with pytest.raises(FileNotFoundError) as error:
        load_inputs(tmp_path)
    assert missing in str(error.value)
    assert command in str(error.value)


@pytest.mark.slow
def test_o1_entries_carry_the_contrast_and_level():
    figures = o1_figures(paper_inputs())
    assert figures.entries["o1-contrast-days"] == {
        "kind": "count",
        "value": CONTRAST_DAYS,
    }
    assert figures.entries["o1-confidence"]["value"] == CONFIDENCE
    assert figures.entries["o1-confidence"]["kind"] == "percent"
    assert figures.entries["o1-confidence"]["scale"] == 100


@pytest.mark.slow
def test_o1_rows_use_main_period_means_and_both_intervals():
    inputs = paper_inputs()
    revisions = absolute_revisions(inputs.panel, inputs.collection_days)
    plain = days_regression(revisions)
    figures = o1_figures(inputs)
    assert [c.series for c in figures.contrasts] == [
        "NSA F→S",
        "NSA F→T",
        "SA F→S",
        "SA F→T",
    ]
    for row in plain.iter_rows(named=True):
        slug = f"{row['seasonal_status']}-{row['transition']}".lower().replace("_", "-")
        no_control = figures.entries[f"o1-{slug}-interval-no-control"]
        assert no_control["kind"] == "interval"
        assert no_control["level"] == CONFIDENCE
        assert (no_control["low"], no_control["high"]) == (
            row["contrast_low"],
            row["contrast_high"],
        )
        main = revisions.filter(
            (pl.col("period") == "main")
            & (pl.col("seasonal_status") == row["seasonal_status"])
            & (pl.col("transition") == row["transition"])
        )
        contrast = matching(
            figures.contrasts, row["seasonal_status"], row["transition"]
        )
        assert contrast.outcome == "O1" and contrast.unit == "thousands"
        assert contrast.mean_abs == pytest.approx(main["absolute_revision"].mean())
        assert contrast.mean_n == main.height
        assert figures.entries[f"o1-{slug}-mean"]["value"] == pytest.approx(
            main["absolute_revision"].mean()
        )
        assert figures.entries[f"o1-{slug}-n"]["value"] == row["n"]
        assert figures.entries[f"o1-{slug}-clusters"]["value"] == row["clusters"]


@pytest.mark.slow
def test_collection_chain_matches_first_closing():
    inputs = paper_inputs()
    months = month_sample(inputs.collection_days, inputs.collection_rates)
    revisions = revision_sample(
        absolute_revisions(inputs.panel, inputs.collection_days), months
    )
    figures = collection_chain_figures(inputs)
    rate = rate_regression(months).row(0, named=True)
    assert entry_interval(figures, "o3a") == (
        rate["contrast_low"],
        rate["contrast_high"],
    )
    for outcome, fits in (
        ("O3b", revision_regression(revisions)),
        (
            "O4",
            window_regressions(revisions).filter(
                pl.col("window") == "first_closing_days"
            ),
        ),
    ):
        for row in fits.iter_rows(named=True):
            c = matching(
                [c for c in figures.contrasts if c.outcome == outcome],
                row["seasonal_status"],
                row["transition"],
            )
            assert (c.low, c.high) == (row["contrast_low"], row["contrast_high"])
            assert c.mean_n == c.fit_n == row["n"]
            assert c.mean_clusters == c.fit_clusters == row["clusters"]


@pytest.mark.slow
def test_collection_chain_shape_denominators_and_entries():
    inputs = paper_inputs()
    months = month_sample(inputs.collection_days, inputs.collection_rates)
    revisions = revision_sample(
        absolute_revisions(inputs.panel, inputs.collection_days), months
    )
    figures = collection_chain_figures(inputs)
    assert [c.outcome for c in figures.contrasts] == ["O3b"] * 4 + ["O4"] * 4
    assert {c.unit for c in figures.contrasts} == {"thousands"}
    assert {c.driver for c in figures.contrasts} == {
        "First-closing collection rate",
        "Window to first closing",
    }
    assert figures.entries["o3b-contrast-points"]["value"] == RATE_CONTRAST_POINTS
    assert figures.entries["o4-contrast-days"]["value"] == WINDOW_CONTRAST_DAYS
    assert figures.entries["o3a-contrast-days"]["value"] == WINDOW_CONTRAST_DAYS
    for c in figures.contrasts:
        status, stage = c.series.split(" ")[0], c.series.split(" ")[1].replace("→", "_")
        rows = revisions.filter(
            (pl.col("period") == MAIN)
            & (pl.col("seasonal_status") == status)
            & (pl.col("transition") == stage)
        )
        assert c.mean_abs == rows["absolute_revision"].mean()
        assert c.mean_n == rows.height
        assert (
            str(RATE_CONTRAST_POINTS if c.outcome == "O3b" else WINDOW_CONTRAST_DAYS)
            in c.contrast
        )
    main = months.filter(pl.col("period") == MAIN)
    rate = rate_regression(months).row(0, named=True)
    assert figures.entries["o3a-c1-mean"]["value"] == main["c1"].mean()
    assert figures.entries["o3a-base-days"]["value"] == 8
    assert figures.entries["o3a-top-days"]["value"] == 15
    assert figures.entries["o3a-n"]["value"] == rate["n"]
    assert figures.entries["o3a-clusters"]["value"] == rate["clusters"]
    assert figures.entries["o3a-slope"]["value"] == rate["coefficient"]
    assert figures.entries["o3a-slope-se"]["value"] == rate["se"]
    fits = window_regressions(revisions)
    for row in fits.iter_rows(named=True):
        slug = f"{row['seasonal_status']}-{row['transition']}".lower().replace("_", "-")
        key = "w" if row["window"] == "first_closing_days" else "d"
        entry = figures.entries[f"o4-{slug}-{key}-interval"]
        assert (entry["low"], entry["high"]) == (
            row["contrast_low"],
            row["contrast_high"],
        )


def test_news_shares_are_90_percent_intervals():
    figures = news_share_figures(committed_inputs_without_panels())
    share_s = figures.entries["o5-share-s-interval"]
    assert share_s["level"] == 0.9
    assert (share_s["low"], share_s["high"]) == (0.553243842310219, 0.852585811794601)
    assert figures.entries["o5-share-s-median"]["value"] == 0.7231535087430649
    assert figures.contrasts == []


def test_news_share_entries_are_the_stage_numbers_and_level():
    inputs = committed_inputs_without_panels()
    figures = news_share_figures(inputs)
    assert set(figures.entries) == {
        "o5-level",
        "o5-share-s-median",
        "o5-share-s-interval",
        "o5-share-t-median",
        "o5-share-t-interval",
    }
    assert figures.entries["o5-level"] == {
        "kind": "percent",
        "value": 0.9,
        "digits": 0,
        "scale": 100,
    }
    assert figures.entries["o5-share-t-median"] == {
        "kind": "number",
        "value": 0.651994724542622,
        "digits": 3,
    }
    assert figures.entries["o5-share-t-interval"] == {
        "kind": "interval",
        "low": 0.30023056866686354,
        "high": 0.8466309962253954,
        "digits": 3,
        "level": 0.9,
    }
    assert figures.entries["o5-share-s-median"]["digits"] == 3
    assert figures.entries["o5-share-s-interval"]["digits"] == 3


def test_news_share_level_follows_the_file():
    inputs = committed_inputs_without_panels()
    changed = replace(inputs, news_shares={**inputs.news_shares, "interval_prob": 0.8})
    figures = news_share_figures(changed)
    assert figures.entries["o5-level"]["value"] == 0.8
    assert figures.entries["o5-share-s-interval"]["level"] == 0.8
    assert figures.entries["o5-share-t-interval"]["level"] == 0.8


@pytest.mark.slow
def test_seasonal_shares_match_the_stage_and_are_not_clipped():
    inputs = paper_inputs()
    shares = seasonal_shares(inputs.accounting_decomposition)
    figures = seasonal_share_figures(inputs)
    below = sum(
        e["value"]
        for n, e in figures.entries.items()
        if n.startswith("o9-share-adjustment-below-0")
    )
    assert below == (shares["share_adjustment"] < 0).sum()
    assert figures.entries["o9-rows"]["value"] == shares.height
    assert figures.contrasts == []


@pytest.mark.slow
def test_seasonal_share_entries_match_hand_computed_values():
    inputs = paper_inputs()
    figures = seasonal_share_figures(inputs)
    rows = [
        {
            **row,
            "ratio": row["var_adjustment_change"] / row["var_revision_sa"],
            "adjustment": (
                row["var_adjustment_change"] - row["cov_revision_nsa_adjustment_change"]
            )
            / row["var_revision_sa"],
            "nsa": (row["var_revision_nsa"] - row["cov_revision_nsa_adjustment_change"])
            / row["var_revision_sa"],
        }
        for row in inputs.accounting_decomposition.iter_rows(named=True)
    ]
    expected = {"o9-rows": {"kind": "count", "value": len(rows)}}
    for label in ("ratio", "adjustment", "nsa"):
        values = [row[label] for row in rows]
        expected[f"o9-share-{label}-below-0"] = {
            "kind": "count",
            "value": sum(v < 0 for v in values),
        }
        expected[f"o9-share-{label}-above-1"] = {
            "kind": "count",
            "value": sum(v > 1 for v in values),
        }
    cells = {
        (row["transition"], row["regime"]) for row in rows if row["sector"] != "00"
    }
    assert len(cells) == 9
    for transition, regime in cells:
        values = [
            row["adjustment"]
            for row in rows
            if row["sector"] != "00"
            and (row["transition"], row["regime"]) == (transition, regime)
        ]
        assert len(values) == 11
        name = f"{transition}-{regime}".lower().replace("_", "-")
        expected[f"o9-share-adjustment-median-{name}"] = {
            "kind": "number",
            "value": statistics.median(values),
            "digits": 2,
        }
    assert set(figures.entries) == set(expected)
    for name, entry in expected.items():
        got = figures.entries[name]
        assert got["kind"] == entry["kind"], name
        assert got.get("digits") == entry.get("digits"), name
        assert got["value"] == pytest.approx(entry["value"], rel=1e-12, abs=1e-12), name
    # The counts are those of the stage's bounds table: sector 00 rows count, and none is clipped.
    assert figures.entries["o9-share-adjustment-below-0"]["value"] == 27
    assert figures.entries["o9-share-adjustment-above-1"]["value"] == 2
    assert figures.entries["o9-rows"]["value"] == 110
    # The pre-2003 regime has only the total-nonfarm rows, so it has no median.
    assert not [n for n in figures.entries if "pre-2003" in n]


def test_seasonal_share_counts_treat_exactly_0_and_1_as_inside():
    table = pl.DataFrame(
        {
            "source": ["cesvinall"] * 3,
            "sector": ["05", "10", "15"],
            "transition": ["F_S"] * 3,
            "regime": ["2003_2019"] * 3,
            "months": [10] * 3,
            "var_revision_sa": [4.0, 4.0, 4.0],
            "var_revision_nsa": [0.0, 4.0, 4.0],
            "var_adjustment_change": [4.0, 0.0, 0.0],
            "cov_revision_nsa_adjustment_change": [0.0, 0.0, 2.0],
            "variance_identity_gap": [0.0, 0.0, 0.0],
        }
    )
    inputs = replace(committed_inputs_without_panels(), accounting_decomposition=table)
    entries = seasonal_share_figures(inputs).entries
    # Adjustment shares are 1, 0 and -0.5; ratio shares 1, 0, 0; NSA shares 0, 1, 0.5.
    assert entries["o9-share-adjustment-below-0"]["value"] == 1
    assert entries["o9-share-adjustment-above-1"]["value"] == 0
    assert entries["o9-share-ratio-below-0"]["value"] == 0
    assert entries["o9-share-ratio-above-1"]["value"] == 0
    assert entries["o9-share-nsa-below-0"]["value"] == 0
    assert entries["o9-share-nsa-above-1"]["value"] == 0
    assert entries["o9-rows"]["value"] == 3
    assert entries["o9-share-adjustment-median-f-s-2003-2019"]["value"] == 0.0


ANNUAL_RAW = ROOT / "data" / "annual" / "raw"
FUNDING_FILES = (
    "manual/bls-funding-staffing.csv",
    "manual/bls-funding-staffing-1979.csv",
)


def test_input_paths_lists_the_funding_files():
    listed = {
        p.relative_to(ANNUAL_RAW).as_posix()
        for p in input_paths(ROOT)
        if ANNUAL_RAW in p.parents
    }
    assert listed == {
        *FUNDING_FILES,
        "alfred/gdpdef-2026-11-25.csv",
        "alfred/ophnfb-2026-12-14.csv",
    }
    assert all(p.is_file() for p in input_paths(ROOT))


@pytest.mark.parametrize(
    "missing",
    [
        *(f"data/annual/raw/{name}" for name in FUNDING_FILES),
        "data/annual/raw/alfred/gdpdef-2026-11-25.csv",
        "data/annual/raw/alfred/ophnfb-2026-12-14.csv",
    ],
)
def test_load_inputs_names_a_missing_funding_file(tmp_path, missing):
    write_tree(tmp_path)
    (tmp_path / missing).unlink()
    with pytest.raises(FileNotFoundError) as error:
        load_inputs(tmp_path)
    assert Path(missing).name.split(".")[0].split("-2026")[0] in str(error.value)


def recomputed_funding():
    """Both stages' samples and fits, called in the order of their `report` commands."""
    inputs = paper_inputs()
    days = inputs.collection_days
    revisions = absolute_revisions(inputs.panel, days)
    keyed = read_funding_table(ANNUAL_RAW)
    long = read_long_table(ANNUAL_RAW)
    _, gdpdef = read_gdpdef(ANNUAL_RAW)
    _, ophnfb = read_ophnfb(ANNUAL_RAW)
    o11_sample = stage4.revision_sample(revisions, days)
    o11_fits = stage4.funding_fits(
        o11_sample, stage4.covariates(keyed, stage4.fiscal_year_deflator(gdpdef))
    )
    levels = stage11.latest_levels(inputs.panel)
    o12_sample = stage11.revision_sample(revisions, days, levels)
    covs = stage11.covariates(long, keyed, gdpdef, ophnfb)
    o12_fits = stage11.fits(o12_sample, covs)
    bridge = stage11.bridge(o12_sample, covs, o11_fits)
    return o11_sample, o11_fits, o12_sample, o12_fits, bridge


@pytest.mark.slow
def test_funding_figures_match_both_stages():
    figures = funding_figures(paper_inputs())
    o11 = [c for c in figures.contrasts if c.outcome == "O11"]
    o12 = [c for c in figures.contrasts if c.outcome == "O12"]
    assert len(o11) == 8 and len(o12) == 16
    _, o11_fits, _, o12_fits, _ = recomputed_funding()
    for contrasts, fits, rule in (
        (o11, o11_fits, stage4.ruled_out),
        (o12, o12_fits, stage11.ruled_out),
    ):
        for row in rule(fits).iter_rows(named=True):
            driver = next(
                c
                for c in contrasts
                if c.series
                == f"{row['seasonal_status']} {row['transition'].replace('_', '→')}"
                and (c.low, c.high) == (row["low"], row["high"])
            )
            assert driver
    for c in o11 + o12:
        assert c.mean_n == c.fit_n and c.mean_clusters == c.fit_clusters
    expected_excluding_zero = o12_fits.filter(
        (pl.col("contrast_low") > 0) | (pl.col("contrast_high") < 0)
    ).height
    assert (
        figures.entries["o12-excluding-zero-count"]["value"] == expected_excluding_zero
    )


SERIES = [(s, t) for s in ("NSA", "SA") for t in ("F_S", "F_T")]


def series_rows(sample, status, stage):
    return sample.filter(
        (pl.col("seasonal_status") == status) & (pl.col("transition") == stage)
    )


@pytest.mark.slow
def test_funding_contrasts_use_each_fits_own_sample_and_unit():
    figures = funding_figures(paper_inputs())
    o11_sample, o11_fits, o12_sample, o12_fits, _ = recomputed_funding()
    o11 = [c for c in figures.contrasts if c.outcome == "O11"]
    o12 = [c for c in figures.contrasts if c.outcome == "O12"]
    assert [(c.series, c.driver) for c in o11] == [
        (f"{s} {t.replace('_', '→')}", d)
        for s, t in SERIES
        for d in ("Real budget authority", "Actual FTE")
    ]
    assert {c.unit for c in o11} == {"thousands"}
    assert {c.unit for c in o12} == {"percentage points"}
    assert {c.sample for c in o11} == {"FY2009–FY2025, main sample"}
    assert {c.sample for c in o12} == {"FY1979–FY2025, main sample"}
    for c in o11:
        status, stage = c.series.split(" ")[0], c.series.split(" ")[1].replace("→", "_")
        rows = series_rows(o11_sample, status, stage).filter(
            (pl.col("sample") == "main") & pl.col("fiscal_year").is_between(2009, 2025)
        )
        assert c.mean_abs == rows["absolute_revision"].mean()
        assert c.mean_n == rows.height
        assert c.mean_clusters == rows["fiscal_year"].n_unique()
        fit = series_rows(o11_fits, status, stage)
        assert set(fit["n"]) == {rows.height}
    for c in o12:
        status, stage = c.series.split(" ")[0], c.series.split(" ")[1].replace("→", "_")
        rows = series_rows(o12_sample, status, stage).filter(
            (pl.col("sample") == "main") & pl.col("fiscal_year").is_between(1979, 2025)
        )
        assert c.mean_abs == rows["revision_percent"].mean()
        assert c.mean_n == rows.height
        assert c.mean_clusters == rows["fiscal_year"].n_unique()
        fit = series_rows(o12_fits, status, stage)
        assert set(fit["n"]) == {rows.height}
    assert {c.driver for c in o12} == {
        "Real budget authority",
        "Real general-fund budget authority",
        "Actual direct FTE",
        "Productivity-adjusted FTE",
    }


@pytest.mark.slow
def test_funding_contrast_sizes_are_the_stage_factors():
    figures = funding_figures(paper_inputs())
    _, o11_fits, _, o12_fits, _ = recomputed_funding()
    assert render_entry(figures.entries["o11-budget-contrast-percent"]) == "10%"
    assert render_entry(figures.entries["o12-contrast-percent"]) == "10%"
    assert render_entry(figures.entries["o11-fte-contrast-count"]) == "100"
    texts = {
        (c.outcome, c.driver): c.contrast
        for c in figures.contrasts
        if c.series == "NSA F→S"
    }
    assert texts == {
        ("O11", "Real budget authority"): "10% less real budget authority",
        ("O11", "Actual FTE"): "100 fewer actual FTE",
        ("O12", "Real budget authority"): "10% less real budget authority",
        (
            "O12",
            "Real general-fund budget authority",
        ): "10% less real general-fund budget authority",
        ("O12", "Actual direct FTE"): "10% less actual direct FTE",
        ("O12", "Productivity-adjusted FTE"): "10% less productivity-adjusted FTE",
    }
    # The factors behind the sizes: log(0.9) on budget, 100 FTE per unit of Stage 4's FTE.
    for row in o11_fits.iter_rows(named=True):
        factor = math.log(0.9) if row["covariate"] == "budget" else -1.0
        assert row["contrast"] == pytest.approx(factor * row["coefficient"])
    for row in o12_fits.iter_rows(named=True):
        assert row["contrast"] == pytest.approx(math.log(0.9) * row["coefficient"])


@pytest.mark.slow
def test_funding_entries_match_the_recomputed_fits():
    figures = funding_figures(paper_inputs())
    _, o11_fits, _, o12_fits, bridge = recomputed_funding()
    entries = figures.entries
    assert entries["o11-fit-count"]["value"] == o11_fits.height == 16
    assert entries["o12-fit-count"]["value"] == o12_fits.height == 32
    assert entries["o12-bridge-count"]["value"] == bridge.height == 16
    assert render_entry(entries["o12-first-year"]) == "FY1979"
    assert render_entry(entries["o12-last-year"]) == "FY2025"
    assert render_entry(entries["o12-bridge-first-year"]) == "FY2009"
    spans = {name: entry for name, entry in entries.items() if name.endswith("-span")}
    assert len(spans) == 8 + 16
    for outcome, fits, rule in (
        ("o11", o11_fits, stage4.ruled_out),
        ("o12", o12_fits, stage11.ruled_out),
    ):
        for row in rule(fits).iter_rows(named=True):
            series = f"{row['seasonal_status']}-{row['transition']}".lower()
            covariate = row["covariate"].replace("_", "-")
            entry = spans[f"{outcome}-{covariate}-{series.replace('_', '-')}-span"]
            assert entry == {
                "kind": "interval",
                "low": row["low"],
                "high": row["high"],
                "digits": 1 if outcome == "o11" else 3,
                "level": CONFIDENCE,
            }
    for name, fits in (("o11-fits", o11_fits), ("o12-fits", o12_fits)):
        table = entries[name]
        assert table["kind"] == "table" and len(table["rows"]) == fits.height
        for cells, row in zip(table["rows"], fits.iter_rows(named=True), strict=True):
            assert (
                cells[0]
                == f"{row['seasonal_status']} {row['transition'].replace('_', '→')}"
            )
            assert cells[2] == row["form"].replace("_", " ")
            assert cells[3]["value"] == row["n"]
            assert cells[4]["value"] == row["clusters"]
            assert cells[5]["value"] == row["contrast"]
            digits = 1 if name == "o11-fits" else 3
            assert cells[5]["digits"] == cells[6]["digits"] == digits
            assert (cells[6]["low"], cells[6]["high"]) == (
                row["contrast_low"],
                row["contrast_high"],
            )
    drivers = [r[1] for r in entries["o11-fits"]["rows"]]
    assert set(drivers) == {"Real budget authority", "Actual FTE"}
    assert len(entries["o12-bridge"]["rows"]) == bridge.height
    for cells, row in zip(
        entries["o12-bridge"]["rows"], bridge.iter_rows(named=True), strict=True
    ):
        assert (cells[3]["low"], cells[3]["high"]) == (
            row["contrast_low"],
            row["contrast_high"],
        )
        assert cells[3]["digits"] == 3 and cells[5]["digits"] == 1
        assert cells[1] == row["covariate"]
        assert cells[4] == row["o11_label"]
        assert (cells[5]["low"], cells[5]["high"]) == (
            row["o11_contrast_low"],
            row["o11_contrast_high"],
        )


@pytest.mark.slow
def test_funding_excluding_zero_count_is_over_all_32_fits():
    figures = funding_figures(paper_inputs())
    _, _, _, o12_fits, _ = recomputed_funding()
    count = sum(
        1
        for row in o12_fits.iter_rows(named=True)
        if row["contrast_low"] > 0 or row["contrast_high"] < 0
    )
    assert figures.entries["o12-excluding-zero-count"] == {
        "kind": "count",
        "value": count,
    }


def test_excluding_zero_counts_both_signs_and_not_the_edges():
    fits = pl.DataFrame(
        {
            "contrast_low": [0.1, -0.5, -0.2, 0.0, -0.3, -0.4],
            "contrast_high": [0.4, -0.1, 0.3, 0.2, 0.0, 0.0],
        }
    )
    # above zero, below zero, straddling, touching zero from above and from below
    assert _excluding_zero(fits) == 2


def test_fit_sample_refuses_forms_that_do_not_share_a_sample():
    fits = pl.DataFrame(
        {
            "seasonal_status": ["NSA"] * 3,
            "transition": ["F_S"] * 3,
            "covariate": ["budget", "budget", "fte"],
            "n": [10, 11, 99],
            "clusters": [3, 3, 7],
        }
    )
    keys = {"seasonal_status": "NSA", "transition": "F_S", "covariate": "fte"}
    assert _fit_sample(fits, keys) == (99, 7)
    with pytest.raises(ValueError, match="share one sample"):
        _fit_sample(fits, {**keys, "covariate": "budget"})


@pytest.mark.slow
def test_each_funding_driver_carries_its_own_covariates_span():
    figures = funding_figures(paper_inputs())
    _, o11_fits, _, o12_fits, _ = recomputed_funding()
    names = {
        "O11": {"budget": "Real budget authority", "fte": "Actual FTE"},
        "O12": {
            "budget": "Real budget authority",
            "general_fund": "Real general-fund budget authority",
            "fte": "Actual direct FTE",
            "fte_adjusted": "Productivity-adjusted FTE",
        },
    }
    for outcome, spans in (
        ("O11", stage4.ruled_out(o11_fits)),
        ("O12", stage11.ruled_out(o12_fits)),
    ):
        for row in spans.iter_rows(named=True):
            series = f"{row['seasonal_status']} {row['transition'].replace('_', '→')}"
            found = [
                c
                for c in figures.contrasts
                if c.outcome == outcome
                and c.series == series
                and c.driver == names[outcome][row["covariate"]]
            ]
            assert [(c.low, c.high) for c in found] == [(row["low"], row["high"])]


SERIES_LABELS = [f"{s} {t.replace('_', '→')}" for s, t in SERIES]


@cache
def recomputed_birth_death():
    """The O13 samples as the stage's `report` builds them (no stop checks)."""
    inputs = paper_inputs()
    in_force = bd.forecasts_in_force(inputs.birth_death)
    total = bd.total_private_sample(inputs.birth_death, inputs.benchmarks, in_force)
    proxy = bd.proxy_sample(in_force, inputs.benchmarks)
    return total, proxy


@cache
def recomputed_coverage():
    """The O14 sample, covariates and fits as the stage's `report` builds them."""
    inputs = paper_inputs()
    panel = inputs.panel.filter(
        pl.col("source") == "cesvinall",
        pl.col("measure") == "level",
        pl.col("release_stage") == "F",
    )
    sample = sc.revision_sample(inputs.stage_changes, panel, inputs.collection_days)
    covariates = sc.covariates(inputs.sample_panel)
    return sample, covariates, sc.association_fits(sample, covariates)


O14_DRIVERS = {
    "coverage": "Sample coverage",
    "rse_level": "RSE, level (2003–2009)",
    "rse_change": "RSE, one-month change (2018–2025)",
}


def matching_o14(contrasts, covariate, row):
    series = f"{row['seasonal_status']} {row['transition'].replace('_', '→')}"
    found = [
        c
        for c in contrasts
        if c.series == series and c.driver == O14_DRIVERS[covariate]
    ]
    assert len(found) == 1
    return found[0]


@pytest.mark.slow
def test_birth_death_figures_match_the_stage():
    inputs = paper_inputs()
    in_force = bd.forecasts_in_force(inputs.birth_death)
    primary = bd.fit_proxy(
        bd.proxy_sample(in_force, inputs.benchmarks), year_effects=True
    )
    (c,) = birth_death_figures(inputs).contrasts
    assert (c.low, c.high, c.fit_n) == (primary.low, primary.high, primary.n)
    assert c.mean_n == c.fit_n and c.mean_clusters == c.fit_clusters == primary.clusters


@pytest.mark.slow
def test_coverage_contrast_is_turned_to_less_coverage():
    figures = sample_coverage_figures(paper_inputs())
    _, _, fits = recomputed_coverage()
    spans = sc.ruled_out(fits)
    for row in spans.filter(pl.col("covariate") == "coverage").iter_rows(named=True):
        c = matching_o14(figures.contrasts, "coverage", row)
        assert (c.low, c.high) == (-row["high"], -row["low"])
    for c in figures.contrasts:
        assert c.mean_n == c.fit_n and c.mean_clusters == c.fit_clusters


@pytest.mark.slow
def test_birth_death_contrast_is_the_primary_fit_on_the_whole_proxy_sample():
    figures = birth_death_figures(paper_inputs())
    _, proxy = recomputed_birth_death()
    primary = bd.fit_proxy(proxy, year_effects=True)
    secondary = bd.fit_proxy(proxy, year_effects=False)
    assert (primary.low, primary.high) != (secondary.low, secondary.high)
    (c,) = figures.contrasts
    years = proxy["benchmark_year"]
    assert (c.outcome, c.driver, c.series, c.unit) == (
        "O13",
        "Birth–death forecast size",
        "Supersectors",
        "thousands",
    )
    assert c.contrast == "100 thousand more forecast"
    assert c.sample == f"{years.min()}–{years.max()}"
    assert c.mean_abs == pytest.approx(
        sum(abs(v) for v in proxy["revision"]) / proxy.height
    )
    assert c.mean_abs != proxy["revision"].mean()
    assert c.mean_n == proxy.height
    assert c.mean_clusters == years.n_unique() == primary.clusters
    assert c.fit_n == primary.n == proxy.height


@pytest.mark.slow
def test_birth_death_entries_match_the_recomputed_fits():
    figures = birth_death_figures(paper_inputs())
    entries = figures.entries
    total, proxy = recomputed_birth_death()
    fit = bd.fit_total_private(total)
    rows = total.filter(pl.col("error").is_not_null())
    # The slope of the revision on the error, by hand with plain least squares.
    error = rows["error"].to_numpy()
    revision = rows["private_revision"].to_numpy()
    by_hand = np.polyfit(error, revision, 1)[0]
    assert fit.slope == pytest.approx(by_hand)
    assert entries["o13-total-private-slope"] == {
        "kind": "number",
        "value": fit.slope,
        "digits": 2,
    }
    assert entry_interval(figures, "o13-total-private") == (fit.low, fit.high)
    assert entries["o13-total-private-interval"]["level"] == CONFIDENCE
    assert entries["o13-total-private-n"] == {"kind": "count", "value": rows.height}
    assert entries["o13-total-private-r-squared"] == {
        "kind": "number",
        "value": fit.r_squared,
        "digits": 2,
    }
    var_r = np.var(revision, ddof=1)
    var_e = np.var(error, ddof=1)
    var_u = np.var(rows["remainder"].to_numpy(), ddof=1)
    cov = 2 * np.cov(error, rows["remainder"].to_numpy(), ddof=1)[0, 1]
    for name, value in (
        ("revision", var_r),
        ("error", var_e),
        ("remainder", var_u),
        ("covariance", cov),
    ):
        assert entries[f"o13-variance-{name}"] == {
            "kind": "number",
            "value": pytest.approx(value),
            "digits": 0,
        }
        assert entries[f"o13-variance-{name}-share"] == {
            "kind": "number",
            "value": pytest.approx(value / var_r),
            "digits": 2,
        }
    for label, year_effects in (("primary", True), ("secondary", False)):
        proxy_fit = bd.fit_proxy(proxy, year_effects=year_effects)
        prefix = f"o13-proxy-{label}"
        assert entries[f"{prefix}-theta"] == {
            "kind": "number",
            "value": proxy_fit.slope,
            "digits": 2,
        }
        assert entry_interval(figures, prefix) == (proxy_fit.low, proxy_fit.high)
        assert entries[f"{prefix}-interval"]["level"] == CONFIDENCE
        assert entries[f"{prefix}-n"] == {"kind": "count", "value": proxy_fit.n}
        assert entries[f"{prefix}-clusters"] == {
            "kind": "count",
            "value": proxy_fit.clusters,
        }
    primary = bd.fit_proxy(proxy, year_effects=True)
    secondary = bd.fit_proxy(proxy, year_effects=False)
    assert primary.slope != secondary.slope
    assert entries["o13-forecast-unit"] == {
        "kind": "number",
        "value": 100.0,
        "digits": 0,
    }
    assert entries["o13-forecast-unit"]["value"] == bd.FORECAST_UNIT
    assert set(entries) == {
        "o13-total-private-slope",
        "o13-total-private-interval",
        "o13-total-private-n",
        "o13-total-private-r-squared",
        *(
            f"o13-variance-{name}{suffix}"
            for name in ("revision", "error", "remainder", "covariance")
            for suffix in ("", "-share")
        ),
        *(
            f"o13-proxy-{label}-{part}"
            for label in ("primary", "secondary")
            for part in ("theta", "interval", "n", "clusters")
        ),
        "o13-forecast-unit",
    }


@pytest.mark.slow
def test_coverage_figures_have_twelve_within_contrasts_in_stage_order():
    figures = sample_coverage_figures(paper_inputs())
    assert [(c.driver, c.series) for c in figures.contrasts] == [
        (O14_DRIVERS[covariate], label)
        for covariate in sc.COVARIATES
        for label in SERIES_LABELS
    ]
    assert {c.outcome for c in figures.contrasts} == {"O14"}
    assert {c.unit for c in figures.contrasts} == {"percentage points"}


@pytest.mark.slow
def test_coverage_contrasts_are_the_within_spans_with_coverage_turned():
    figures = sample_coverage_figures(paper_inputs())
    _, _, fits = recomputed_coverage()
    across = (
        fits.filter(pl.col("reading") == "across")
        .group_by("covariate", "seasonal_status", "transition")
        .agg(low=pl.col("low").min(), high=pl.col("high").max())
    )
    differs = 0
    for row in sc.ruled_out(fits).iter_rows(named=True):
        c = matching_o14(figures.contrasts, row["covariate"], row)
        if row["covariate"] == "coverage":
            assert (c.low, c.high) == (-row["high"], -row["low"])
            assert c.low < c.high
        else:
            assert (c.low, c.high) == (row["low"], row["high"])
        other = across.filter(
            pl.col("covariate") == row["covariate"],
            pl.col("seasonal_status") == row["seasonal_status"],
            pl.col("transition") == row["transition"],
        ).row(0, named=True)
        differs += (other["low"], other["high"]) != (row["low"], row["high"])
    assert differs > 0


@pytest.mark.slow
def test_coverage_denominators_are_each_covariates_own_fit_sample():
    figures = sample_coverage_figures(paper_inputs())
    sample, covariates, fits = recomputed_coverage()
    means = {}
    for covariate in sc.COVARIATES:
        frame = sc.fit_frame(sample, covariates, covariate)
        first, last = sc.COVARIATE_YEARS[covariate]
        for status, stage in SERIES:
            rows = frame.filter(
                (pl.col("seasonal_status") == status) & (pl.col("transition") == stage)
            )
            c = matching_o14(
                figures.contrasts,
                covariate,
                {"seasonal_status": status, "transition": stage},
            )
            years = rows["benchmark_year"]
            assert c.mean_abs == rows["revision"].mean()
            assert c.mean_n == rows.height
            assert c.mean_clusters == years.n_unique()
            assert (
                c.sample == f"benchmark years {years.min()}–{years.max()}, main sample"
            )
            assert first <= years.min() and years.max() <= last
            within = fits.filter(
                (pl.col("covariate") == covariate)
                & (pl.col("seasonal_status") == status)
                & (pl.col("transition") == stage)
                & (pl.col("reading") == "within")
            )
            assert set(within["n"]) == {rows.height}
            assert set(within["clusters"]) == {c.fit_clusters}
            means[covariate, status, stage] = c.mean_abs
    # Three covariates, three different samples, so three different denominators.
    for status, stage in SERIES:
        assert len({means[cov, status, stage] for cov in sc.COVARIATES}) == 3


@pytest.mark.slow
def test_coverage_contrast_sizes_are_the_stage_units():
    figures = sample_coverage_figures(paper_inputs())
    assert sc.CONTRAST_UNIT == {"coverage": 10.0, "rse_level": 0.1, "rse_change": 0.1}
    assert figures.entries["o14-coverage-unit"] == {
        "kind": "number",
        "value": 10.0,
        "digits": 0,
    }
    for name in ("rse-level", "rse-change"):
        assert figures.entries[f"o14-{name}-unit"] == {
            "kind": "number",
            "value": 0.1,
            "digits": 1,
        }
    texts = {c.driver: c.contrast for c in figures.contrasts if c.series == "NSA F→S"}
    assert texts == {
        O14_DRIVERS["coverage"]: "10 points less coverage",
        O14_DRIVERS["rse_level"]: "0.1 points more RSE (level)",
        O14_DRIVERS["rse_change"]: "0.1 points more RSE (one-month change)",
    }


@pytest.mark.slow
def test_coverage_entries_match_the_recomputed_fits():
    figures = sample_coverage_figures(paper_inputs())
    _, _, fits = recomputed_coverage()
    entries = figures.entries
    assert entries["o14-within-fit-count"] == {"kind": "count", "value": 24}
    assert entries["o14-across-fit-count"] == {"kind": "count", "value": 24}
    spans = sc.ruled_out(fits)
    for row in spans.iter_rows(named=True):
        turned = row["covariate"] == "coverage"
        low, high = (-row["high"], -row["low"]) if turned else (row["low"], row["high"])
        status, stage = row["seasonal_status"], row["transition"]
        name = (
            f"o14-{row['covariate'].replace('_', '-')}-"
            f"{status}-{stage}".lower().replace("_", "-")
            + "-span"
        )
        assert entries[name] == {
            "kind": "interval",
            "low": low,
            "high": high,
            "digits": 3,
            "level": CONFIDENCE,
        }
    unit_text = {
        "coverage": "10 points more",
        "rse_level": "0.1 points more",
        "rse_change": "0.1 points more",
    }
    for reading, key in (("within", "o14-within-fits"), ("across", "o14-across-fits")):
        own = fits.filter(pl.col("reading") == reading)
        table = entries[key]
        assert table["kind"] == "table"
        assert table["align"] == "lllrrrr"
        assert len(table["rows"]) == own.height == 24
        for cells, fit in zip(table["rows"], own.iter_rows(named=True), strict=True):
            assert cells == [
                f"{fit['seasonal_status']} {fit['transition'].replace('_', '→')}",
                f"{O14_DRIVERS[fit['covariate']]} (per {unit_text[fit['covariate']]})",
                fit["form"],
                {"kind": "count", "value": fit["n"]},
                {"kind": "count", "value": fit["clusters"]},
                {"kind": "number", "value": fit["contrast"], "digits": 3},
                {
                    "kind": "interval",
                    "low": fit["low"],
                    "high": fit["high"],
                    "digits": 3,
                    "level": CONFIDENCE,
                },
            ]
    assert set(entries) == {
        "o14-coverage-unit",
        "o14-rse-level-unit",
        "o14-rse-change-unit",
        "o14-within-fit-count",
        "o14-across-fit-count",
        "o14-within-fits",
        "o14-across-fits",
        *(
            f"o14-{cov}-{status}-{stage}-span".lower().replace("_", "-")
            for cov in ("coverage", "rse-level", "rse-change")
            for status, stage in SERIES
        ),
    }


def test_review_counts_agree_with_the_review_tests():
    from review_document import bibliography_entries  # tests/ helper
    from test_review_document import gap_rows

    figures = review_figures(committed_inputs_without_panels())
    assert figures.entries["o15-gap-rows"]["value"] == len(gap_rows())
    assert figures.entries["o15-gap-rows-with-findings"]["value"] == sum(
        "../specs/findings/" in " ".join(r.values()) for r in gap_rows()
    )
    assert figures.entries["o15-bibliography-entries"]["value"] == sum(
        map(len, bibliography_entries().values())
    )


def test_review_counts_on_the_committed_review():
    figures = review_figures(committed_inputs_without_panels())
    assert figures.contrasts == []
    assert figures.entries == {
        "o15-gap-rows": {"kind": "count", "value": 17},
        "o15-gap-rows-with-findings": {"kind": "count", "value": 8},
        "o15-bibliography-entries": {"kind": "count", "value": 50},
    }


FENCE = "`" * 3
TOY_REVIEW = f"""# Review

## Summary

| A | B |
|---|---|
| not | gap ../specs/findings/summary.md |

## Gap table

| Gap | Closest existing work |
|---|---|
| one | [x](https://example.org) |
| two | [r](../specs/findings/a.md) this project's unpublished result |
| three | the findings folder is named here, with no link |
| four | [r](../specs/findings/b.md) and [s](../specs/findings/c.md) |

{FENCE}
| Gap | Closest existing work |
|---|---|
| fenced | ../specs/findings/fenced.md |
{FENCE}

## Annotated bibliography

- intro bullet, outside every group
* star bullet, outside every group

### Peer-reviewed

- first
- second
-- not a bullet
---
  - indented, not a bullet
* star, not a bullet
{FENCE}
- fenced bullet
{FENCE}

### Agency documentation

- third

### Notes

- not in any group

### Grey literature

- fourth
- fifth

## Appendix

- later list
"""


def toy_counts(text):
    entries = review_figures(
        replace(committed_inputs_without_panels(), review_text=text)
    ).entries
    return (
        entries["o15-gap-rows"]["value"],
        entries["o15-gap-rows-with-findings"]["value"],
        entries["o15-bibliography-entries"]["value"],
    )


def test_review_parser_counts_only_the_gap_table_the_bibliography_groups_and_no_fence():
    # four rows in the one table, two with a findings link, five entries in the three groups
    assert toy_counts(TOY_REVIEW) == (4, 2, 5)


def test_review_parser_ignores_a_fence_that_holds_a_whole_section():
    text = (
        f"{FENCE}\n## Gap table\n\n| G |\n|---|\n| a |\n{FENCE}\n"
        "## Gap table\n\n| G |\n|---|\n| b |\n"
        "## Annotated bibliography\n\n### Peer-reviewed\n\n- x\n"
        "### Agency documentation\n\n### Grey literature\n"
    )
    assert toy_counts(text) == (1, 0, 1)


def test_review_parser_refuses_a_missing_section_and_a_second_gap_table():
    with pytest.raises(ValueError, match="Gap table"):
        toy_counts("# R\n\n## Annotated bibliography\n")
    two = TOY_REVIEW.replace(
        "\n## Annotated bibliography",
        "\n| X |\n|---|\n| y |\n\n## Annotated bibliography",
        1,
    )
    with pytest.raises(ValueError, match="one table"):
        toy_counts(two)


@pytest.mark.slow
def test_compute_figures_has_the_fifty_three_headline_rows():
    from collections import Counter

    from ces_revisions.paper.figures import compute_figures
    from ces_revisions.paper.headline import TIERS

    result = compute_figures(paper_inputs())
    rows = result["headline"]
    assert Counter(row["outcome"] for row in rows) == {
        "O1": 4,
        "O1 scale model": 4,
        "O3b": 4,
        "O4": 4,
        "O11": 8,
        "O12": 16,
        "O13": 1,
        "O14": 12,
    }
    assert len(rows) == 53
    assert all(row["tier"] in TIERS for row in rows)
    assert result["figures"]["headline-row-count"]["value"] == 53
    tier_words = ("tight", "bounded", "uninformative")
    leaks = [
        name
        for name, entry in result["figures"].items()
        if not name.startswith(("headline-", "tier-", "o1-tiers"))
        and not name.endswith("-tiers")
        and any(word in json.dumps(entry) for word in tier_words)
    ]
    assert leaks == []
    print(
        {
            o: result["figures"][f"{o.lower().replace(' ', '-')}-tiers"]["value"]
            for o in Counter(r["outcome"] for r in rows)
        }
    )
