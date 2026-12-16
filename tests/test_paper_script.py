import hashlib
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import paper as paper_script
import pytest
from paper_data import paper_inputs

from ces_revisions.paper.forest import (
    CLIP_PERCENT,
    FIGURES_HASH_KEY,
    build_forest,
    draw_forest,
    read_figures_hash,
)
from ces_revisions.paper.headline import BOUNDED_PERCENT, TIGHT_PERCENT

ROOT = Path(__file__).resolve().parents[1]
SPAN = "<!-- BEGIN FIGURE a -->x<!-- END FIGURE a -->\n"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, figures: dict) -> None:
    path.write_text(json.dumps({"inputs": {}, "headline": [], "figures": figures}))


def row(outcome, driver, series, low, high, tier, excludes_zero):
    return {
        "outcome": outcome,
        "driver": driver,
        "series": series,
        "low_percent": low,
        "high_percent": high,
        "tier": tier,
        "excludes_zero": excludes_zero,
    }


HEADLINE = [
    row("O1", "Window", "Total", -20.0, 30.0, "tight", False),
    row("O1", "Rate", "Total", 120.0, 900.0, "uninformative", True),
    row("O11", "Budget", "Private", -900.0, -40.0, "uninformative", True),
    row("O11", "FTE", "Private", -5000.0, 5000.0, "uninformative", False),
]


# render


def test_render_refuses_a_missing_and_an_unused_figure(tmp_path):
    paper = tmp_path / "p.md"
    data = tmp_path / "f.json"
    paper.write_text("<!-- BEGIN FIGURE a -->x<!-- END FIGURE a -->\n")
    data.write_text(
        json.dumps(
            {
                "inputs": {},
                "headline": [],
                "figures": {"b": {"kind": "count", "value": 1}},
            }
        )
    )
    assert paper_script.render(paper, data) == 1
    assert paper.read_text() == "<!-- BEGIN FIGURE a -->x<!-- END FIGURE a -->\n"


def test_render_rewrites_spans(tmp_path, capsys):
    paper = tmp_path / "p.md"
    data = tmp_path / "f.json"
    paper.write_text(SPAN)
    write_json(data, {"a": {"kind": "count", "value": 7}})
    assert paper_script.render(paper, data) == 0
    assert paper.read_text() == "<!-- BEGIN FIGURE a -->7<!-- END FIGURE a -->\n"
    assert capsys.readouterr().out == "render: 1 spans\n"


def test_render_counts_a_repeated_span_each_time(tmp_path, capsys):
    paper = tmp_path / "p.md"
    data = tmp_path / "f.json"
    paper.write_text(SPAN + SPAN)
    write_json(data, {"a": {"kind": "count", "value": 7}})
    assert paper_script.render(paper, data) == 0
    assert capsys.readouterr().out == "render: 2 spans\n"


def test_render_refuses_a_span_the_json_lacks(tmp_path, capsys):
    paper = tmp_path / "p.md"
    data = tmp_path / "f.json"
    text = SPAN + "<!-- BEGIN FIGURE z -->1<!-- END FIGURE z -->\n"
    paper.write_text(text)
    write_json(data, {"a": {"kind": "count", "value": 7}})
    assert paper_script.render(paper, data) == 1
    captured = capsys.readouterr()
    assert "z" in captured.err
    assert captured.out == ""
    assert paper.read_text() == text


def test_render_refuses_an_unused_figure(tmp_path, capsys):
    paper = tmp_path / "p.md"
    data = tmp_path / "f.json"
    paper.write_text(SPAN)
    write_json(
        data,
        {
            "a": {"kind": "count", "value": 7},
            "unused-one": {"kind": "count", "value": 1},
        },
    )
    assert paper_script.render(paper, data) == 1
    captured = capsys.readouterr()
    assert "unused-one" in captured.err
    assert captured.out == ""
    assert paper.read_text() == SPAN


