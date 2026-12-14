"""Stage and promote the O11 funding and staffing sources of BLS.

O11 (`specs/completed/ces-revision-drivers-stage-4.md`) needs the BLS volumes of the Department of
Labor's budget justifications, the DOL BLS transition brief and one ALFRED vintage of
`GDPDEF`. `fetch-dol` (network) stages them in the gitignored `data/annual/cache/o11/`,
and `promote` (offline) adds whole groups to `data/annual/raw/` with catalog and
manifest rows. `fetch-alfred` (network) stages one vintage of `GDPDEF` from the FRED API
with the owner's FRED_API_KEY, which no output, file or recorded URL ever holds. dol.gov refuses a User-Agent without a contact address, so `fetch-dol`
sends BLS_CONTACT_EMAIL to dol.gov hosts only (owner's ruling, 2026-12-13), dropping it on
any redirect to another host, and never prints it. No other O11 request carries it.
`annual_sources.py fetch` skips these roles, so it never replaces them.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from urllib.parse import urlencode

import archive_inventory
from annual_sources import (
    PROJECT_ENV,
    load_contact_email,
    read_manifest,
    retrying_download,
    validate_payload,
)
from dotenv import dotenv_values

from ces_revisions.annual import raw
from ces_revisions.annual.funding_tables import SUMMARY_HEADING

STAGING_DIR = raw.CACHE_DIR / "o11"
PROVENANCE = "provenance.csv"
PROVENANCE_COLUMNS = (
    "group",
    "source_id",
    "role",
    "url",
    "file",
    "source_locator",
    "last_modified",
    "fetched_at",
)
CBJ_YEARS = (*range(2011, 2024), 2025, 2026)
BUREAU = "bureau of labor statistics"
DERIVED_SUFFIX = {".pdf": ".txt", ".zip": ".csv", ".json": ".csv"}
FRED_OBSERVATIONS = "https://api.stlouisfed.org/fred/series/observations"
GDPDEF_FIRST = date(1947, 1, 1)
GDPDEF_LAST_AT_LEAST = date(2026, 4, 1)


@dataclass(frozen=True)
class AlfredSeries:
    """One ALFRED series: its catalog role and the quarters its response must hold."""

    series_id: str
    role: str
    first: date
    last_at_least: date


ALFRED_SERIES = {
    "GDPDEF": AlfredSeries(
        "GDPDEF", "price_deflator", GDPDEF_FIRST, GDPDEF_LAST_AT_LEAST
    ),
    "OPHNFB": AlfredSeries(
        "OPHNFB", "productivity_index", date(1947, 1, 1), date(2025, 7, 1)
    ),
}


@dataclass(frozen=True)
class Payload:
    """One source that an O11 network command stages."""

    group: str
    source_id: str
    role: str
    url: str
    file: str
    source_locator: str


def dol_payloads() -> list[Payload]:
    """The 15 CBJ BLS volumes and the transition brief, in fetch order."""
    payloads = [
        Payload(
            group="dol",
            source_id=f"cbj-{year}",
            role="budget_justification",
            url=(
                "https://www.dol.gov/sites/dolgov/files/general/budget/"
                f"{year}/CBJ-{year}-V3-01.pdf"
            ),
            file=f"dol/cbj-{year}-v3-01.pdf",
            source_locator=f"FY{year} BLS budget justification",
        )
        for year in CBJ_YEARS
    ]
    payloads.append(
        Payload(
            group="dol",
            source_id="bls-transition-brief",
            role="transition_brief",
            url=(
                "https://www.dol.gov/sites/dolgov/files/general/foia/"
                "presidential-transition-docs/bls.pdf"
            ),
            file="dol/bls-transition-brief.pdf",
            source_locator="DOL BLS presidential transition brief",
        )
    )
    return payloads


GROUP_PAYLOADS = {"dol": dol_payloads}


def stamp(now: datetime) -> str:
    return now.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def derived(file: str) -> str:
    """The file stored beside a payload: a PDF's text, or a zip's one CSV."""
    path = Path(file)
    return str(path.with_suffix(DERIVED_SUFFIX[path.suffix.lower()]))


def pdf_to_text(pdf: Path) -> Path:
    text = pdf.with_suffix(".txt")
    subprocess.run(["pdftotext", "-layout", str(pdf), str(text)], check=True)
    return text


def validate_cbj_text(text: str) -> None:
    if BUREAU not in text.lower():
        raise ValueError("the text does not name the Bureau of Labor Statistics")
    if not any(SUMMARY_HEADING.match(line) for line in text.splitlines()):
        raise ValueError(
            "the text has no summary table of budget authority and FTE by activity"
        )


def validate_brief_text(text: str) -> None:
    if BUREAU not in text.lower():
        raise ValueError("the text does not name the Bureau of Labor Statistics")
    if "FTE" not in text:
        raise ValueError("the text does not mention FTE")


TEXT_CHECKS = {
    "budget_justification": validate_cbj_text,
    "transition_brief": validate_brief_text,
}


def staged_rows(staging: Path) -> list[dict[str, str]]:
    path = staging / PROVENANCE
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def record(staging: Path, row: dict[str, str]) -> None:
    path = staging / PROVENANCE
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, PROVENANCE_COLUMNS, lineterminator="\n")
        if new:
            writer.writeheader()
        writer.writerow(row)


def refuse(staging: Path, payload: Payload, body: bytes | None, reason: str) -> int:
    """Keep a failed payload apart for reading, and report it."""
    for path in (
        staging / "raw" / payload.file,
        staging / "raw" / derived(payload.file),
    ):
        path.unlink(missing_ok=True)
    if body is not None:
        unvouched = staging / "unvouched" / payload.file
        unvouched.parent.mkdir(parents=True, exist_ok=True)
        unvouched.write_bytes(body)
    print(f"{payload.url}: {reason}", file=sys.stderr)
    return 1


def committed_sources(raw_dir: Path) -> set[str]:
    """The source ids and files already in `raw_dir`, which no fetch requests again."""
    catalog = raw_dir / raw.SOURCE_CATALOG
    rows = []
    if catalog.exists():
        with catalog.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
    files = {row["file"] for row in rows} | {
        str(path.relative_to(raw_dir)) for path in raw_dir.rglob("*") if path.is_file()
    }
    return {row["source_id"] for row in rows} | files


def fetch_dol(now: datetime, staging: Path = STAGING_DIR) -> int:
    """Stage each dol.gov payload not yet staged or committed; stop at the first failure."""
    if shutil.which("pdftotext") is None:
        print("pdftotext (poppler) is required: brew install poppler", file=sys.stderr)
        return 1
    contact = load_contact_email()
    if contact is None:
        print("dol.gov needs BLS_CONTACT_EMAIL (pass --env-file)", file=sys.stderr)
        return 1
    done = {row["source_id"] for row in staged_rows(staging)}
    committed = committed_sources(raw.RAW_DIR)
    for payload in dol_payloads():
        if payload.source_id in done or committed & {payload.source_id, payload.file}:
            continue
        try:
            body, last_modified = retrying_download(
                payload.url, contact, hosts=archive_inventory.is_dol_host
            )
        except RuntimeError as error:
            return refuse(staging, payload, None, str(error))
        try:
            validate_payload(payload.url, body)
            target = staging / "raw" / payload.file
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)
            text = pdf_to_text(target)
            TEXT_CHECKS[payload.role](text.read_text(encoding="utf-8"))
        except (ValueError, subprocess.CalledProcessError) as error:
            return refuse(staging, payload, body, str(error))
        record(
            staging,
            asdict(payload)
            | {"last_modified": last_modified, "fetched_at": stamp(now)},
        )
    return 0


def load_fred_key(env_file: Path = PROJECT_ENV) -> str | None:
    """The owner's FRED API key; an exported value wins. Never print or store it."""
    value = os.environ.get("FRED_API_KEY")
    if value is None:
        value = dotenv_values(env_file).get("FRED_API_KEY") or ""
    return value.strip() or None


