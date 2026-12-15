"""Tests for the O12 fetch and promote commands of `scripts/funding_sources_long.py`."""

from __future__ import annotations

import csv
import dataclasses
import hashlib
import tempfile
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import archive_inventory
import funding_sources_long as long
import pytest

from ces_revisions.annual import raw
from ces_revisions.annual.funding_tables_long import HISTORY_SOURCE_ROLES

NOW = datetime(2026, 12, 14, 12, tzinfo=UTC)
CONTACT = "someone@example.org"
TEXT = "U.S. Department of Labor\nBUREAU OF LABOR STATISTICS\nSalaries and expenses\n"
CBJ_TEXT = "Bureau of Labor Statistics\n  APPROPRIATION HISTORY\n"
EXTRACT = b"%PDF-1.7 extracted pages"
LAST_MODIFIED = "Wed, 01 Oct 2025 00:00:00 GMT"
OMB_HEADER = (
    b"Agency Code,Agency Name,Bureau Code,Bureau Name,Account Code,Account Name,"
    b"Treasury Agency Code,Subfunction Code,1979,1980\r\n"
)
OMB_BLS = (
    b"012,Department of Labor,20,Bureau of Labor Statistics,0200,"
    b'Salaries and Expenses,16,505,"94,752","102,890"\r\n'
)
OMB_OTHER = (
    b"012,Department of Labor,20,Bureau of Labor Statistics,0201,"
    b'Other account,16,505,"1,000","2,000"\r\n'
)
OMB_OTHER_AGENCY = (
    b"013,Department of Other,20,Bureau of Labor Statistics,0200,"
    b'Salaries and Expenses,16,505,"5","6"\r\n'
)


def _pdf(size: int) -> bytes:
    return b"%PDF-" + b"x" * (size - 5)


def _html(size: int) -> bytes:
    start = b"<html><body><p>Bureau of Labor Statistics</p>"
    return start + b" " * (size - len(start) - 7) + b"</html>"


