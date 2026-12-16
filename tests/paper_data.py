"""The paper's inputs, built once per test session from the stage builds."""

import json
from functools import cache
from pathlib import Path

import annual_data
import vintage_data

from ces_revisions.paper.figures import (
    ANNUAL_RAW,
    NEWS_SHARES,
    REVIEW,
    SCALE_MODEL,
    PaperInputs,
)

ROOT = Path(__file__).resolve().parents[1]


@cache
def paper_inputs() -> PaperInputs:
    """Frames from the in-memory builds, with the committed files read as `load_inputs` does.

    `panel` is the unfiltered long panel: the sample-coverage path filters it itself.
    """
    return PaperInputs(
        panel=vintage_data.long_panel(),
        collection_days=vintage_data.collection_days(),
        collection_rates=vintage_data.collection_rates(),
        stage_changes=vintage_data.stage_changes(),
        accounting_decomposition=vintage_data.accounting_decomposition(),
        birth_death=annual_data.artifact("birth_death"),
        benchmarks=annual_data.artifact("benchmarks"),
        sample_panel=annual_data.artifact("sample_panel"),
        annual_raw_dir=ROOT / ANNUAL_RAW,
        news_shares=json.loads((ROOT / NEWS_SHARES).read_text()),
        scale_model_dir=ROOT / SCALE_MODEL,
        review_text=(ROOT / REVIEW).read_text(),
    )
