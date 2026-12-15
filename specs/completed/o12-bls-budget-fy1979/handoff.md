# Handoff: BLS budget series FY1979–FY2027 for O12

This folder is input for O12 of `specs/ces-revision-drivers-roadmap.md`, parked in `specs/deferred_items.md` under § ces-revision-drivers-roadmap — 2026-12-13. Claude compiled it for the owner on 2026-12-13 and 2026-12-14 in a claude.ai chat, outside this repository's sessions. Nothing in it has passed this repository's keyed-table tests. The folder was added to the main checkout as untracked files, and no existing file was changed.

## Files

- `bls-budget-fy1979-2027.csv`: one row for each fiscal year, FY1979–FY2027, nominal dollars in thousands. Its 18 columns are the headline `budget_k`, the `basis` of each row, the request, FTE, the general-fund and trust-fund amounts as enacted and as final, OMB's actual general-fund budget authority, the Goldberg–Moye all-sources total, four source-id columns and a note.
- `sources.csv`: the 49 sources, each with its id, citation, locator, URL, what it was used for and how it was read. The `src_*` columns of the table name these ids.
- `notes.csv`: the column definitions, breaks in comparability, gaps, single-source figures and the 13 checks run on the table. All 13 pass.

The same content is in the owner's claude.ai Sheet "BLS budget FY1979 to present".

## What O12 asks, and what this covers

O12 asks how revision size moves with BLS funding and staffing back to FY1979, from archived budget justifications keyed by hand, with their definition breaks. It is done when a findings file reports the O11 association over FY1979–FY2025.

Covered: a funding value with a named source for every fiscal year from FY1979 to FY2026, and the definition breaks along the way. That is the hand-keying that the roadmap gave as O12's cost.

Not covered:

- Staffing before FY2009. The `fte` column (FY1998–FY2027) is the FTE column of the Appropriation History tables in the DOL justifications. It is not O11's actual-FTE concept (see the comparison below), and no FTE was compiled before FY1998.
- One-time lines. The table does not separate them. Row notes name the special-purpose amounts that the acts state, such as the money for revising the CPI, and O12's design has to rule on them.
- The association itself.
- This repository's evidence standard. No value here is checked by a test against committed source text, and none of the documents is in `data/annual/raw/`.

## Agreement with the keyed table, FY2009–FY2026

`bls-budget-fy1979-2027.csv` was compared with `data/annual/raw/manual/bls-funding-staffing.csv` on 2026-12-14.

| Keyed series | Column here | Years with both | Equal |
| --- | --- | --- | --- |
| `budget_authority_total` | `total_final_k` | 18 | 18 |
| `budget_authority_general_funds` | `gf_final_k` | 18 | 18 |
| `budget_authority_trust_funds` | `utf_final_k` | 18 | 18 |
| `budget_authority_total` | `total_enacted_k` | 18 | 15 |
| `fte_actual` | `fte` | 17 | 1 |
| `brief_fte_actual` | `fte` | 8 | 0 |

The two tables were keyed separately, and they agree in all 54 budget cells of the overlap. The keyed total is the final appropriation, after rescissions and sequestration: `total_enacted_k` differs from it in FY2011, FY2012 and FY2013, by 1,223, 1,153 and 31,858. From FY1998 on, `budget_k` equals `total_final_k`, so `budget_k` is the like-for-like extension of `budget_authority_total`.

`budget_k` is not net of the one-time lines that O11 subtracts. The keyed table has 27,000 in FY2020, 13,000 in FY2021 and 28,470 in FY2022.

## Definition breaks in `budget_k`

| Fiscal years | Construction | Trust fund |
| --- | --- | --- |
| FY1998–FY2026 | final appropriation, from the Appropriation History tables of the DOL justifications | included, final |
| FY1984–FY1997, except FY1987 | OMB's actual general-fund budget authority plus the trust-fund amount written in the appropriations act | included as enacted, so a later cut is not reflected |
| FY1987 | OMB's actual general fund plus actual trust-fund collections, from the FY1989 Budget Appendix | included, actual |
| FY1979–FY1983 | OMB's actual general-fund budget authority only | none |

Points that a fit over FY1979–FY2025 has to handle:

- FY1984 is a level break. The trust-fund supplement starts that year (20,400, from Goldberg and Moye, rounded) and rises to 36,309 in FY1986. Before FY1984, trust-fund-financed work appears only in `all_sources_total_gm_k`, which is broader than `budget_k`.
- FY1989: the FY1990 Budget puts the trust-fund amount at 45,767, which is 1.2% below the act, so `budget_k` is probably 556 high.
- FY1986 and FY1991: the general fund came in 4.3% and 3.1% under the act. The trust-fund amount shown is before any cut.
- FY1987: the amounts written into law were not read. The continuing resolution adopted the Labor-HHS bill (H.R. 5233) by reference, so the row rests on actuals.
- FY1994: OMB's actual general fund is 9,083 above the act, and the source of the addition was not identified.
- FY1980–FY1983: no enacted amounts were compiled.

`notes.csv` has the full list.

## How the values were read

`sources.csv` says how each source was read. The OMB series was extracted by script from OMB's Public Budget Database (FY2017 edition, actuals through FY2015). Statutes and Budget Appendix chapters were read from their text through a web-fetch tool, with OCR text for Statutes at Large before 1995. The FY1987 and FY1988 values and the FY1989 and FY1990 requests were read from page images of scans that the owner supplied. Some justification tables were taken from PDF text as returned by web search.

## Notes for O12's design

These are observations, not decisions.

- The rows from FY1998 on come from DOL justifications, the same family of documents as O11's table. The editions used are in `sources.csv`. The totals come from the Appropriation History tables, whereas O11 keys each justification's summary table.
- Before FY1998 the sources are statutes, Budget Appendix chapters and OMB's database. None of O11's source roles covers them.
- The FY1989 Budget Appendix gives the actual appropriation, the actual trust-fund collections and the lapses of FY1987, two years before its own year, and its BLS page also has a personnel summary with FTE. Appendix editions are therefore a candidate source for trust-fund actuals in FY1984–FY1997 and for staffing before FY2009. Here only the FY1989 edition was used that way, for FY1987, and the FY1996 edition as a check on FY1994.
- O18 asks for a page reference for each keyed value. `sources.csv` gives page locators for the statutes and for the Budget Appendix editions, but only table names for the justifications.
