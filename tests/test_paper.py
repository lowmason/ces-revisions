import hashlib
import json
from pathlib import Path

import pytest
from paper_data import paper_inputs
from paper_document import (
    outcome_comments,
    owner_rule_blocks,
    stray_numbers,
    tier_word_misuse,
)

from ces_revisions.paper.figures import compute_figures
from ces_revisions.paper.forest import read_figures_hash
from ces_revisions.paper.render import render_texts, replace_figures, unused_figures

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/paper/ces-revisions-paper.md"
FIGURES = ROOT / "docs/paper/figures.json"
FOREST = ROOT / "docs/paper/forest.png"
OUTCOMES = {"O1", "O3", "O4", "O5", "O9", "O11", "O12", "O13", "O14", "O15"}


def test_paper_equals_its_rendering():
    figures = json.loads(FIGURES.read_text())["figures"]
    text = PAPER.read_text()
    assert replace_figures(text, render_texts(figures)) == text
    assert unused_figures(text, render_texts(figures)) == []


def test_paper_has_no_hand_typed_number():
    assert stray_numbers(PAPER.read_text()) == []


def test_tier_words_are_only_generated():
    assert tier_word_misuse(PAPER.read_text()) == []


def test_every_ticked_outcome_has_its_section():
    assert outcome_comments(PAPER.read_text()) >= OUTCOMES


def test_only_the_news_shares_are_90_percent():
    figures = json.loads(FIGURES.read_text())["figures"]
    for name, entry in figures.items():
        if entry["kind"] == "interval":
            assert entry["level"] == (0.9 if name.startswith("o5-") else 0.95), name


def test_forest_plot_matches_the_figures():
    assert read_figures_hash(FOREST) == hashlib.sha256(FIGURES.read_bytes()).hexdigest()


def test_first_closing_rule_is_cited_only_as_the_owners():
    for block in owner_rule_blocks(PAPER.read_text()):
        assert "(owner, 2026-11-17)" in block


@pytest.mark.slow
def test_figures_recompute_from_fresh_builds():
    fresh = compute_figures(paper_inputs())
    committed = json.loads(FIGURES.read_text())
    assert render_texts(fresh["figures"]) == render_texts(committed["figures"])
    assert [r["tier"] for r in fresh["headline"]] == [
        r["tier"] for r in committed["headline"]
    ]


# Preconditions of the paper's hand-written claims. A refresh that falsifies one fails here.
def _figures():
    return json.loads(FIGURES.read_text())["figures"]


def _spans(prefix):
    return {
        k: v
        for k, v in _figures().items()
        if k.startswith(prefix) and k.endswith("-span")
    }


def _headline():
    return json.loads(FIGURES.read_text())["headline"]


def test_tier_claims_hold():
    rows = _headline()
    assert [
        r for r in rows if r["outcome"] == "O12" and r["tier"] == "uninformative"
    ] == []
    assert sum(r["tier"] == "uninformative" for r in rows if r["outcome"] == "O11") == 1
    assert _figures()["headline-uninformative-drivers"]["value"] != "none"
    assert _figures()["headline-uninformative-rows"]["value"] != "none"
    assert all(r["tier"] != "uninformative" for r in rows if r["outcome"] == "O14")


def test_o12_claims_hold():
    figures = _figures()
    spans = _spans("o12-")
    assert len(spans) == 16
    assert all(v["high"] > 0 for v in spans.values())
    assert sum(v["low"] > 0 for v in spans.values()) >= 15
    contrasts = [row[5]["value"] for row in figures["o12-fits"]["rows"]]
    assert all(value > 0 for value in contrasts)
    for row in figures["o12-bridge"]["rows"]:
        assert row[3]["low"] < 0 < row[3]["high"]
        assert row[5]["low"] < 0 < row[5]["high"]


def test_excluding_zero_o14_rows_are_rse_rows():
    rows = [r for r in _headline() if r["outcome"] == "O14" and r["excludes_zero"]]
    assert rows
    assert all("RSE" in r["driver"] for r in rows)
    coverage = _spans("o14-coverage")
    assert len(coverage) == 4
    assert all(v["low"] < 0 < v["high"] for v in coverage.values())


def test_collection_chain_claims_hold():
    figures = _figures()
    for name, entry in figures.items():
        if name.startswith(("o3b-", "o4-")) and entry["kind"] == "interval":
            assert entry["low"] < 0 < entry["high"], name
    for series in ("nsa-f-s", "nsa-f-t", "sa-f-s", "sa-f-t"):
        ols = figures[f"o1-{series}-interval"]
        assert ols["low"] < 0 < ols["high"]
        scale = figures[f"o1-scale-{series}-interval"]
        assert scale["low"] < 1 < scale["high"]
        assert scale["high"] < 2
        assert (scale["low"] <= 0.5) == series.startswith("nsa")
    for series in ("nsa-f-s", "nsa-f-t", "sa-f-s", "sa-f-t"):
        for kind in ("budget", "fte"):
            span = figures[f"o11-{kind}-{series}-span"]
            assert span["low"] < 0 < span["high"]


def test_news_share_and_seasonal_claims_hold():
    figures = _figures()
    assert figures["o5-share-s-interval"]["low"] > 0.5
    assert (
        figures["o5-share-t-interval"]["low"]
        < 0.5
        < figures["o5-share-t-interval"]["high"]
    )
    for regime in ("2003-2019", "2020-2022", "2023-present"):
        assert figures[f"o9-share-adjustment-median-f-s-{regime}"]["value"] < 0
        assert figures[f"o9-share-adjustment-median-s-t-{regime}"]["value"] > 0
        assert figures[f"o9-share-adjustment-median-t-b-{regime}"]["value"] > 0


def test_birth_death_claims_hold():
    figures = _figures()
    for name in ("o13-proxy-primary-interval", "o13-proxy-secondary-interval"):
        assert figures[name]["low"] < 0 < figures[name]["high"]
