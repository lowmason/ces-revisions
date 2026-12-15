"""Stage and promote the O12 long-history funding and staffing sources of BLS.

O12 (`specs/completed/ces-revision-drivers-stage-11.md`) keys BLS's funding and staffing back to
fiscal 1979 from five groups of documents: OMB's Public Budget Database, the
appropriations acts, the early and the later Budget Appendix editions with Goldberg and
Moye's history, and two DOL budget justifications. `fetch GROUP` (network) stages one
group in the gitignored `data/annual/cache/o12/`, and `promote GROUP...` (offline) adds
whole groups to `data/annual/raw/` with catalog and manifest rows.

A payload at or below `WHOLE_LIMIT_BYTES` is staged whole. A larger PDF is cut to the
pages that hold the keyed values, the OMB CSV to its header and its BLS row, and a larger
HTML file stops the run. Each cut gets a row of the register `extracts.csv`, which names
the full document's URL, SHA-256 and size and what was taken. Only dol.gov requests carry
BLS_CONTACT_EMAIL (owner's ruling, 2026-12-13); every other request sends none.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path

import archive_inventory
from annual_sources import (
    load_contact_email,
    read_manifest,
    retrying_download,
    validate_payload,
)
from funding_sources import (
    PROVENANCE,
    committed_sources,
    pdf_to_text,
    staged_rows,
    stamp,
)

from ces_revisions.annual import raw

STAGING_DIR = raw.CACHE_DIR / "o12"
EXTRACTS = "extracts.csv"
EXTRACT_COLUMNS = ("file", "source_url", "source_sha256", "source_bytes", "taken")
WHOLE_LIMIT_BYTES = 5_000_000
GROUPS = ("omb", "statutes", "early-appendix", "later-appendix", "cbj")
PROVENANCE_COLUMNS = (
    "group",
    "source_id",
    "role",
    "url",
    "file",
    "source_locator",
    "last_modified",
    "fetched_at",
    "source_sha256",
    "source_bytes",
    "taken",
)
POPPLER_TOOLS = ("pdftotext", "pdfseparate", "pdfunite")
BUREAU = "labor statistics"
# BLS Salaries and Expenses, matched on its digits alone: FRASER's OCR garbles the
# bureau's name on some scans and spaces the code out, as "1 6 -0 2 0 0 -0 -1 -5 0 5"
# (controller's ruling, 2026-12-14).
ACCOUNT_DIGITS = re.sub(r"\D", "", "16-0200-0-1-505")
HISTORY_HEADING = "APPROPRIATION HISTORY"
# BLS Salaries and Expenses in OMB's budauth.csv, codes as printed (zero-padded).
OMB_CODES = {
    "Agency Code": "012",
    "Bureau Code": "20",
    "Account Code": "0200",
    "Treasury Agency Code": "16",
}
OMB_TAKEN = "row 012-20-0200-16"
OMB_COMMIT = "b97742cb07ee5e14c150aad4003d45c951905b5e"
GOVINFO = "https://www.govinfo.gov/content/pkg"
FRASER = "https://fraser.stlouisfed.org/files/docs/publications"
BLS_SCHEDULE = "Bureau of Labor Statistics, Salaries and Expenses (16-0200-0-1-505)"
# The FY1990 Budget has no BLS schedule: its table names the BLS line on two pages.
BUD1990_LOCATOR = (
    "Budget by Agency and Account table: p. 9-116 (Unemployment trust fund line) "
    "and p. 9-118 (PDF pages 491 and 493), Bureau of Labor Statistics"
)


@dataclass(frozen=True)
class Document:
    """One O12 source: where it is fetched from and which PDF pages hold its values."""

    source_id: str
    group: str
    role: str
    url: str
    file: str
    source_locator: str
    pages: tuple[int, ...] = ()


# Statutes: id, volume, first page of the PDF, the BLS paragraph's Statutes page and
# its PDF pages (the paragraph's page and the next).
STATUTES = (
    ("PL98-139", 97, 871, "877", (7, 8)),
    ("PL98-396", 98, 1369, "1391", (23, 24)),
    ("PL98-619", 98, 3305, "3310", (6, 7)),
    ("PL99-178", 99, 1102, "1108", (7, 8)),
    ("PL100-202", 101, 1329, "1329-262", (263, 264)),
    ("PL100-436", 102, 1680, "1686", (7, 8)),
    ("PL101-166", 103, 1159, "1164", (6, 7)),
    ("PL101-517", 104, 2190, "2196", (7, 8)),
    ("PL102-170", 105, 1107, "1113", (7, 8)),
    ("PL102-394", 106, 1792, "1798", (7, 8)),
    ("PL103-112", 107, 1082, "1088", (7, 8)),
    ("PL103-333", 108, 2539, "2546", (8, 9)),
)

# Early Appendix and Budget editions: id, FRASER path or govinfo URL, PDF pages.
EARLY_EDITIONS = (
    *(
        (f"APP{year}", f"usbapp/bus_app_{year}.pdf", pages)
        for year, pages in (
            (1981, (659,)),
            (1982, (666,)),
            (1983, (609,)),
            # Page 577 holds the Personnel Summary; the heading and the account
            # code are on page 576 (controller's ruling, 2026-12-14).
            (1984, (576, 577)),
            (1985, (550,)),
            (1986, (577,)),
            (1987, (689,)),
            (1988, (563,)),
        )
    ),
    ("APP1989", "usbapp/bus_app_1989.pdf", (554, 555)),
    ("APP1990", "usbapp/bus_app_1990.pdf", (593,)),
    ("BUD1990", "usbudget/bus_1990.pdf", (491, 493)),
    ("BUD1991", "usbudget/bus_1991_sec2.pdf", (890,)),
    ("BUD1992", "usbudget/bus_1992_sec5.pdf", (838,)),
    ("BUD1993", "usbudget/bus_1993_sec5.pdf", (694, 695)),
    ("BUD1994", "usbudget/bus_1994_sec2.pdf", (803,)),
    ("APP1995", "usbapp/bus_app_1995.pdf", (631,)),
    ("APP1996", "usbapp/1996/BUDGET-1996-APP-018.pdf", (19,)),
    *(
        (
            f"APP{year}",
            f"{GOVINFO}/BUDGET-{year}-APP/html/BUDGET-{year}-APP-1-14.htm",
            (),
        )
        for year in range(1997, 2001)
    ),
)

# Later Appendix editions: the DOL chapter's part number on govinfo, and the PDF pages
# of the BLS schedule and its Employment Summary where govinfo has no text version.
LATER_PART = {
    **dict.fromkeys(range(2001, 2004), 14),
    **dict.fromkeys(range(2004, 2010), 15),
    **dict.fromkeys(range(2010, 2014), 16),
    **dict.fromkeys(range(2014, 2016), 15),
    **dict.fromkeys(range(2016, 2019), 16),
}
# The PDF pages of each justification's Amounts Available for Obligation, Summary
# Budget Authority and FTE by Activity, and Appropriation History tables.
CBJ_PAGES = {2008: (8, 10, 12), 2009: (6, 9, 18)}
LATER_PDF_PAGES = {2009: (26, 27), 2010: (23, 24), 2011: (29, 30), 2012: (30, 31)}


def _statutes() -> list[Document]:
    documents = [
        Document(
            source_id=source_id,
            group="statutes",
            role="statute",
            url=f"{GOVINFO}/STATUTE-{volume}/pdf/STATUTE-{volume}-Pg{first}.pdf",
            file=f"govinfo/{source_id.lower()}.pdf",
            source_locator=f"{volume} Stat. {page}, BLS Salaries and expenses paragraph",
            pages=pages,
        )
        for source_id, volume, first, page, pages in STATUTES
    ]
    documents.append(
        Document(
            source_id="PL104-134",
            group="statutes",
            role="statute",
            url=f"{GOVINFO}/PLAW-104publ134/html/PLAW-104publ134.htm",
            file="govinfo/pl104-134.htm",
            source_locator="110 Stat. 1321-218, BLS Salaries and expenses paragraph",
        )
    )
    return documents


def _early_appendix() -> list[Document]:
    documents = []
    for source_id, where, pages in EARLY_EDITIONS:
        year = source_id[-4:]
        if where.startswith("https://"):
            url, file = where, f"govinfo/app-{year}.htm"
        else:
            kind = "bud" if source_id.startswith("BUD") else "app"
            url, file = f"{FRASER}/{where}", f"fraser/{kind}-{year}.pdf"
        locator = BLS_SCHEDULE
        if source_id == "BUD1990":
            locator = BUD1990_LOCATOR
        elif pages:
            locator += ", PDF page " + ", ".join(str(page) for page in pages)
        documents.append(
            Document(
                source_id,
                "early-appendix",
                "budget_appendix",
                url,
                file,
                locator,
                pages,
            )
        )
    documents.append(
        Document(
            source_id="GM85",
            group="early-appendix",
            role="bureau_history",
            url=f"{FRASER}/bls/bls_2235_1985.pdf",
            file="fraser/gm85.pdf",
            source_locator=(
                "Goldberg and Moye (1985), Table 7, Funding for Bureau of Labor "
                "Statistics, 1966-85, with its footnote 1, PDF page 273"
            ),
            pages=(273,),
        )
    )
    return documents


def _later_appendix() -> list[Document]:
    documents = []
    for year, part in LATER_PART.items():
        granule = f"BUDGET-{year}-APP-1-{part}"
        pages = LATER_PDF_PAGES.get(year, ())
        if pages:
            url = f"{GOVINFO}/BUDGET-{year}-APP/pdf/{granule}.pdf"
            file = f"govinfo/app-{year}.pdf"
            locator = f"{BLS_SCHEDULE}, PDF pages {pages[0]}-{pages[-1]}"
        else:
            url = f"{GOVINFO}/BUDGET-{year}-APP/html/{granule}.htm"
            file = f"govinfo/app-{year}.htm"
            locator = BLS_SCHEDULE
        documents.append(
            Document(
                f"APP{year}",
                "later-appendix",
                "budget_appendix",
                url,
                file,
                locator,
                pages,
            )
        )
    return documents


def _cbj() -> list[Document]:
    return [
        Document(
            source_id=f"CBJ{year}",
            group="cbj",
            role="budget_justification_history",
            url=(
                "https://www.dol.gov/sites/dolgov/files/general/budget/"
                f"{year}/CBJ-{year}-V3-01.pdf"
            ),
            file=f"dol/cbj-{year}-v3-01.pdf",
            source_locator=f"FY{year} BLS budget justification, Appropriation History",
            pages=pages,
        )
        for year, pages in CBJ_PAGES.items()
    ]


def _omb() -> list[Document]:
    return [
        Document(
            source_id="OMB17",
            group="omb",
            role="budget_database",
            url=(
                "https://raw.githubusercontent.com/WhiteHouse/budgetdata/"
                f"{OMB_COMMIT}/data/budauth.csv"
            ),
            file="omb/budauth-fy2017.csv",
            source_locator=(
                "OMB Public Budget Database, FY2017 edition, budauth.csv, row "
                "012-20-0200-16 (BLS Salaries and Expenses)"
            ),
        )
    ]


GROUP_DOCUMENTS = {
    "omb": _omb,
    "statutes": _statutes,
    "early-appendix": _early_appendix,
    "later-appendix": _later_appendix,
    "cbj": _cbj,
}


def documents(group: str) -> list[Document]:
    """The documents of one group, in fetch order."""
    return GROUP_DOCUMENTS[group]()


def derived(file: str) -> str | None:
    """The text stored beside a PDF or an HTML file; a CSV has none."""
    path = Path(file)
    if path.suffix.lower() in {".pdf", ".htm"}:
        return str(path.with_suffix(".txt"))
    return None


class _TextParser(HTMLParser):
    BLOCKS = frozenset(
        {
            "p",
            "div",
            "br",
            "pre",
            "tr",
            "li",
            "table",
            "h1",
            "h2",
            "h3",
            "h4",
            "h5",
            "h6",
            "title",
            "body",
            "head",
            "html",
        }
    )
    SKIPPED = frozenset({"script", "style"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skipping = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in self.SKIPPED:
            self.skipping += 1
        elif tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIPPED:
            self.skipping = max(0, self.skipping - 1)
        elif tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skipping:
            self.parts.append(data)


def html_to_text(body: bytes) -> str:
    """The text of an HTML page, scripts and styles dropped, one line per block."""
    parser = _TextParser()
    parser.feed(body.decode("utf-8", errors="replace"))
    parser.close()
    lines = [line.rstrip() for line in "".join(parser.parts).splitlines()]
    return "".join(f"{line}\n" for line in lines if line.strip())


def extract_pages(pdf: Path, pages: tuple[int, ...], out: Path) -> None:
    """Write the listed pages of `pdf`, in order, to `out`."""
    with tempfile.TemporaryDirectory(prefix="o12-pages-") as directory:
        singles = []
        for page in pages:
            single = Path(directory) / f"page-{page}.pdf"
            subprocess.run(
                [
                    "pdfseparate",
                    "-f",
                    str(page),
                    "-l",
                    str(page),
                    str(pdf),
                    str(single),
                ],
                check=True,
            )
            singles.append(str(single))
        subprocess.run(["pdfunite", *singles, str(out)], check=True)


def omb_row(body: bytes) -> bytes:
    """The header line and the one BLS Salaries and Expenses row of `budauth.csv`."""
    lines = body.splitlines(keepends=True)
    header = next(csv.reader([lines[0].decode("utf-8")]))
    columns = {name: header.index(name) for name in OMB_CODES}
    matches = []
    for line in lines[1:]:
        fields = next(csv.reader([line.decode("utf-8")]), [])
        if fields and all(
            fields[index] == OMB_CODES[name] for name, index in columns.items()
        ):
            matches.append(line)
    if len(matches) != 1:
        raise ValueError(
            f"expected one BLS Salaries and Expenses row, found {len(matches)}"
        )
    return lines[0] + matches[0]


def check_text(document: Document, text: str) -> None:
    """`ValueError` unless the text names BLS or its account code, and a justification
    its history table."""
    if BUREAU not in text.lower() and ACCOUNT_DIGITS not in re.sub(r"\D", "", text):
        raise ValueError(
            "the text names neither the Bureau of Labor Statistics nor 16-0200-0-1-505"
        )
    if document.role == "budget_justification_history" and not any(
        line.strip() == HISTORY_HEADING for line in text.splitlines()
    ):
        raise ValueError(f"the text has no line {HISTORY_HEADING}")


def _record(staging: Path, row: dict[str, str]) -> None:
    path = staging / PROVENANCE
    new = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, PROVENANCE_COLUMNS, lineterminator="\n")
        if new:
            writer.writeheader()
        writer.writerow(row)


def _refuse(staging: Path, document: Document, body: bytes | None, reason: str) -> int:
    """Keep a failed payload apart for reading, and report it."""
    for file in (document.file, derived(document.file)):
        if file is not None:
            (staging / "raw" / file).unlink(missing_ok=True)
    if body is not None:
        unvouched = staging / "unvouched" / document.file
        unvouched.parent.mkdir(parents=True, exist_ok=True)
        unvouched.write_bytes(body)
    print(f"{document.url}: {reason}", file=sys.stderr)
    return 1


def _stage(staging: Path, document: Document, body: bytes) -> str:
    """Write the payload or its cut to `staging`, with its text; return what was taken."""
    target = staging / "raw" / document.file
    target.parent.mkdir(parents=True, exist_ok=True)
    suffix = target.suffix.lower()
    if len(body) <= WHOLE_LIMIT_BYTES:
        target.write_bytes(body)
        taken = "whole"
    elif suffix == ".pdf" and not document.pages:
        raise ValueError(
            f"the PDF is {len(body)} bytes, above {WHOLE_LIMIT_BYTES}, and lists no "
            "pages to take: it needs the owner"
        )
    elif suffix == ".pdf":
        with tempfile.TemporaryDirectory(prefix="o12-full-") as directory:
            full = Path(directory) / "full.pdf"
            full.write_bytes(body)
            extract_pages(full, document.pages, target)
        taken = "pages " + ",".join(str(page) for page in document.pages)
    elif suffix == ".csv":
        target.write_bytes(omb_row(body))
        taken = OMB_TAKEN
    else:
        raise ValueError(
            f"the payload is {len(body)} bytes, above {WHOLE_LIMIT_BYTES}: "
            "an HTML file this large needs the owner"
        )
    if suffix == ".pdf":
        text = pdf_to_text(target).read_text(encoding="utf-8")
    elif suffix == ".htm":
        text = html_to_text(target.read_bytes())
        (staging / "raw" / derived(document.file)).write_text(text, encoding="utf-8")
    else:
        text = target.read_bytes().decode("utf-8", errors="replace")
    check_text(document, text)
    return taken


def fetch(group: str, now: datetime, staging: Path = STAGING_DIR) -> int:
    """Stage each document of `group` not yet staged or committed; stop at a failure."""
    missing = [tool for tool in POPPLER_TOOLS if shutil.which(tool) is None]
    if missing:
        print(
            f"{', '.join(missing)} (poppler) is required: brew install poppler",
            file=sys.stderr,
        )
        return 1
    contact = ""
    if group == "cbj":
        contact = load_contact_email()
        if contact is None:
            print("dol.gov needs BLS_CONTACT_EMAIL (pass --env-file)", file=sys.stderr)
            return 1
    done = {row["source_id"] for row in staged_rows(staging)}
    committed = committed_sources(raw.RAW_DIR)
    for document in documents(group):
        if document.source_id in done or committed & {
            document.source_id,
            document.file,
        }:
            continue
        try:
            body, last_modified = retrying_download(
                document.url, contact, hosts=archive_inventory.is_dol_host
            )
        except RuntimeError as error:
            return _refuse(staging, document, None, str(error))
        try:
            validate_payload(document.url, body)
            taken = _stage(staging, document, body)
        except (ValueError, subprocess.CalledProcessError) as error:
            return _refuse(staging, document, body, str(error))
        _record(
            staging,
            {
                "group": document.group,
                "source_id": document.source_id,
                "role": document.role,
                "url": document.url,
                "file": document.file,
                "source_locator": document.source_locator,
                "last_modified": last_modified,
                "fetched_at": stamp(now),
                "source_sha256": hashlib.sha256(body).hexdigest(),
                "source_bytes": str(len(body)),
                "taken": taken,
            },
        )
    return 0


def _files(row: dict[str, str]) -> list[str]:
    return [file for file in (row["file"], derived(row["file"])) if file is not None]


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
        missing = [
            d.source_id for d in documents(group) if d.source_id not in staged_ids
        ]
        if missing:
            problems.append(f"{group}: not staged: {', '.join(missing)}")
    catalog_path = raw_dir / raw.SOURCE_CATALOG
    with catalog_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        columns = list(reader.fieldnames or [])
        catalogued = list(reader)
    known_ids = {row["source_id"] for row in catalogued}
    known_files = {row["file"] for row in catalogued}
    for row in rows:
        for file in _files(row):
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
        for file in _files(row):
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
    cuts = [row for row in rows if row["taken"] != "whole"]
    if cuts:
        register = raw_dir / EXTRACTS
        new = not register.exists()
        with register.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, EXTRACT_COLUMNS, lineterminator="\n")
            if new:
                writer.writeheader()
            for row in cuts:
                writer.writerow(
                    {
                        "file": row["file"],
                        "source_url": row["url"],
                        "source_sha256": row["source_sha256"],
                        "source_bytes": row["source_bytes"],
                        "taken": row["taken"],
                    }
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
    print(f"promoted {len(rows)} documents in {', '.join(groups)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    fetch_parser = commands.add_parser("fetch", help="network: stage one group")
    fetch_parser.add_argument("group", choices=GROUPS)
    promote_parser = commands.add_parser("promote", help="offline: promote groups")
    promote_parser.add_argument("groups", nargs="+", choices=GROUPS)
    arguments = parser.parse_args(argv)
    now = datetime.now(UTC)
    if arguments.command == "fetch":
        return fetch(arguments.group, now)
    return promote(arguments.groups, now)


if __name__ == "__main__":
    raise SystemExit(main())
