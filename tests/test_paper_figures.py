import json
import math
import shutil
import statistics
from dataclasses import replace
from pathlib import Path

import polars as pl
import pytest
from paper_data import paper_inputs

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
    collection_chain_figures,
    input_paths,
    load_inputs,
    news_share_figures,
    o1_figures,
    scale_model_figures,
    seasonal_share_figures,
)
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