def test_render_names_every_missing_and_unused_figure(tmp_path, capsys):
    paper = tmp_path / "p.md"
    data = tmp_path / "f.json"
    paper.write_text(
        "<!-- BEGIN FIGURE m1 -->x<!-- END FIGURE m1 -->"
        "<!-- BEGIN FIGURE m2 -->x<!-- END FIGURE m2 -->\n"
    )
    write_json(
        data,
        {"u1": {"kind": "count", "value": 1}, "u2": {"kind": "count", "value": 1}},
    )
    assert paper_script.render(paper, data) == 1
    err = capsys.readouterr().err
    for name in ("m1", "m2", "u1", "u2"):
        assert name in err


def test_render_refuses_an_unclosed_span_and_leaves_the_paper(tmp_path, capsys):
    paper = tmp_path / "p.md"
    data = tmp_path / "f.json"
    text = "<!-- BEGIN FIGURE a -->x\n"
    paper.write_text(text)
    write_json(data, {"a": {"kind": "count", "value": 7}})
    assert paper_script.render(paper, data) == 1
    assert "a" in capsys.readouterr().err
    assert paper.read_text() == text


def test_render_refuses_when_the_figures_file_is_missing(tmp_path, capsys):
    paper = tmp_path / "p.md"
    paper.write_text(SPAN)
    assert paper_script.render(paper, tmp_path / "nope.json") == 1
    assert "nope.json" in capsys.readouterr().err
    assert paper.read_text() == SPAN


def test_render_refuses_when_the_paper_is_missing(tmp_path, capsys):
    data = tmp_path / "f.json"
    write_json(data, {"a": {"kind": "count", "value": 7}})
    assert paper_script.render(tmp_path / "nope.md", data) == 1
    assert "nope.md" in capsys.readouterr().err


# figures


def stub_figures(monkeypatch, tmp_path, messages=()):
    """Stub the heavy parts so `figures` runs on a toy root."""
    (tmp_path / "in").mkdir(exist_ok=True)
    first = tmp_path / "in" / "a.txt"
    second = tmp_path / "in" / "b.bin"
    first.write_text("alpha")
    second.write_bytes(b"\x00\x01beta")
    monkeypatch.setattr(paper_script, "load_inputs", lambda root: object())
    monkeypatch.setattr(paper_script, "input_paths", lambda root: [second, first])
    monkeypatch.setattr(paper_script, "stop_messages", lambda inputs: list(messages))
    monkeypatch.setattr(
        paper_script,
        "compute_figures",
        lambda inputs: {
            "figures": {"z": {"kind": "count", "value": 1}, "a": {"kind": "count"}},
            "headline": HEADLINE,
        },
    )
    monkeypatch.setattr(paper_script, "FIGURES", tmp_path / "out" / "f.json")
    monkeypatch.setattr(paper_script, "FOREST", tmp_path / "out" / "f.png")
    (tmp_path / "out").mkdir(exist_ok=True)
    return first, second


def test_figures_writes_nothing_when_a_stop_check_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(paper_script, "load_inputs", lambda root: object())
    monkeypatch.setattr(
        paper_script, "stop_messages", lambda inputs: ["FY1990: log_budget is null"]
    )
    monkeypatch.setattr(paper_script, "FIGURES", tmp_path / "f.json")
    monkeypatch.setattr(paper_script, "FOREST", tmp_path / "f.png")
    assert paper_script.figures(tmp_path) == 1
    assert not (tmp_path / "f.json").exists() and not (tmp_path / "f.png").exists()


def test_figures_prints_every_stop_message_and_keeps_old_files(
    tmp_path, monkeypatch, capsys
):
    stub_figures(monkeypatch, tmp_path, ["first stop", "second stop", "third stop"])
    (tmp_path / "out" / "f.json").write_text("old json")
    (tmp_path / "out" / "f.png").write_bytes(b"old png")
    assert paper_script.figures(tmp_path) == 1
    captured = capsys.readouterr()
    assert captured.err.splitlines() == ["first stop", "second stop", "third stop"]
    assert captured.out == ""
    assert (tmp_path / "out" / "f.json").read_text() == "old json"
    assert (tmp_path / "out" / "f.png").read_bytes() == b"old png"


