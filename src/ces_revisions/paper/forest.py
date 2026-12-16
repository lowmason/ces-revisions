"""The forest plot: every headline row's interval in percent of its mean revision."""

from pathlib import Path

from ces_revisions.paper.headline import BOUNDED_PERCENT, TIGHT_PERCENT

FIGURES_HASH_KEY = "figures_sha256"
# An interval wider than this is cut at the edge and ends in an arrow.
CLIP_PERCENT = 300.0
ROW_HEIGHT = 0.2
# Okabe-Ito colors: blue for an interval that holds zero, vermillion for one that does not.
HOLDS_ZERO_COLOR = "#0072B2"
EXCLUDES_ZERO_COLOR = "#D55E00"
OUTER_BAND_COLOR = "#E8E8E8"
INNER_BAND_COLOR = "#C8C8C8"
XLABEL = (
    "95% interval in percent of the row's mean absolute revision\n"
    "(scale-model rows: percent off a ratio of one)\n"
    f"(cut at ±{CLIP_PERCENT:.0f}%, arrows mark a cut end)"
)


def row_label(row: dict) -> str:
    return f"{row['driver']} / {row['series']}"


def _layout(rows: list[dict]) -> list[tuple[str, dict | None]]:
    """Top to bottom: an outcome header, then that outcome's rows in their given order."""
    outcomes: dict[str, list[dict]] = {}
    for row in rows:
        outcomes.setdefault(row["outcome"], []).append(row)
    return [
        item
        for outcome, members in outcomes.items()
        for item in [(outcome, None), *((outcome, row) for row in members)]
    ]


def build_forest(rows: list[dict]):
    """The one-panel figure. Artifacts carry a `gid` so a test can read them back."""
    from matplotlib.collections import LineCollection
    from matplotlib.figure import Figure
    from matplotlib.lines import Line2D

    layout = _layout(rows)
    figure = Figure(figsize=(9, 1.2 + ROW_HEIGHT * len(layout)))
    axes = figure.subplots()
    axes.axvspan(
        -BOUNDED_PERCENT, BOUNDED_PERCENT, color=OUTER_BAND_COLOR, zorder=0, gid="band"
    )
    axes.axvspan(
        -TIGHT_PERCENT, TIGHT_PERCENT, color=INNER_BAND_COLOR, zorder=0, gid="band"
    )
    axes.axvline(0, color="black", linewidth=0.8, zorder=1)

    segments: dict[bool, list] = {True: [], False: []}
    clipped: dict[str, list] = {"low": [], "high": []}
    labels = []
    for position, (outcome, row) in enumerate(layout):
        if row is None:
            labels.append(outcome)
            continue
        labels.append(row_label(row))
        low, high = row["low_percent"], row["high_percent"]
        segments[bool(row["excludes_zero"])].append(
            [
                (max(low, -CLIP_PERCENT), position),
                (min(high, CLIP_PERCENT), position),
            ]
        )
        if low < -CLIP_PERCENT:
            clipped["low"].append((-CLIP_PERCENT, position))
        if high > CLIP_PERCENT:
            clipped["high"].append((CLIP_PERCENT, position))

    for excludes, color, gid in (
        (False, HOLDS_ZERO_COLOR, "intervals-hold-zero"),
        (True, EXCLUDES_ZERO_COLOR, "intervals-exclude-zero"),
    ):
        axes.add_collection(
            LineCollection(
                segments[excludes], colors=color, linewidths=2.2, zorder=3, gid=gid
            )
        )
    for side, marker in (("low", "<"), ("high", ">")):
        points = clipped[side]
        if points:
            axes.scatter(
                [x for x, _ in points],
                [y for _, y in points],
                marker=marker,
                color="black",
                s=22,
                zorder=4,
                gid=f"clipped-{side}",
            )

    axes.set_xlim(-CLIP_PERCENT * 1.05, CLIP_PERCENT * 1.05)
    axes.set_ylim(len(layout) - 0.5, -0.5)
    axes.set_yticks(range(len(layout)), labels, fontsize=6)
    headers = {outcome for outcome, row in layout if row is None}
    for tick, label in zip(axes.get_yticklabels(), labels, strict=True):
        if label in headers:
            tick.set_fontweight("bold")
    axes.set_xlabel(XLABEL, fontsize=8)
    axes.tick_params(axis="x", labelsize=8)
    axes.grid(axis="x", color="white", linewidth=0.5, zorder=2)
    axes.legend(
        handles=[
            Line2D([], [], color=HOLDS_ZERO_COLOR, linewidth=2.2, label="holds zero"),
            Line2D(
                [],
                [],
                color=EXCLUDES_ZERO_COLOR,
                linewidth=2.2,
                label="excludes zero",
            ),
            Line2D(
                [],
                [],
                color=INNER_BAND_COLOR,
                linewidth=8,
                label=f"within ±{TIGHT_PERCENT:.0f}% (tight)",
            ),
            Line2D(
                [],
                [],
                color=OUTER_BAND_COLOR,
                linewidth=8,
                label=f"within ±{BOUNDED_PERCENT:.0f}% (bounded)",
            ),
        ],
        loc="lower right",
        fontsize=7,
        framealpha=0.95,
    )
    figure.tight_layout()
    return figure


def draw_forest(rows: list[dict], out: Path, figures_sha256: str) -> None:
    """Draw the plot to `out` with the hash of the figures file in its PNG text."""
    build_forest(rows).savefig(
        out, dpi=150, metadata={FIGURES_HASH_KEY: figures_sha256}
    )


def read_figures_hash(png: Path) -> str:
    from PIL import Image

    with Image.open(png) as image:
        return image.text[FIGURES_HASH_KEY]