class FakeSource:
    """Answers each URL with a body, gives PDF text, and records each request."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, raw_dir: Path | None = None):
        empty = Path(tempfile.mkdtemp(prefix="o12-raw-"))
        monkeypatch.setattr(raw, "RAW_DIR", empty if raw_dir is None else raw_dir)
        self.bodies: dict[str, bytes] = {}
        self.texts: dict[str, str] = {}
        self.requests: list[tuple[str, str, object]] = []
        self.extracts: list[tuple[bytes, tuple[int, ...]]] = []
        monkeypatch.setattr(long, "retrying_download", self.download)
        monkeypatch.setattr(long, "load_contact_email", lambda: CONTACT)
        monkeypatch.setattr(long, "pdf_to_text", self.pdf_to_text)
        monkeypatch.setattr(long, "extract_pages", self.extract_pages)
        monkeypatch.setattr(long.shutil, "which", lambda name: f"/bin/{name}")

    def body(self, url: str) -> bytes:
        if url in self.bodies:
            return self.bodies[url]
        if url.endswith(".csv"):
            return OMB_HEADER + OMB_BLS
        if url.endswith(".htm"):
            return b"<html><p>Bureau of Labor Statistics</p></html>"
        return _pdf(1000)

    def download(
        self, url: str, contact: str, *, hosts=archive_inventory.is_bls_host
    ) -> tuple[bytes, str]:
        self.requests.append((url, contact, hosts))
        return self.body(url), LAST_MODIFIED

    def pdf_to_text(self, pdf: Path) -> Path:
        text = pdf.with_suffix(".txt")
        default = CBJ_TEXT if pdf.name.startswith("cbj-") else TEXT
        text.write_text(self.texts.get(pdf.name, default))
        return text

    def extract_pages(self, pdf: Path, pages: tuple[int, ...], out: Path) -> None:
        self.extracts.append((pdf.read_bytes(), pages))
        out.write_bytes(EXTRACT)


def _provenance(staging: Path) -> list[dict[str, str]]:
    path = staging / "provenance.csv"
    if not path.exists():
        return []
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def _document(group: str, source_id: str) -> long.Document:
    (document,) = [d for d in long.documents(group) if d.source_id == source_id]
    return document


def test_documents_cover_every_group():
    counts = {group: len(long.documents(group)) for group in long.GROUPS}
    assert counts == {
        "omb": 1,
        "statutes": 13,
        "early-appendix": 22,
        "later-appendix": 18,
        "cbj": 2,
    }
    documents = [d for group in long.GROUPS for d in long.documents(group)]
    assert len({d.source_id for d in documents}) == len(documents)
    files = [d.file for d in documents] + [long.derived(d.file) for d in documents]
    files = [file for file in files if file is not None]
    assert len(set(files)) == len(files)
    with (raw.RAW_DIR / raw.SOURCE_CATALOG).open(
        newline="", encoding="utf-8"
    ) as handle:
        earlier = [
            row
            for row in csv.DictReader(handle)
            if row["role"] not in HISTORY_SOURCE_ROLES
        ]
    assert not set(files) & {row["file"] for row in earlier}
    assert not {d.source_id for d in documents} & {row["source_id"] for row in earlier}
    assert {d.role for d in documents} <= HISTORY_SOURCE_ROLES
    for document in documents:
        assert all(page >= 1 for page in document.pages)
        if document.file.endswith(".pdf"):
            assert document.pages, document.source_id
        else:
            assert document.pages == (), document.source_id
    assert {
        d.group for g in long.GROUPS for d in long.documents(g) if d.group != g
    } == (set())


def test_documents_hold_the_recon_addresses_and_pages():
    omb = _document("omb", "OMB17")
    assert (omb.role, omb.file) == ("budget_database", "omb/budauth-fy2017.csv")
    assert omb.url == (
        "https://raw.githubusercontent.com/WhiteHouse/budgetdata/"
        "b97742cb07ee5e14c150aad4003d45c951905b5e/data/budauth.csv"
    )
    statutes = long.documents("statutes")
    assert [d.source_id for d in statutes] == [
        "PL98-139",
        "PL98-396",
        "PL98-619",
        "PL99-178",
        "PL100-202",
        "PL100-436",
        "PL101-166",
        "PL101-517",
        "PL102-170",
        "PL102-394",
        "PL103-112",
        "PL103-333",
        "PL104-134",
    ]
    assert {d.role for d in statutes} == {"statute"}
    assert [d.pages for d in statutes] == [
        (7, 8),
        (23, 24),
        (6, 7),
        (7, 8),
        (263, 264),
        (7, 8),
        (6, 7),
        (7, 8),
        (7, 8),
        (7, 8),
        (7, 8),
        (8, 9),
        (),
    ]
    assert statutes[0].file == "govinfo/pl98-139.pdf"
    assert statutes[-1].file == "govinfo/pl104-134.htm"
    assert statutes[4].url == (
        "https://www.govinfo.gov/content/pkg/STATUTE-101/pdf/STATUTE-101-Pg1329.pdf"
    )
    early = long.documents("early-appendix")
    assert [d.source_id for d in early] == [
        *(f"APP{year}" for year in range(1981, 1991)),
        *(f"BUD{year}" for year in range(1990, 1995)),
        *(f"APP{year}" for year in range(1995, 2001)),
        "GM85",
    ]
    pages = {d.source_id: d.pages for d in early}
    assert pages["APP1981"] == (659,)
    assert pages["APP1984"] == (576, 577)
    assert {
        source_id: pages[source_id]
        for source_id in (f"APP{year}" for year in range(1981, 1989))
    } == {
        "APP1981": (659,),
        "APP1982": (666,),
        "APP1983": (609,),
        "APP1984": (576, 577),
        "APP1985": (550,),
        "APP1986": (577,),
        "APP1987": (689,),
        "APP1988": (563,),
    }
    assert pages["APP1989"] == (554, 555)
    assert pages["BUD1990"] == (491, 493)
    assert pages["BUD1993"] == (694, 695)
    assert pages["APP1996"] == (19,)
    assert pages["GM85"] == (273,)
    by_id = {d.source_id: d for d in early}
    assert by_id["APP1984"].source_locator.endswith("PDF page 576, 577")
    assert by_id["APP1989"].url == (
        "https://fraser.stlouisfed.org/files/docs/publications/usbapp/bus_app_1989.pdf"
    )
    assert by_id["BUD1990"].url == (
        "https://fraser.stlouisfed.org/files/docs/publications/usbudget/bus_1990.pdf"
    )
    assert by_id["GM85"].url == (
        "https://fraser.stlouisfed.org/files/docs/publications/bls/bls_2235_1985.pdf"
    )
    assert (by_id["GM85"].role, by_id["GM85"].file) == (
        "bureau_history",
        "fraser/gm85.pdf",
    )
    assert by_id["BUD1990"].file == "fraser/bud-1990.pdf"
    assert by_id["APP1997"].file == "govinfo/app-1997.htm"
    later = {d.source_id: d for d in long.documents("later-appendix")}
    assert list(later) == [f"APP{year}" for year in range(2001, 2019)]
    assert later["APP2009"].url == (
        "https://www.govinfo.gov/content/pkg/BUDGET-2009-APP/pdf/BUDGET-2009-APP-1-15.pdf"
    )
    assert later["APP2010"].url == (
        "https://www.govinfo.gov/content/pkg/BUDGET-2010-APP/pdf/BUDGET-2010-APP-1-16.pdf"
    )
    assert later["APP2014"].url == (
        "https://www.govinfo.gov/content/pkg/BUDGET-2014-APP/html/BUDGET-2014-APP-1-15.htm"
    )
    assert {year: later[f"APP{year}"].pages for year in range(2009, 2013)} == {
        2009: (26, 27),
        2010: (23, 24),
        2011: (29, 30),
        2012: (30, 31),
    }
    assert later["APP2018"].file == "govinfo/app-2018.htm"
    assert by_id["BUD1990"].source_locator == (
        "Budget by Agency and Account table: p. 9-116 (Unemployment trust fund line) "
        "and p. 9-118 (PDF pages 491 and 493), Bureau of Labor Statistics"
    )
    assert by_id["BUD1990"].source_locator.split(",")[-1].strip() == (
        "Bureau of Labor Statistics"
    )
    cbj = long.documents("cbj")
    assert [d.pages for d in cbj] == [(8, 10, 12), (6, 9, 18)]
    assert [(d.source_id, d.role, d.url, d.file) for d in cbj] == [
        (
            f"CBJ{year}",
            "budget_justification_history",
            (
                "https://www.dol.gov/sites/dolgov/files/general/budget/"
                f"{year}/CBJ-{year}-V3-01.pdf"
            ),
            f"dol/cbj-{year}-v3-01.pdf",
        )
        for year in (2008, 2009)
    ]


def test_only_dol_requests_carry_the_contact(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("BLS_CONTACT_EMAIL", CONTACT)
    source = FakeSource(monkeypatch)
    assert long.fetch("cbj", NOW, tmp_path) == 0
    assert {(c, h) for _, c, h in source.requests} == {
        (CONTACT, archive_inventory.is_dol_host)
    }
    source.requests.clear()
    assert long.fetch("statutes", NOW, tmp_path) == 0
    assert len(source.requests) == 13
    assert {(c, h) for _, c, h in source.requests} == {
        ("", archive_inventory.is_dol_host)
    }


def test_the_cbj_group_needs_a_contact_before_any_request(
    monkeypatch, tmp_path: Path, capsys
):
    source = FakeSource(monkeypatch)
    monkeypatch.setattr(long, "load_contact_email", lambda: None)
    assert long.fetch("cbj", NOW, tmp_path) == 1
    assert source.requests == []
    assert "BLS_CONTACT_EMAIL" in capsys.readouterr().err
    assert long.fetch("omb", NOW, tmp_path) == 0


@pytest.mark.parametrize("tool", ["pdftotext", "pdfseparate", "pdfunite"])
def test_a_missing_poppler_tool_stops_before_any_request(
    monkeypatch, tmp_path: Path, capsys, tool: str
):
    source = FakeSource(monkeypatch)
    monkeypatch.setattr(
        long.shutil, "which", lambda name: None if name == tool else f"/bin/{name}"
    )
    assert long.fetch("omb", NOW, tmp_path) == 1
    assert "poppler" in capsys.readouterr().err
    assert source.requests == []


def test_a_large_pdf_is_committed_as_its_pages(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    app1981 = _document("early-appendix", "APP1981")
    body = _pdf(6_000_001)
    source.bodies[app1981.url] = body
    assert long.fetch("early-appendix", NOW, tmp_path) == 0
    assert source.extracts[0] == (body, (659,))
    assert len(source.extracts) == 1
    assert (tmp_path / "raw" / "fraser" / "app-1981.pdf").read_bytes() == EXTRACT
    assert (tmp_path / "raw" / "fraser" / "app-1981.txt").read_text() == TEXT
    row = _provenance(tmp_path)[0]
    assert row == {
        "group": "early-appendix",
        "source_id": "APP1981",
        "role": "budget_appendix",
        "url": app1981.url,
        "file": "fraser/app-1981.pdf",
        "source_locator": app1981.source_locator,
        "last_modified": LAST_MODIFIED,
        "fetched_at": "2026-12-14T12:00:00Z",
        "source_sha256": hashlib.sha256(body).hexdigest(),
        "source_bytes": "6000001",
        "taken": "pages 659",
    }


def test_a_large_pdf_with_two_pages_records_both(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    bud1990 = _document("early-appendix", "BUD1990")
    source.bodies[bud1990.url] = _pdf(5_000_001)
    assert long.fetch("early-appendix", NOW, tmp_path) == 0
    assert source.extracts == [(_pdf(5_000_001), (491, 493))]
    taken = {row["source_id"]: row["taken"] for row in _provenance(tmp_path)}
    assert taken["BUD1990"] == "pages 491,493"
    assert taken["APP1981"] == "whole"


def test_a_large_pdf_without_pages_stops_the_run(monkeypatch, tmp_path: Path, capsys):
    source = FakeSource(monkeypatch)
    # No real PDF lists no pages; give CBJ2008 none to reach the refusal.
    documents = long.documents("cbj")
    documents[0] = dataclasses.replace(documents[0], pages=())
    monkeypatch.setitem(long.GROUP_DOCUMENTS, "cbj", lambda: list(documents))
    cbj = _document("cbj", "CBJ2008")
    source.bodies[cbj.url] = _pdf(5_000_001)
    assert long.fetch("cbj", NOW, tmp_path) == 1
    assert cbj.url in capsys.readouterr().err
    assert source.extracts == []
    assert not (tmp_path / "raw" / "dol" / "cbj-2008-v3-01.pdf").exists()
    assert (tmp_path / "unvouched" / "dol" / "cbj-2008-v3-01.pdf").exists()
    assert _provenance(tmp_path) == []


def test_a_small_pdf_is_committed_whole(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    app1981 = _document("early-appendix", "APP1981")
    body = _pdf(1_000_000)
    source.bodies[app1981.url] = body
    assert long.fetch("early-appendix", NOW, tmp_path) == 0
    assert source.extracts == []
    assert (tmp_path / "raw" / "fraser" / "app-1981.pdf").read_bytes() == body
    row = _provenance(tmp_path)[0]
    assert (row["taken"], row["source_bytes"]) == ("whole", "1000000")
    assert row["source_sha256"] == hashlib.sha256(body).hexdigest()


def test_a_pdf_at_the_limit_is_committed_whole(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    app1981 = _document("early-appendix", "APP1981")
    body = _pdf(long.WHOLE_LIMIT_BYTES)
    source.bodies[app1981.url] = body
    assert long.fetch("early-appendix", NOW, tmp_path) == 0
    assert source.extracts == []
    assert (tmp_path / "raw" / "fraser" / "app-1981.pdf").read_bytes() == body
    assert long.WHOLE_LIMIT_BYTES == 5_000_000


def test_a_large_html_file_stops_the_run(monkeypatch, tmp_path: Path, capsys):
    source = FakeSource(monkeypatch)
    pl104 = _document("statutes", "PL104-134")
    source.bodies[pl104.url] = _html(6_000_001)
    assert long.fetch("statutes", NOW, tmp_path) == 1
    assert pl104.url in capsys.readouterr().err
    assert not (tmp_path / "raw" / "govinfo" / "pl104-134.htm").exists()
    assert not (tmp_path / "raw" / "govinfo" / "pl104-134.txt").exists()
    assert "PL104-134" not in {row["source_id"] for row in _provenance(tmp_path)}


def test_a_small_html_file_is_staged_whole_with_its_text(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    pl104 = _document("statutes", "PL104-134")
    body = (
        b"<html><script>var a;</script><pre>Bureau of Labor Statistics\n</pre></html>"
    )
    source.bodies[pl104.url] = body
    assert long.fetch("statutes", NOW, tmp_path) == 0
    assert (tmp_path / "raw" / "govinfo" / "pl104-134.htm").read_bytes() == body
    text = (tmp_path / "raw" / "govinfo" / "pl104-134.txt").read_text()
    assert text == "Bureau of Labor Statistics\n"


def test_a_large_omb_csv_is_cut_to_its_bls_row(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    omb = _document("omb", "OMB17")
    filler = b"999,Filler,00,Filler,0000,Filler,00,000,1,2\r\n"
    body = OMB_HEADER + OMB_OTHER + OMB_BLS + filler * (5_000_001 // len(filler) + 1)
    source.bodies[omb.url] = body
    assert long.fetch("omb", NOW, tmp_path) == 0
    staged = (tmp_path / "raw" / "omb" / "budauth-fy2017.csv").read_bytes()
    assert staged == OMB_HEADER + OMB_BLS
    row = _provenance(tmp_path)[0]
    assert row["taken"] == "row 012-20-0200-16"
    assert row["source_bytes"] == str(len(body))
    assert row["source_sha256"] == hashlib.sha256(body).hexdigest()
    assert not (tmp_path / "raw" / "omb" / "budauth-fy2017.txt").exists()


def test_a_small_omb_csv_is_staged_whole(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    omb = _document("omb", "OMB17")
    body = OMB_HEADER + OMB_OTHER + OMB_BLS
    source.bodies[omb.url] = body
    assert long.fetch("omb", NOW, tmp_path) == 0
    assert (tmp_path / "raw" / "omb" / "budauth-fy2017.csv").read_bytes() == body
    assert _provenance(tmp_path)[0]["taken"] == "whole"


def test_omb_row_keeps_the_header_and_the_bls_row():
    assert long.omb_row(OMB_HEADER + OMB_OTHER + OMB_BLS + OMB_OTHER_AGENCY) == (
        OMB_HEADER + OMB_BLS
    )
    with pytest.raises(ValueError):
        long.omb_row(OMB_HEADER + OMB_BLS + OMB_OTHER + OMB_BLS)
    with pytest.raises(ValueError):
        long.omb_row(OMB_HEADER + OMB_OTHER + OMB_OTHER_AGENCY)


@pytest.mark.parametrize(
    "row",
    [
        b'012,x,21,x,0200,x,16,505,"1","2"\r\n',
        b'012,x,20,x,0200,x,17,505,"1","2"\r\n',
        b'12,x,20,x,0200,x,16,505,"1","2"\r\n',
        b'012,x,20,x,200,x,16,505,"1","2"\r\n',
    ],
)
def test_omb_row_matches_all_four_codes_as_printed(row: bytes):
    with pytest.raises(ValueError):
        long.omb_row(OMB_HEADER + row)


def test_html_to_text_drops_markup():
    text = long.html_to_text(
        b"<html><style>x</style><p>Bureau of <b>Labor</b> Statistics</p>"
        b"<p>1,975</p></html>"
    )
    assert text.splitlines() == ["Bureau of Labor Statistics", "1,975"]


def test_html_to_text_drops_scripts_and_breaks_on_divs():
    text = long.html_to_text(
        b"<html><head><script>labor()</script></head><body><div>a</div><div>b</div>"
        b"<pre>c\n  d</pre></body></html>"
    )
    assert text.splitlines() == ["a", "b", "c", "  d"]


def test_html_to_text_starts_a_line_at_a_block_start():
    text = long.html_to_text(b"<html>Salaries and expenses<p>1,975</p></html>")
    assert text.splitlines() == ["Salaries and expenses", "1,975"]


def test_check_text_needs_the_bureau_and_the_history_heading():
    statute = _document("statutes", "PL98-139")
    cbj = _document("cbj", "CBJ2008")
    long.check_text(statute, "bureau of LABOR statistics")
    with pytest.raises(ValueError):
        long.check_text(statute, "Bureau of Labor\nfor the year")
    long.check_text(cbj, CBJ_TEXT)
    with pytest.raises(ValueError):
        long.check_text(cbj, "Bureau of Labor Statistics\nAppropriation history\n")
    with pytest.raises(ValueError):
        long.check_text(cbj, "APPROPRIATION HISTORY\n")
    with pytest.raises(ValueError):
        long.check_text(
            cbj, "Bureau of Labor Statistics\nsee the APPROPRIATION HISTORY"
        )


SPACED_CODE = "Identification code 1 6 -0 2 0 0 -0 -1 -5 0 5\n"


def test_check_text_accepts_the_spaced_ocr_account_code():
    app1982 = _document("early-appendix", "APP1982")
    long.check_text(app1982, "BUREAU OF LABOR STATIS'TICS— Continued\n" + SPACED_CODE)
    long.check_text(app1982, "Identification code 16-0200-0-1-505\n")
    cbj = _document("cbj", "CBJ2008")
    with pytest.raises(ValueError):
        long.check_text(cbj, SPACED_CODE)
    long.check_text(cbj, SPACED_CODE + "APPROPRIATION HISTORY\n")


@pytest.mark.parametrize(
    "text",
    [
        "Identification code 1 6 -1 2 0 0 -0 -1 -5 5 4\n",
        "Identification code 16-0165-0-1-505\n",
        "Identification code 16-0200-0-1-50\n",
        "Salaries and expenses 1 6 0 2 0\n",
    ],
)
def test_check_text_refuses_other_accounts(text: str):
    with pytest.raises(ValueError):
        long.check_text(_document("early-appendix", "APP1982"), text)


def test_a_text_with_neither_name_nor_code_stages_nothing(
    monkeypatch, tmp_path: Path, capsys
):
    source = FakeSource(monkeypatch)
    app1982 = _document("early-appendix", "APP1982")
    source.texts["app-1982.pdf"] = "BUREAU OF LABOR STATIS-\nTICS\n16-1200-0-1-554\n"
    assert long.fetch("early-appendix", NOW, tmp_path) == 1
    assert app1982.url in capsys.readouterr().err
    assert (tmp_path / "unvouched" / "fraser" / "app-1982.pdf").read_bytes() == (
        _pdf(1000)
    )
    assert not (tmp_path / "raw" / "fraser" / "app-1982.pdf").exists()
    assert [row["source_id"] for row in _provenance(tmp_path)] == ["APP1981"]


def test_a_spaced_ocr_code_lets_the_fetch_go_on(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    source.texts["app-1982.pdf"] = "BUREAU OF LABOR STATIS'TICS\n" + SPACED_CODE
    assert long.fetch("early-appendix", NOW, tmp_path) == 0
    assert "APP1982" in {row["source_id"] for row in _provenance(tmp_path)}


def test_derived_names_the_text_beside_each_file():
    assert long.derived("fraser/app-1981.pdf") == "fraser/app-1981.txt"
    assert long.derived("govinfo/app-1997.htm") == "govinfo/app-1997.txt"
    assert long.derived("omb/budauth-fy2017.csv") is None


def test_a_text_without_the_bureau_stages_nothing(monkeypatch, tmp_path: Path, capsys):
    source = FakeSource(monkeypatch)
    pl98 = _document("statutes", "PL98-139")
    source.texts["pl98-139.pdf"] = "Department of Health\n"
    assert long.fetch("statutes", NOW, tmp_path) == 1
    assert pl98.url in capsys.readouterr().err
    assert (tmp_path / "unvouched" / "govinfo" / "pl98-139.pdf").read_bytes() == (
        _pdf(1000)
    )
    assert not (tmp_path / "raw" / "govinfo" / "pl98-139.pdf").exists()
    assert not (tmp_path / "raw" / "govinfo" / "pl98-139.txt").exists()
    assert _provenance(tmp_path) == []
    assert len(source.requests) == 1


def test_a_failed_download_stops_the_run(monkeypatch, tmp_path: Path, capsys):
    source = FakeSource(monkeypatch)

    def fail(url, contact, *, hosts=archive_inventory.is_bls_host):
        source.requests.append((url, contact, hosts))
        raise RuntimeError(f"{url} failed after 5 attempts")

    monkeypatch.setattr(long, "retrying_download", fail)
    assert long.fetch("cbj", NOW, tmp_path) == 1
    assert "CBJ-2008-V3-01.pdf" in capsys.readouterr().err
    assert len(source.requests) == 1
    assert _provenance(tmp_path) == []


@pytest.mark.parametrize("failure", ["download", "text"])
def test_a_failed_cbj_fetch_never_shows_the_contact(
    monkeypatch, tmp_path: Path, capsys, failure: str
):
    monkeypatch.setenv("BLS_CONTACT_EMAIL", CONTACT)
    source = FakeSource(monkeypatch)
    if failure == "download":

        def fail(url, contact, *, hosts=archive_inventory.is_bls_host):
            source.requests.append((url, contact, hosts))
            raise RuntimeError(f"{url} failed after 5 attempts")

        monkeypatch.setattr(long, "retrying_download", fail)
    else:
        source.texts["cbj-2008-v3-01.pdf"] = "Bureau of Labor Statistics\n"
    assert long.fetch("cbj", NOW, tmp_path) == 1
    assert source.requests[0][1] == CONTACT
    captured = capsys.readouterr()
    assert "CBJ-2008-V3-01.pdf" in captured.err
    assert CONTACT not in captured.out + captured.err
    for path in tmp_path.rglob("*"):
        if path.is_file():
            assert CONTACT.encode() not in path.read_bytes(), path


def test_an_invalid_payload_stops_the_run(monkeypatch, tmp_path: Path, capsys):
    source = FakeSource(monkeypatch)
    cbj = _document("cbj", "CBJ2008")
    source.bodies[cbj.url] = b"<html>error</html>"
    assert long.fetch("cbj", NOW, tmp_path) == 1
    assert cbj.url in capsys.readouterr().err
    assert (tmp_path / "unvouched" / "dol" / "cbj-2008-v3-01.pdf").exists()
    assert _provenance(tmp_path) == []


def test_a_rerun_fetches_only_unstaged_documents(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    source.texts["pl99-178.pdf"] = "no bureau here\n"
    assert long.fetch("statutes", NOW, tmp_path) == 1
    assert [row["source_id"] for row in _provenance(tmp_path)] == [
        "PL98-139",
        "PL98-396",
        "PL98-619",
    ]
    del source.texts["pl99-178.pdf"]
    source.requests.clear()
    assert long.fetch("statutes", NOW, tmp_path) == 0
    urls = [d.url for d in long.documents("statutes")]
    assert [url for url, *_ in source.requests] == urls[3:]
    assert len(_provenance(tmp_path)) == 13


def test_a_committed_document_is_never_fetched_again(monkeypatch, tmp_path: Path):
    raw_dir = tmp_path / "annual-raw"
    (raw_dir / "dol").mkdir(parents=True)
    (raw_dir / "dol" / "cbj-2008-v3-01.pdf").write_bytes(b"%PDF-committed")
    source = FakeSource(monkeypatch, raw_dir)
    assert long.fetch("cbj", NOW, tmp_path / "staging") == 0
    assert [url for url, *_ in source.requests] == [_document("cbj", "CBJ2009").url]


CATALOG_HEADER = (
    "source_id,role,benchmark_year,status,url,file,capture_timestamp,"
    "original_url,source_locator"
)
CATALOG_ROW = (
    "one,technical_notes,2025,available,https://www.bls.gov/one.htm,"
    "bls/one.htm,,,Tables 1 4 and 5"
)
OLD = "2026-09-16T14:54:07Z"
STAGED = datetime(2026, 12, 13, tzinfo=UTC)


def _raw_dir(tmp_path: Path) -> Path:
    raw_dir = tmp_path / "annual-raw"
    (raw_dir / "bls").mkdir(parents=True)
    (raw_dir / "bls" / "one.htm").write_bytes(b"<html>one</html>")
    (raw_dir / raw.SOURCE_CATALOG).write_text(f"{CATALOG_HEADER}\n{CATALOG_ROW}\n")
    raw.manifest_frame(raw_dir, fetched_at=OLD).write_csv(raw_dir / raw.MANIFEST)
    return raw_dir


def _manifest(raw_dir: Path) -> dict[str, dict[str, str]]:
    with (raw_dir / raw.MANIFEST).open(newline="") as handle:
        return {row["file"]: row for row in csv.DictReader(handle)}


def _snapshot(raw_dir: Path) -> dict[str, bytes]:
    return {
        str(path.relative_to(raw_dir)): path.read_bytes()
        for path in sorted(raw_dir.rglob("*"))
        if path.is_file()
    }


def _staged_cbj(monkeypatch, tmp_path: Path, large: bool = True) -> Path:
    source = FakeSource(monkeypatch)
    if large:
        source.bodies[_document("cbj", "CBJ2008").url] = _pdf(5_000_001)
    staging = tmp_path / "staging"
    assert long.fetch("cbj", STAGED, staging) == 0
    return staging


def test_promote_adds_catalog_register_and_manifest_rows(monkeypatch, tmp_path: Path):
    staging = _staged_cbj(monkeypatch, tmp_path)
    raw_dir = _raw_dir(tmp_path)
    before = _manifest(raw_dir)
    assert long.promote(["cbj"], NOW, staging, raw_dir) == 0
    assert (raw_dir / "dol" / "cbj-2008-v3-01.pdf").read_bytes() == EXTRACT
    assert (raw_dir / "dol" / "cbj-2009-v3-01.pdf").read_bytes() == _pdf(1000)
    assert (raw_dir / "dol" / "cbj-2009-v3-01.txt").read_text() == CBJ_TEXT
    with (raw_dir / raw.SOURCE_CATALOG).open(newline="") as handle:
        catalog = list(csv.DictReader(handle))
    assert catalog[0]["source_id"] == "one"
    assert catalog[0]["source_locator"] == "Tables 1 4 and 5"
    cbj2008 = _document("cbj", "CBJ2008")
    assert catalog[1] == {
        "source_id": "CBJ2008",
        "role": "budget_justification_history",
        "benchmark_year": "",
        "status": "available",
        "url": cbj2008.url,
        "file": "dol/cbj-2008-v3-01.pdf",
        "capture_timestamp": "",
        "original_url": "",
        "source_locator": cbj2008.source_locator,
    }
    assert [row["source_id"] for row in catalog] == ["one", "CBJ2008", "CBJ2009"]
    with (raw_dir / long.EXTRACTS).open(newline="") as handle:
        register = list(csv.DictReader(handle))
    assert register == [
        {
            "file": "dol/cbj-2008-v3-01.pdf",
            "source_url": cbj2008.url,
            "source_sha256": hashlib.sha256(_pdf(5_000_001)).hexdigest(),
            "source_bytes": "5000001",
            "taken": "pages 8,10,12",
        }
    ]
    manifest = _manifest(raw_dir)
    assert manifest["bls/one.htm"] == before["bls/one.htm"]
    assert manifest["source-catalog.csv"]["fetched_at"] == "2026-12-14T12:00:00Z"
    for file in (
        "dol/cbj-2008-v3-01.pdf",
        "dol/cbj-2008-v3-01.txt",
        "dol/cbj-2009-v3-01.pdf",
        "dol/cbj-2009-v3-01.txt",
    ):
        assert manifest[file]["fetched_at"] == "2026-12-13T00:00:00Z"
        assert manifest[file]["sha256"] == raw.file_sha256(raw_dir / file)
    assert manifest[long.EXTRACTS]["fetched_at"] == "2026-12-14T12:00:00Z"
    assert set(manifest) == {
        "bls/one.htm",
        "source-catalog.csv",
        long.EXTRACTS,
        "dol/cbj-2008-v3-01.pdf",
        "dol/cbj-2008-v3-01.txt",
        "dol/cbj-2009-v3-01.pdf",
        "dol/cbj-2009-v3-01.txt",
    }


def test_promote_appends_to_an_existing_register(monkeypatch, tmp_path: Path):
    staging = _staged_cbj(monkeypatch, tmp_path)
    raw_dir = _raw_dir(tmp_path)
    earlier = "file,source_url,source_sha256,source_bytes,taken\na.pdf,u,s,9,pages 1\n"
    (raw_dir / long.EXTRACTS).write_text(earlier)
    assert long.promote(["cbj"], NOW, staging, raw_dir) == 0
    lines = (raw_dir / long.EXTRACTS).read_text().splitlines()
    assert lines[:2] == earlier.splitlines()
    assert len(lines) == 3
    assert lines[2].startswith("dol/cbj-2008-v3-01.pdf,")


def test_promote_of_whole_files_writes_no_register(monkeypatch, tmp_path: Path):
    staging = _staged_cbj(monkeypatch, tmp_path, large=False)
    raw_dir = _raw_dir(tmp_path)
    assert long.promote(["cbj"], NOW, staging, raw_dir) == 0
    assert not (raw_dir / long.EXTRACTS).exists()


def test_promote_copies_a_csv_without_a_derived_file(monkeypatch, tmp_path: Path):
    FakeSource(monkeypatch)
    staging = tmp_path / "staging"
    assert long.fetch("omb", STAGED, staging) == 0
    raw_dir = _raw_dir(tmp_path)
    assert long.promote(["omb"], NOW, staging, raw_dir) == 0
    assert (raw_dir / "omb" / "budauth-fy2017.csv").read_bytes() == (
        OMB_HEADER + OMB_BLS
    )
    assert Counter(path.suffix for path in (raw_dir / "omb").iterdir()) == {".csv": 1}


def _refused(raw_dir: Path, staging: Path, capsys, needle: str) -> None:
    before = _snapshot(raw_dir)
    assert long.promote(["cbj"], NOW, staging, raw_dir) == 1
    assert needle in capsys.readouterr().err
    assert _snapshot(raw_dir) == before


def test_promote_refuses_an_incomplete_group_or_an_overwrite(
    monkeypatch, tmp_path: Path, capsys
):
    staging = _staged_cbj(monkeypatch, tmp_path)
    raw_dir = _raw_dir(tmp_path)
    # A missing derived file.
    text = staging / "raw" / "dol" / "cbj-2009-v3-01.txt"
    saved = text.read_bytes()
    text.unlink()
    _refused(raw_dir, staging, capsys, "dol/cbj-2009-v3-01.txt")
    text.write_bytes(saved)
    # A document of the group not staged.
    provenance = staging / "provenance.csv"
    rows = provenance.read_text().splitlines()
    provenance.write_text("\n".join(rows[:2]) + "\n")
    _refused(raw_dir, staging, capsys, "CBJ2009")
    provenance.write_text("\n".join(rows) + "\n")
    # A target already in the raw folder.
    target = raw_dir / "dol" / "cbj-2009-v3-01.pdf"
    target.parent.mkdir()
    target.write_bytes(b"committed")
    _refused(raw_dir, staging, capsys, "dol/cbj-2009-v3-01.pdf")
    target.unlink()
    target.parent.rmdir()
    # A source id already catalogued.
    catalog = raw_dir / raw.SOURCE_CATALOG
    original = catalog.read_text()
    catalog.write_text(original + "CBJ2009,x,,missing,https://x,elsewhere.pdf,,,\n")
    _refused(raw_dir, staging, capsys, "CBJ2009")
    # A file already catalogued under another id.
    catalog.write_text(
        original + "other,x,,missing,https://x,dol/cbj-2008-v3-01.pdf,,,\n"
    )
    _refused(raw_dir, staging, capsys, "CBJ2008")
    catalog.write_text(original)
    assert long.promote(["cbj"], NOW, staging, raw_dir) == 0


def test_promote_refuses_a_group_never_fetched(monkeypatch, tmp_path: Path, capsys):
    staging = _staged_cbj(monkeypatch, tmp_path)
    raw_dir = _raw_dir(tmp_path)
    before = _snapshot(raw_dir)
    assert long.promote(["cbj", "omb"], NOW, staging, raw_dir) == 1
    assert "OMB17" in capsys.readouterr().err
    assert _snapshot(raw_dir) == before


def test_extract_pages_runs_pdfseparate_then_pdfunite(monkeypatch, tmp_path: Path):
    calls: list[list[str]] = []

    def run(command: list[str], check: bool) -> None:
        assert check
        calls.append(command)
        if command[0] == "pdfseparate":
            Path(command[-1]).write_bytes(b"%PDF-page")
        else:
            Path(command[-1]).write_bytes(b"%PDF-united")

    monkeypatch.setattr(long.subprocess, "run", run)
    pdf = tmp_path / "full.pdf"
    pdf.write_bytes(b"%PDF-full")
    out = tmp_path / "out.pdf"
    long.extract_pages(pdf, (491, 493), out)
    assert [c[:5] for c in calls[:2]] == [
        ["pdfseparate", "-f", "491", "-l", "491"],
        ["pdfseparate", "-f", "493", "-l", "493"],
    ]
    assert calls[0][5] == str(pdf)
    unite = calls[2]
    assert unite[0] == "pdfunite"
    assert unite[-1] == str(out)
    assert unite[1:-1] == [calls[0][-1], calls[1][-1]]
    assert out.read_bytes() == b"%PDF-united"


def test_main_dispatches_each_command(monkeypatch):
    seen = []
    monkeypatch.setattr(
        long, "fetch", lambda group, now: seen.append(("fetch", group)) or 0
    )
    monkeypatch.setattr(
        long, "promote", lambda groups, now: seen.append(("promote", groups)) or 0
    )
    assert long.main(["fetch", "statutes"]) == 0
    assert long.main(["promote", "omb", "cbj"]) == 0
    assert seen == [("fetch", "statutes"), ("promote", ["omb", "cbj"])]
    with pytest.raises(SystemExit):
        long.main(["fetch", "dol"])