def test_figures_does_not_compute_when_a_stop_check_fails(tmp_path, monkeypatch):
    stub_figures(monkeypatch, tmp_path, ["stop"])

    def refuse(inputs):
        raise AssertionError("computed after a stop")

    monkeypatch.setattr(paper_script, "compute_figures", refuse)
    assert paper_script.figures(tmp_path) == 1


def test_figures_names_the_build_for_a_missing_input(tmp_path, monkeypatch, capsys):
    stub_figures(monkeypatch, tmp_path)

    def missing(root):
        raise FileNotFoundError("data/panel/panel.parquet is missing; run the build")

    monkeypatch.setattr(paper_script, "load_inputs", missing)
    assert paper_script.figures(tmp_path) == 1
    captured = capsys.readouterr()
    assert "data/panel/panel.parquet is missing; run the build" in captured.err
    assert not (tmp_path / "out" / "f.json").exists()
    assert not (tmp_path / "out" / "f.png").exists()


def test_figures_writes_the_json_and_the_plot(tmp_path, monkeypatch, capsys):
    first, second = stub_figures(monkeypatch, tmp_path)
    assert paper_script.figures(tmp_path) == 0
    assert capsys.readouterr().out == "figures: 4 headline rows, 2 figures\n"
    raw = (tmp_path / "out" / "f.json").read_bytes()
    data = json.loads(raw)
    assert sorted(data) == ["figures", "headline", "inputs"]
    assert data["headline"] == HEADLINE
    # sorted keys, two-space indent, one trailing newline
    assert raw == (json.dumps(data, sort_keys=True, indent=2) + "\n").encode()
    assert data["inputs"] == {
        "in/a.txt": sha256(first),
        "in/b.bin": sha256(second),
    }
    assert (
        read_figures_hash(tmp_path / "out" / "f.png") == hashlib.sha256(raw).hexdigest()
    )


def test_figures_hashes_every_input_path_the_stage_lists(tmp_path, monkeypatch):
    first, second = stub_figures(monkeypatch, tmp_path)
    third = tmp_path / "deep" / "dir" / "c.parquet"
    third.parent.mkdir(parents=True)
    third.write_bytes(b"parquet bytes")
    monkeypatch.setattr(
        paper_script, "input_paths", lambda root: [first, second, third]
    )
    assert paper_script.figures(tmp_path) == 0
    inputs = json.loads((tmp_path / "out" / "f.json").read_text())["inputs"]
    assert set(inputs) == {"in/a.txt", "in/b.bin", "deep/dir/c.parquet"}
    assert inputs["deep/dir/c.parquet"] == sha256(third)


def test_figures_passes_the_root_to_the_loaders(tmp_path, monkeypatch):
    stub_figures(monkeypatch, tmp_path)
    seen = []
    monkeypatch.setattr(
        paper_script, "load_inputs", lambda root: seen.append(("load", root))
    )
    monkeypatch.setattr(
        paper_script, "input_paths", lambda root: seen.append(("paths", root)) or []
    )
    assert paper_script.figures(tmp_path) == 0
    assert seen == [("load", tmp_path), ("paths", tmp_path)]


# stop_messages: each stage's own stop check, wired


@pytest.fixture
def no_stops(monkeypatch):
    """Every stage's check passes, so each test fails one."""
    monkeypatch.setattr(paper_script.first_closing, "check_rates", lambda rates: 0)
    monkeypatch.setattr(paper_script, "omb_stops", lambda overlap: [])
    monkeypatch.setattr(paper_script, "fte_stops", lambda overlap: [])
    monkeypatch.setattr(paper_script, "null_covariates", lambda sample, covs: [])
    monkeypatch.setattr(
        paper_script, "run_checks_birth_death", lambda birth_death, benchmarks: []
    )
    monkeypatch.setattr(
        paper_script,
        "run_checks_sample_coverage",
        lambda changes, panel, sample_panel, sample: [],
    )


@pytest.mark.slow
def test_stop_messages_is_empty_on_the_real_inputs():
    assert paper_script.stop_messages(paper_inputs()) == []


