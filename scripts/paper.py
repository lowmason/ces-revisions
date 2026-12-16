"""The paper's two commands: `figures` computes every figure, `render` fills the paper.

`figures` (offline) runs every stage's stop checks first and writes nothing when one fails.
Then it computes the figures from the built panels and the committed sources, writes
docs/paper/figures.json with the SHA-256 of each input file, and draws docs/paper/forest.png
with the SHA-256 of that JSON in its PNG text. Build data/panel/ and data/annual/panel/ first
with `uv run python scripts/vintage_sources.py build` and
`uv run python scripts/annual_sources.py build`.

`render` (offline, fast) reads docs/paper/figures.json alone and rewrites the text inside every
figure span of the paper. It stops, writing nothing, when the paper names a figure that the
JSON lacks or the JSON holds a figure that the paper does not use.
"""

import argparse
import contextlib
import hashlib
import io
import json
import sys
from pathlib import Path

import first_closing
import polars as pl
from funding_staffing_long import null_covariates

from ces_revisions import sample_coverage as sc
from ces_revisions.annual.funding_tables import read_funding_table, read_gdpdef
from ces_revisions.annual.funding_tables_long import read_long_table, read_ophnfb
from ces_revisions.birth_death_benchmark import (
    run_checks as run_checks_birth_death,
)
from ces_revisions.collection_window import absolute_revisions
from ces_revisions.funding_staffing_long import (
    covariates,
    fte_overlap,
    fte_stops,
    latest_levels,
    omb_overlap,
    omb_stops,
    revision_sample,
)
from ces_revisions.paper.figures import (
    PaperInputs,
    compute_figures,
    input_paths,
    load_inputs,
)
from ces_revisions.paper.forest import draw_forest
from ces_revisions.paper.render import (
    quoted_names,
    render_texts,
    replace_figures,
    unused_figures,
)
from ces_revisions.sample_coverage import run_checks as run_checks_sample_coverage

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/paper/ces-revisions-paper.md"
FIGURES = ROOT / "docs/paper/figures.json"
FOREST = ROOT / "docs/paper/forest.png"
RATES_STOP = (
    "an archived collection rate differs from LABSTAT without the owner's ruling "
    "(run `uv run python scripts/first_closing.py check`)"
)


def _rates_stops(inputs: PaperInputs) -> list[str]:
    """`first_closing.py report`'s check; its comparison lines print only on a stop."""
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        stopped = first_closing.check_rates(inputs.collection_rates)
    if not stopped:
        return []
    return [
        RATES_STOP,
        *(line for line in printed.getvalue().splitlines() if "not accepted" in line),
    ]


def _funding_stops(inputs: PaperInputs) -> list[str]:
    """`funding_staffing_long.py report`'s two stops: a failed source check, then a gap."""
    raw = inputs.annual_raw_dir
    keyed = read_funding_table(raw)
    long = read_long_table(raw)
    stops = omb_stops(omb_overlap(long, keyed)) + fte_stops(fte_overlap(long, keyed))
    if stops:
        return stops
    _, gdpdef = read_gdpdef(raw)
    _, ophnfb = read_ophnfb(raw)
    days = inputs.collection_days
    sample = revision_sample(
        absolute_revisions(inputs.panel, days), days, latest_levels(inputs.panel)
    )
    return null_covariates(sample, covariates(long, keyed, gdpdef, ophnfb))


def _coverage_stops(inputs: PaperInputs) -> list[str]:
    """`sample_coverage.py report`'s check, on the final-level panel it filters to."""
    panel = inputs.panel.filter(
        pl.col("source") == "cesvinall",
        pl.col("measure") == "level",
        pl.col("release_stage") == "F",
    )
    sample = sc.revision_sample(inputs.stage_changes, panel, inputs.collection_days)
    return run_checks_sample_coverage(
        inputs.stage_changes, panel, inputs.sample_panel, sample
    )


def stop_messages(inputs: PaperInputs) -> list[str]:
    """Every message of every stage's stop checks, as the stages' own reports run them."""
    return [
        *_rates_stops(inputs),
        *_funding_stops(inputs),
        *run_checks_birth_death(inputs.birth_death, inputs.benchmarks),
        *_coverage_stops(inputs),
    ]


def _relative(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def figures(root: Path = ROOT) -> int:
    try:
        inputs = load_inputs(root)
    except FileNotFoundError as error:
        print(error, file=sys.stderr)
        return 1
    messages = stop_messages(inputs)
    if messages:
        for message in messages:
            print(message, file=sys.stderr)
        return 1
    result = compute_figures(inputs)
    result["inputs"] = {
        _relative(path, root): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in input_paths(root)
    }
    payload = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    FIGURES.parent.mkdir(parents=True, exist_ok=True)
    FIGURES.write_bytes(payload)
    draw_forest(result["headline"], FOREST, hashlib.sha256(payload).hexdigest())
    print(
        f"figures: {len(result['headline'])} headline rows, "
        f"{len(result['figures'])} figures"
    )
    return 0


def render(paper: Path = PAPER, figures_path: Path = FIGURES) -> int:
    try:
        data = json.loads(figures_path.read_text())
        document = paper.read_text()
    except (OSError, ValueError) as error:
        print(f"render: {error}", file=sys.stderr)
        return 1
    texts = render_texts(data["figures"])
    names = quoted_names(document)
    missing = sorted(set(names) - set(texts))
    unused = unused_figures(document, texts)
    for name in missing:
        print(
            f"render: the paper names {name!r}, which the figures lack", file=sys.stderr
        )
    for name in unused:
        print(
            f"render: the figures hold {name!r}, which the paper does not use",
            file=sys.stderr,
        )
    if missing or unused:
        return 1
    try:
        rewritten = replace_figures(document, texts)
    except ValueError as error:
        print(f"render: {error}", file=sys.stderr)
        return 1
    paper.write_text(rewritten)
    print(f"render: {len(names)} spans")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["figures", "render"])
    command = parser.parse_args(argv).command
    return figures() if command == "figures" else render()


if __name__ == "__main__":
    raise SystemExit(main())
