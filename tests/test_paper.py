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