def alfred_url(vintage: date, series: str = "GDPDEF") -> str:
    """The recorded address of one vintage of a series: it names no API key."""
    day = vintage.isoformat()
    query = {
        "series_id": ALFRED_SERIES[series].series_id,
        "realtime_start": day,
        "realtime_end": day,
        "file_type": "json",
    }
    return f"{FRED_OBSERVATIONS}?{urlencode(query)}"


def alfred_source(vintage: date, series: str = "GDPDEF") -> Payload:
    day = vintage.isoformat()
    name = series.lower()
    return Payload(
        group="alfred",
        source_id=f"{name}-{day}",
        role=ALFRED_SERIES[series].role,
        url=alfred_url(vintage, series),
        file=f"alfred/{name}-{day}.json",
        source_locator=f"{series}, ALFRED vintage {day}",
    )


def _next_quarter(quarter: date) -> date:
    if quarter.month == 10:
        return date(quarter.year + 1, 1, 1)
    return date(quarter.year, quarter.month + 3, 1)


def alfred_csv(body: bytes, vintage: date, series: str = "GDPDEF") -> str:
    """The CSV of one FRED response: every quarter of the series as of `vintage`.

    `ValueError` unless the response is that vintage in levels, with one numeric value for
    each quarter from the series' first quarter through at least its last required one.
    """
    bounds = ALFRED_SERIES[series]
    try:
        response = json.loads(body)
    except ValueError as error:
        raise ValueError("the response is not JSON") from error
    day = vintage.isoformat()
    if (response.get("realtime_start"), response.get("realtime_end")) != (day, day):
        raise ValueError(f"the response is not the {day} vintage")
    if response.get("units") != "lin":
        raise ValueError("the response is not in levels")
    observations = response.get("observations") or []
    if response.get("count") != len(observations):
        raise ValueError("the response is not complete")
    lines = [f"observation_date,{series}_{vintage:%Y%m%d}"]
    expected = bounds.first
    for observation in observations:
        if observation.get("realtime_start") != day:
            raise ValueError(f"an observation is not of the {day} vintage")
        if observation.get("date") != expected.isoformat():
            raise ValueError(f"the quarter {expected} is missing")
        value = observation.get("value", "")
        try:
            float(value)
        except ValueError as error:
            raise ValueError(f"no value for {expected}") from error
        lines.append(f"{expected},{value}")
        expected = _next_quarter(expected)
    if len(lines) == 1 or expected <= bounds.last_at_least:
        raise ValueError(f"the series ends before {bounds.last_at_least}")
    return "\n".join(lines) + "\n"