@pytest.mark.slow
@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("omb_stops", "omb stop"),
        ("fte_stops", "fte stop"),
        ("null_covariates", "null stop"),
        ("run_checks_birth_death", "bd stop"),
        ("run_checks_sample_coverage", "sc stop"),
    ],
)
def test_each_stop_check_blocks_figures(no_stops, monkeypatch, name, message):
    monkeypatch.setattr(paper_script, name, lambda *args: [message])
    assert message in paper_script.stop_messages(paper_inputs())


@pytest.mark.slow
def test_a_collection_rate_stop_blocks_figures(no_stops, monkeypatch, capsys):
    monkeypatch.setattr(paper_script.first_closing, "check_rates", lambda rates: 1)
    messages = paper_script.stop_messages(paper_inputs())
    assert len(messages) == 1
    assert "LABSTAT" in messages[0]


@pytest.mark.slow
def test_stop_messages_gathers_every_stage(no_stops, monkeypatch):
    monkeypatch.setattr(paper_script.first_closing, "check_rates", lambda rates: 1)
    monkeypatch.setattr(paper_script, "omb_stops", lambda overlap: ["omb stop"])
    monkeypatch.setattr(paper_script, "fte_stops", lambda overlap: ["fte stop"])
    monkeypatch.setattr(
        paper_script,
        "run_checks_birth_death",
        lambda birth_death, benchmarks: ["bd1", "bd2"],
    )
    monkeypatch.setattr(
        paper_script,
        "run_checks_sample_coverage",
        lambda changes, panel, sample_panel, sample: ["sc stop"],
    )
    messages = paper_script.stop_messages(paper_inputs())
    assert len(messages) == 6
    for text in ("LABSTAT", "omb stop", "fte stop", "bd1", "bd2", "sc stop"):
        assert any(text in message for message in messages)


@pytest.mark.slow
def test_a_source_stop_skips_the_covariate_gap_check(no_stops, monkeypatch):
    """`funding_staffing_long.py report` returns at a source stop before it checks gaps."""
    monkeypatch.setattr(paper_script, "omb_stops", lambda overlap: ["omb stop"])

    def refuse(sample, covs):
        raise AssertionError("gap check ran after a source stop")

    monkeypatch.setattr(paper_script, "null_covariates", refuse)
    assert paper_script.stop_messages(paper_inputs()) == ["omb stop"]


@pytest.mark.slow
def test_the_sample_coverage_check_gets_the_filtered_final_level_panel(
    no_stops, monkeypatch
):
    seen = {}

    def spy(changes, panel, sample_panel, sample):
        seen["panel"] = panel
        seen["sample_panel"] = sample_panel
        return []

    monkeypatch.setattr(paper_script, "run_checks_sample_coverage", spy)
    inputs = paper_inputs()
    paper_script.stop_messages(inputs)
    panel = seen["panel"]
    assert set(panel["source"]) == {"cesvinall"}
    assert set(panel["measure"]) == {"level"}
    assert set(panel["release_stage"]) == {"F"}
    assert panel.height < inputs.panel.height
    assert seen["sample_panel"].equals(inputs.sample_panel)


# main


def test_main_dispatches_figures_and_returns_its_code(monkeypatch):
    monkeypatch.setattr(paper_script, "figures", lambda: 3)
    monkeypatch.setattr(paper_script, "render", lambda: 4)
    assert paper_script.main(["figures"]) == 3


def test_main_dispatches_render_and_returns_its_code(monkeypatch):
    monkeypatch.setattr(paper_script, "figures", lambda: 3)
    monkeypatch.setattr(paper_script, "render", lambda: 4)
    assert paper_script.main(["render"]) == 4


@pytest.mark.parametrize("argv", [[], ["report"], ["figures", "render"]])
def test_main_refuses_any_other_command(argv):
    with pytest.raises(SystemExit) as stopped:
        paper_script.main(argv)
    assert stopped.value.code == 2


def test_the_paths_sit_in_docs_paper():
    assert paper_script.ROOT == ROOT
    assert paper_script.PAPER == ROOT / "docs/paper/ces-revisions-paper.md"
    assert paper_script.FIGURES == ROOT / "docs/paper/figures.json"
    assert paper_script.FOREST == ROOT / "docs/paper/forest.png"