def fetch_alfred(
    vintage: date,
    now: datetime,
    staging: Path = STAGING_DIR,
    series: str = "GDPDEF",
) -> int:
    """Stage one vintage of a series and its CSV, keeping the API key out of every record."""
    key = load_fred_key()
    if key is None:
        print("the FRED API needs FRED_API_KEY (pass --env-file)", file=sys.stderr)
        return 1
    payload = alfred_source(vintage, series)
    done = {row["source_id"] for row in staged_rows(staging)}
    if payload.source_id in done or committed_sources(raw.RAW_DIR) & {
        payload.source_id,
        payload.file,
    }:
        return 0
    try:
        body, last_modified = retrying_download(
            f"{payload.url}&{urlencode({'api_key': key})}", ""
        )
    except Exception as error:  # noqa: BLE001 - any error text may hold the key
        return refuse(
            staging, payload, None, f"download failed ({type(error).__name__})"
        )
    if key.encode() in body:
        return refuse(staging, payload, None, "the response repeats the API key")
    try:
        text = alfred_csv(body, vintage, series)
    except ValueError as error:
        return refuse(staging, payload, body, str(error))
    target = staging / "raw" / payload.file
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body)
    (staging / "raw" / derived(payload.file)).write_text(text, encoding="utf-8")
    record(
        staging,
        asdict(payload) | {"last_modified": last_modified, "fetched_at": stamp(now)},
    )
    return 0


def promote(
    groups: list[str],
    now: datetime,
    staging: Path = STAGING_DIR,
    raw_dir: Path = raw.RAW_DIR,
) -> int:
    """Add whole staged groups to `raw_dir`, refusing any gap or overwrite."""
    rows = [row for row in staged_rows(staging) if row["group"] in groups]
    problems = []
    for group in groups:
        staged_ids = {row["source_id"] for row in rows if row["group"] == group}
        expected = (
            {payload.source_id for payload in GROUP_PAYLOADS[group]()}
            if group in GROUP_PAYLOADS
            else staged_ids
        )
        if not staged_ids or expected - staged_ids:
            missing = sorted(expected - staged_ids) or [group]
            problems.append(f"{group}: not staged: {', '.join(missing)}")
    catalog_path = raw_dir / raw.SOURCE_CATALOG
    with catalog_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        columns = list(reader.fieldnames or [])
        catalogued = list(reader)
    known_ids = {row["source_id"] for row in catalogued}
    known_files = {row["file"] for row in catalogued}
    for row in rows:
        for file in (row["file"], derived(row["file"])):
            if not (staging / "raw" / file).is_file():
                problems.append(f"{row['source_id']}: {file} is not staged")
            if (raw_dir / file).exists():
                problems.append(f"{file} already exists in {raw_dir}")
        if row["source_id"] in known_ids or row["file"] in known_files:
            problems.append(f"{row['source_id']} is already catalogued")
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    stamps = {}
    for row in rows:
        for file in (row["file"], derived(row["file"])):
            target = raw_dir / file
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(staging / "raw" / file, target)
            stamps[file] = row["fetched_at"]
    with catalog_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, columns, lineterminator="\n")
        for row in rows:
            writer.writerow(
                {column: "" for column in columns}
                | {key: row[key] for key in ("source_id", "role", "url", "file")}
                | {"status": "available", "source_locator": row["source_locator"]}
            )
    manifest = raw_dir / raw.MANIFEST
    frame = raw.manifest_frame(
        raw_dir, fetched_at=stamp(now), previous=read_manifest(manifest)
    )
    frame = frame.with_columns(
        frame["file"]
        .replace_strict(stamps, default=frame["fetched_at"])
        .alias("fetched_at")
    )
    frame.write_csv(manifest)
    print(f"promoted {len(rows)} payloads in {', '.join(groups)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fetch-dol", help="network: stage the CBJs and the brief")
    alfred_parser = commands.add_parser(
        "fetch-alfred", help="network: stage one vintage of an ALFRED series"
    )
    alfred_parser.add_argument("--vintage", type=date.fromisoformat, required=True)
    alfred_parser.add_argument(
        "--series", choices=sorted(ALFRED_SERIES), default="GDPDEF"
    )
    promote_parser = commands.add_parser("promote", help="offline: promote groups")
    promote_parser.add_argument("groups", nargs="+", choices=["dol", "alfred", "opm"])
    arguments = parser.parse_args(argv)
    now = datetime.now(UTC)
    if arguments.command == "fetch-dol":
        return fetch_dol(now)
    if arguments.command == "fetch-alfred":
        if arguments.series == "GDPDEF":
            return fetch_alfred(arguments.vintage, now)
        return fetch_alfred(arguments.vintage, now, series=arguments.series)
    return promote(arguments.groups, now)


if __name__ == "__main__":
    raise SystemExit(main())