# forest plot


def test_forest_carries_the_figures_hash(tmp_path):
    rows = [
        row("O1", "Window", "Total", -20.0, 30.0, "tight", False),
        row("O1", "Rate", "Total", 120.0, 900.0, "uninformative", True),
    ]
    draw_forest(rows, tmp_path / "f.png", "abc123")
    assert read_figures_hash(tmp_path / "f.png") == "abc123"
    assert FIGURES_HASH_KEY == "figures_sha256"


def test_forest_hash_follows_the_argument(tmp_path):
    draw_forest(HEADLINE, tmp_path / "f.png", "first")
    draw_forest(HEADLINE, tmp_path / "g.png", "second")
    assert read_figures_hash(tmp_path / "f.png") == "first"
    assert read_figures_hash(tmp_path / "g.png") == "second"


def test_forest_does_not_import_matplotlib_at_the_top():
    code = (
        "import sys, ces_revisions.paper.forest; "
        "assert 'matplotlib' not in sys.modules, 'imported matplotlib'"
    )
    done = subprocess.run(
        [sys.executable, "-I", "-c", code], capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stderr


def band_extents(axes):
    bands = [patch for patch in axes.patches if patch.get_gid() == "band"]
    return sorted((patch.get_x(), patch.get_x() + patch.get_width()) for patch in bands)


def segments_of(axes, gid):
    (collection,) = [c for c in axes.collections if c.get_gid() == gid]
    return [
        [tuple(point) for point in segment] for segment in collection.get_segments()
    ]


def test_forest_has_one_panel_with_bands_at_the_two_cuts():
    figure = build_forest(HEADLINE)
    assert len(figure.axes) == 1
    assert TIGHT_PERCENT == 50.0 and BOUNDED_PERCENT == 100.0
    assert band_extents(figure.axes[0]) == [(-100.0, 100.0), (-50.0, 50.0)]


def test_forest_marks_the_rows_that_exclude_zero():
    axes = build_forest(HEADLINE).axes[0]
    labels = [tick.get_text() for tick in axes.get_yticklabels()]

    def position(driver):
        return (
            labels.index(f"{driver} / Total")
            if driver in ("Window", "Rate")
            else (labels.index(f"{driver} / Private"))
        )

    excluding = segments_of(axes, "intervals-exclude-zero")
    holding = segments_of(axes, "intervals-hold-zero")
    assert excluding == [
        [(120.0, position("Rate")), (CLIP_PERCENT, position("Rate"))],
        [(-CLIP_PERCENT, position("Budget")), (-40.0, position("Budget"))],
    ]
    assert holding == [
        [(-20.0, position("Window")), (30.0, position("Window"))],
        [(-CLIP_PERCENT, position("FTE")), (CLIP_PERCENT, position("FTE"))],
    ]


def test_forest_marks_a_cut_end_with_an_arrow():
    axes = build_forest(HEADLINE).axes[0]
    labels = [tick.get_text() for tick in axes.get_yticklabels()]
    (high,) = [c for c in axes.collections if c.get_gid() == "clipped-high"]
    (low,) = [c for c in axes.collections if c.get_gid() == "clipped-low"]
    high_points = [tuple(p) for p in high.get_offsets()]
    low_points = [tuple(p) for p in low.get_offsets()]
    assert sorted(high_points) == sorted(
        [
            (CLIP_PERCENT, labels.index("Rate / Total")),
            (CLIP_PERCENT, labels.index("FTE / Private")),
        ]
    )
    assert sorted(low_points) == sorted(
        [
            (-CLIP_PERCENT, labels.index("Budget / Private")),
            (-CLIP_PERCENT, labels.index("FTE / Private")),
        ]
    )


def test_forest_draws_no_arrow_when_nothing_is_cut():
    rows = [row("O1", "Window", "Total", -20.0, 30.0, "tight", False)]
    axes = build_forest(rows).axes[0]
    assert not [c for c in axes.collections if str(c.get_gid()).startswith("clipped")]


def test_forest_groups_rows_under_their_outcome_in_order():
    axes = build_forest(HEADLINE).axes[0]
    labels = [tick.get_text() for tick in axes.get_yticklabels()]
    assert labels == [
        "O1",
        "Window / Total",
        "Rate / Total",
        "O11",
        "Budget / Private",
        "FTE / Private",
    ]
    bold = [
        tick.get_text()
        for tick in axes.get_yticklabels()
        if tick.get_fontweight() == "bold"
    ]
    assert bold == ["O1", "O11"]
    # first row at the top
    assert axes.get_ylim()[0] > axes.get_ylim()[1]


def test_forest_axis_is_labelled_and_limited():
    axes = build_forest(HEADLINE).axes[0]
    assert "percent of the row's mean absolute revision" in axes.get_xlabel()
    assert "percent off a ratio of one" in axes.get_xlabel()
    assert max(len(line) for line in axes.get_xlabel().split("\n")) <= 70
    low, high = axes.get_xlim()
    assert low < -CLIP_PERCENT < 0 < CLIP_PERCENT < high
    assert np.isclose(low, -high)
    legend = [text.get_text() for text in axes.get_legend().get_texts()]
    assert legend == [
        "holds zero",
        "excludes zero",
        "within ±50% (tight)",
        "within ±100% (bounded)",
    ]


def test_forest_colors_are_distinct():
    axes = build_forest(HEADLINE).axes[0]
    colors = {
        c.get_gid(): tuple(c.get_colors()[0])
        for c in axes.collections
        if str(c.get_gid()).startswith("intervals")
    }
    assert colors["intervals-hold-zero"] != colors["intervals-exclude-zero"]


def test_render_names_each_span_the_json_lacks_when_nothing_is_unused(tmp_path, capsys):
    paper = tmp_path / "p.md"
    data = tmp_path / "f.json"
    text = (
        "<!-- BEGIN FIGURE m1 -->x<!-- END FIGURE m1 -->"
        "<!-- BEGIN FIGURE m2 -->x<!-- END FIGURE m2 -->\n"
    )
    paper.write_text(text)
    write_json(data, {})
    assert paper_script.render(paper, data) == 1
    err = capsys.readouterr().err
    assert "m1" in err and "m2" in err
    # the refusal is the render's own, not the replacer's: one line for each span
    assert len(err.splitlines()) == 2
    assert paper.read_text() == text


def test_render_leaves_the_figures_file_as_it_was(tmp_path):
    paper = tmp_path / "p.md"
    data = tmp_path / "f.json"
    paper.write_text(SPAN)
    write_json(data, {"a": {"kind": "count", "value": 7}})
    before = data.read_bytes()
    assert paper_script.render(paper, data) == 0
    assert data.read_bytes() == before


def test_a_collection_rate_stop_keeps_only_the_not_accepted_lines(monkeypatch):
    def printing_check(rates):
        print("2012 copy: 300 compared, 1 differ, 0 only in the copy")
        print("C1 2012-06 copy: 64.6 against LABSTAT 72.9, not accepted")
        print("C2 2013-01 copy: 60.0 against LABSTAT 60.4, accepted")
        return 1

    monkeypatch.setattr(paper_script.first_closing, "check_rates", printing_check)
    messages = paper_script._rates_stops(SimpleNamespace(collection_rates=None))
    assert messages == [
        paper_script.RATES_STOP,
        "C1 2012-06 copy: 64.6 against LABSTAT 72.9, not accepted",
    ]


def test_render_refuses_a_second_unclosed_span_of_a_known_figure(tmp_path, capsys):
    paper = tmp_path / "p.md"
    data = tmp_path / "f.json"
    text = SPAN + "<!-- BEGIN FIGURE a -->unclosed\n"
    paper.write_text(text)
    write_json(data, {"a": {"kind": "count", "value": 7}})
    assert paper_script.render(paper, data) == 1
    captured = capsys.readouterr()
    assert "no matching END" in captured.err
    assert captured.out == ""
    assert paper.read_text() == text
