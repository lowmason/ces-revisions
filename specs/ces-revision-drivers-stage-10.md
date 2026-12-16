# Stage 10: news and noise by supersector, independent models — Design Spec

> For agentic workers: REQUIRED NEXT SKILL: writing-plans. This spec is one plan.

Status: approved design, 2026-12-16 (owner: "Approve the spec").\
Source: Stage 10 of `specs/ces-revision-drivers-roadmap.md` (outcome O6, its per-supersector part), brainstormed on 2026-12-16 from merge commit 2dd9884 (PR 58).\
Owner decisions: D1 to D4 in [Decisions](#decisions), all of 2026-12-16. Every other choice in this spec is marked as mine, and the owner can change it at review. A builder check (a fresh reviewer reading the spec as its builder) raised the reconstruction offsets, the calendar term and where the factor news enters. Each is settled below as my call.

## Intent

Stage 2 split each total-nonfarm revision into news and noise. News is information that the earlier print did not have. Noise is the measurement error of a print. Stage 10 asks the same question for each of the 11 supersectors, with the benchmark revision and the seasonal revisions inside the model. The result shows where in the economy revisions are mostly news and where they are mostly noise, and whether the benchmark and seasonal adjustment change that picture.

The parked design fit one joint model of the 11 supersectors and total nonfarm (190 to 368 states). Its serial cost could not be split across cores, and the Mac grid projected 72 to 715 hours per fit. At the resume of 2026-12-16 the owner re-scoped Stage 10 to one independent model for each supersector. Each is about the pilot's size. The 11 fits are independent jobs that can run side by side on CPU cores. They give up the cross-sector factors and the tie to total nonfarm, which stay parked with the joint model.

## Background

### The national model (Stage 2)

The pilot (`src/ces_revisions/pilot/`) is one series: total nonfarm, NSA only, 1979-01 to 2026-08 (572 months).

- **Rows each month** (`pilot/panel.py`): the F, S and T same-release over-the-month changes, and one level row, the final March benchmark, for benchmark years 2003–2025.
- **State** (`pilot/layout.py`): level, slope, the lagged value, an 11-state dummy seasonal block, and three news states (`news_s`, `news_t`, `news_post`). That is 17 states.
- **Benchmark:** a March anchor only. The news that T still lacks is one monthly shock, and the anchors pin its yearly total (`sigma_news_annual`). The model has no wedge, no preliminary benchmark and no B or M stage.
- **Seasonal:** one dummy seasonal state for the NSA level (`docs/decisions/seasonal-state.md`). No SA rows.
- **Regimes:** a pre-2003 shift in news scale and mean (`shift_log_scale`, `shift_mean`), and a March–June 2020 crisis multiplier (`kappa_crisis`).
- **Reported:** the news share of the F→S revision (`share_s`, 0.723, 90% interval 0.553–0.853) and of the S→T revision (`share_t`, 0.652, 0.300–0.847), from `derived()` in `pilot/model.py`.
- **Sampler:** NUTS at `TARGET_ACCEPT_PROB = 0.95`. At 0.8 the pilot diverges.
- **Cost:** 1659.6 s for the 4-chain fit on the Mac (`docs/runs/stage-6/pilot-fit/provenance.json`). The 100-replicate SBC passed (`docs/runs/stage-6/sbc-summary.json`).

### The supersector data on disk

Checked on 2026-12-16 from fresh offline builds of `data/panel/` and `data/annual/panel/`:

- The `cesvinall` rows of `data/panel/panel.parquet` hold NSA and SA levels for all 11 supersectors at release stages F, S, T, B and M, from reference month 2003-05. F runs to 2026-01, S to 2025-12, T to 2025-11 and B to 2025-10. The vintage files hold levels, so each same-release change is the difference of two levels of one release. Stage 6 (`src/ces_revisions/sample_coverage.py`) already builds supersector revisions from these rows.
- `data/annual/panel/benchmarks.parquet` holds the final benchmark revision of each supersector (`row_kind = sector_contribution`, NSA) for benchmark years 2003–2025. The preliminary benchmark exists for total nonfarm only (`row_kind = anchor`, sector `00`). In that table sector `00` is total nonfarm.
- `src/ces_revisions/operators/` holds the Req 10 wedge (`benchmark.py`), the Req 9 NSA/SA maps (`seasonal.py`) and the post-March operator (`post_march.py`, `docs/decisions/link-relatives.md`).

### Why the benchmark enters as an anchor

Inside a benchmark year, Req 10 of `specs/completed/ces-revisions.md` makes the published B levels an exact function of the T levels and the final March benchmark: $`\mathbf y^B=(I-We_{\mathrm{Mar}}')\mathbf y^T+Wb^{fin}`$, plus rounding and any documented reconstruction. Once the T rows and the anchor are in the likelihood, the NSA B rows add only rounding. They also must never enter as 12 independent observations. So the anchor carries the benchmark's information. The exact rank-one wedge needs 11 lag states per sector. It matters only when M enters, because the B→M step applies the next benchmark's wedge to the months that were post-March in B. M is out of scope here.

### Cost projection

The roadmap's O6 row projects about 30 to 60 min per fit on the Mac. It scales the pilot's time by states cubed over 280 months against 572. That is a projection. It does not count the extra observed cells or the extra sampled parameters, which add leapfrog steps. The supersector model has about 20 states and 8 cells, against the pilot's 17 states and 4 cells. The first real-panel fit measures the cost (see [Sequence](#sequence)).

## Goals

1. One independent state-space model for each of the 11 supersectors, 2003-05 to the last month in the panel, with NSA and SA rows and the final benchmark inside it.
2. For each supersector, the posterior news share, with a 90% interval, of six revisions: F→S, S→T and T→B, each NSA and SA.
3. A prior predictive check for each supersector before any fit.
4. A 100-replicate SBC on one supersector's design, with Stage 2's pre-registered pass rule (D4).
5. 11 real-panel fits that each meet Req 18's MCMC thresholds, or a recorded failure under the [failure rule](#failure-rule).
6. `specs/findings/ces-revision-drivers-stage-10-findings.md`, with the shares, the measured cost, where the runs ran, and the sessions used.

## Non-goals

- The joint model of the supersectors and total nonfarm, with its common factor and cross-sector news factors. It stays parked in `specs/deferred_items.md`, § ces-revision-drivers-roadmap — 2026-12-13.
- The GPU measurement and the GPU choice (plan 11, § 11-ces-revisions in `specs/deferred_items.md`).
- O7 (drivers in the revision variance), O8 (point-in-time awareness) and O17 (full validation suites).
- The M stage, the post-March recursion and the B→M transition.
- The preliminary benchmark. No supersector data exists for it.
- Student-*t* errors, stochastic volatility and covariates. The model is Gaussian, as the pilot is.
- The 1979–2003 total-nonfarm leg, and any tie of the supersectors to total nonfarm.
- The paper (`docs/paper/`). The roadmap decides at the resume after this stage whether the paper uses this result.

## Anti-goals

- Changing `src/ces_revisions/pilot/`, its committed evidence in `docs/runs/stage-6/`, or the Stage 2 findings. Stage 2's tests pin them.
- Entering the NSA B rows as 12 independent observations of a benchmark year.
- A news share that changes with the host, the worker count or the shard split. Seeds depend only on the seed argument and the sector (and, for SBC, the replicate index), as in `pilot/sbc.py` (D7 of plan 11).
- A session that connects to a billed host, or rents one. The owner rents the host and starts each run.
- Quoting a share from a fit that failed Req 18 as an estimate.

## Constraints

- **Host (D1).** The owner has not yet chosen the host for the real-panel fits and the SBC. The expected host is a cloud instance with many CPU cores. The owner chooses it before the first real-panel fit. A session gives the commands and reads the run directories that the owner copies back. The pytest tiers, the prior predictive check and synthetic smoke runs stay on the Mac.
- **Req 18** (`specs/completed/ces-revisions.md`), MCMC part: four dispersed chains, rank-normalized $`\hat R<1.01`$, bulk and tail ESS above 400 for every reported share, zero post-warmup divergences, acceptable E-BFMI, and no systematic tree-depth saturation. `src/ces_revisions/runs/diagnostics.py` computes them.
- **Plan 11's 48-hour fit cap** applies to the parked joint model only. This spec does not carry it.
- **Float64 JAX.** `numpyro.enable_x64()` and `numpyro.set_host_device_count` run before the first JAX operation. Pass `devices.chain_method(n)` to `MCMC`, never `"parallel"`.
- **Python 3.14 and the uv 0.13 series**, with no new runtime dependency.
- **Network.** The stage needs no network command. Both builds are offline.

## Approaches

The owner chose among three on 2026-12-16 (D3).

- **A. Anchor reading, new `sector_model/` package (chosen).** The final benchmark enters as each supersector's March level anchor, as in the pilot. That adds no states, so each model has about 20 states. A new package reuses the pilot's layout pieces, the Kalman engine and the run harness, and leaves `pilot/` untouched.
- **B. Exact wedge, new package.** 11 lag states per sector put the 12 benchmark months in as one rank-one vector. That is about 31 states, so each step costs roughly 6 times as much (cubic in states). With M out of scope, the benchmark months add only rounding information. It is groundwork for M.
- **C. Anchor reading, `pilot/` generalized in place.** The same model as A, built by giving `pilot/` a sector argument and optional SA and T→B blocks. Less code, but it changes the model behind Stage 2's committed results and their tests.

## Decisions

All by the owner on 2026-12-16.

- **D1 — Where the runs go.** To be decided. The expected host is a cloud instance with many CPU cores, and the owner chooses it before the first real-panel fit. The spec commit records this as an amendment to the roadmap's "Where models run" line.
- **D2 — Which shares.** F→S, S→T and T→B, each NSA and SA, for each supersector. M and the post-March recursion stay deferred.
- **D3 — Approach.** Approach A.
- **D4 — Calibration.** One 100-replicate SBC on one supersector's design, at the fit's sampler settings, with Stage 2's pre-registered pass rule. Full SBC at supersector scale stays with O17.

## Design

The package is `src/ces_revisions/sector_model/`. Its units follow the pilot's split, so each one has the job of its pilot counterpart.

### Panel (`sector_model/panel.py`)

One `SectorPanel` for each supersector code in `SECTOR_ORDER` (`operators/__init__.py`). Rows are reference months from 2003-05 to the last month that has an F print. Each row holds eight cells, in thousands:

| Cell | Meaning | Source |
|---|---|---|
| `F`, `S`, `T` | NSA same-release over-the-month change at that stage | `cesvinall`, NSA levels of the release that first prints the stage |
| `anchor` | Final March benchmark level, March cells of 2004–2025 (the March 2003 anchor falls before the panel starts) | the stage-T March level plus the sector's `sector_contribution` revision in `benchmarks.parquet`, as Stage 5's wedge fixtures build it, with the reconstruction offset below |
| `aF`, `aS`, `aT`, `aB` | Change in the implied seasonal adjustment $`a=y^N-y^S`$ at that stage | `cesvinall`, the NSA and SA levels of the same release |

A NaN cell is not observed: never published, inside a lapse, beyond the panel, or a non-March anchor cell. `aB` exists only for the months that the panel labels B. Every cell records its source keys, as `pilot/panel.py` does. The adjustment cells use the published pair everywhere. This is channel (a) of Req 9. Channel (b) (O10) stays parked.

**Reconstructions (my call, from the builder check).** `reconstruction_events.parquet` lists sector recodings that move levels by up to hundreds of thousands. Examples are sector 65 in 2013 (+466 thousand) and the 40↔60 and 30↔60 recodings of 2018, 2022 and 2024. Without an offset, every anchor after an event sits far off the path of the earlier changes, and the model would read the gap as benchmark news. So each sector's anchor carries the cumulative reconstruction terms of the earlier years as an observation offset, as `_anchor_rows` and `anchor_offset` in `pilot/assembly.py` do for total nonfarm, from the Stage 5 fixtures' `reconstruction_term_thousands`. An event with no recorded size (sector 55 in 2013 and 2025) gets its own sampled level shift, Normal(0, 500 × $`w_s^{0.7}`$) thousand, which enters the offset of every later anchor (a Req 14 documented intervention). The small drift that a recoding leaves in the monthly changes (a mean absolute shift of 0.1 to 0.6 thousand, at most 43) stays in the noise, and the findings state it.

**Masks.** As in the pilot, a closing cell that a benchmark release carries is masked, and the same rule applies to `aS` and `aT`. Sector 10's 2023 revision, which the fixture infers from the archive, is used, and the findings say so.

Rounding variance follows Req 15: an NSA change differences two whole-thousand levels ($`2/12`$), an adjustment change differences four ($`4/12`$), and an anchor is one rounded level ($`1/12`$).

### State and rows (`sector_model/layout.py`)

The state is `level, slope, lagged_value`, the 11 dummy seasonal states, three NSA news states (`news_s`, `news_t`, `news_post`) and three seasonal-factor news states (`factor_s`, `factor_t`, `factor_b`). That is 20 states. The dummy seasonal follows `docs/decisions/seasonal-state.md`. The NSA news states are white noise inside the truth's innovation, as in the pilot (Req 7, Jacobs–van Norden).

**Factor news stays outside the truth (my call, from the builder check).** Req 9's $`n^A`$ is news about BLS's estimate of the seasonal factor, not about employment. So the three factor-news states are white noise that enters no other state's transition. Only the adjustment rows load on them. They are states, not row noise, because one month's $`n^A_{t,k}`$ is shared by several adjustment rows and is correlated with $`n^N_{t,k}`$. Req 9's "no second free seasonal state" holds: $`\gamma`$ is the only seasonal recursion.

**The mature seasonal component (my call, from the builder check).** $`q_t=\gamma_t+c_t\delta`$, where $`c_t`$ is 1 when five weeks, not four, separate month $`t`$'s reference week from the previous month's, and 0 otherwise. This is `five_week_interval` in `ces_revisions.collection_window`, the flag that Stage 1 uses as a control. $`\delta`$ is one sampled coefficient with prior Normal(0, 50 × $`w_s^{0.7}`$) thousand. It is Req 6's calendar term $`c'\delta`$. It adds no state: it enters $`x`$ and $`\Delta q`$ as a known regressor times $`\delta`$. The builder check measured five-week months 11 to 17 thousand above four-week months in the T-release adjustment change in sectors 60, 65, 70 and 90. Factor noise near 3 thousand cannot absorb that.

With $`\Delta x_t`$ the true NSA change and $`\Delta q_t`$ the change of the mature seasonal component, the rows are:

```math
d^N_{t,j}=\Delta x_t-\sum_{k\in\mathcal F(j)}n^N_{t,k}+e^N_{t,j},
\qquad j\in\{F,S,T\},\quad
\mathcal F(F)=\{S,T,B\},\ \mathcal F(S)=\{T,B\},\ \mathcal F(T)=\{B\},
```

```math
\Delta a_{t,j}=\Delta q_t-\sum_{k\in\mathcal F(j)}n^A_{t,k}+e^A_{t,j},
\qquad j\in\{F,S,T,B\},\quad \mathcal F(B)=\varnothing,
```

```math
b^{fin}_y=x_{\mathrm{Mar}(y)}+\xi_y .
```

The adjustment rows follow from Req 9: $`a=y^N-y^S`$, so the NSA news and noise cancel, and only the seasonal-factor news $`n^A`$ and its noise $`e^A`$ remain. The NSA B rows do not enter (see [Why the benchmark enters as an anchor](#why-the-benchmark-enters-as-an-anchor)). Here $`n^N_{t,B}`$ is the pilot's `news_post`, the monthly part of the news that T lacks.

NSA noise follows the pilot's within-month recursion, $`e_F=z_F`$, $`e_S=\rho e_F+z_S`$, $`e_T=\rho e_S+z_T`$. Factor noise $`e^A_{t,j}`$ is independent across stages and months, with one SD for each stage (my call: the simplest form that Req 15's factor-noise row allows).

### Model and priors (`sector_model/model.py`)

The model mirrors `pilot_model`. It samples the scalars and adds the panel's marginal log likelihood with `kalman_factor`, so no state is a sampled site. It runs at the pilot's `TARGET_ACCEPT_PROB = 0.95`.

- **Correlated news (Req 9).** For each stage $`k\in\{S,T,B\}`$, the pair $`(n^N_k,n^A_k)`$ is bivariate normal with correlation $`\rho^{NA}_k`$. The prior is LKJ(2) on the 2×2 correlation, which is $`(\rho^{NA}_k+1)/2\sim\mathrm{Beta}(2,2)`$. That adds three sampled scalars.
- **Crisis multiplier.** As the pilot: $`\exp(\kappa)`$ scales the non-news level shock and the S and T NSA news in March–June 2020. It does not scale the factor news (my call: Req 6 lists only the NSA terms).
- **No regime shift.** The panel starts at 2003-05, so the pilot's `shift_log_scale` and `shift_mean` are dropped.
- **Sector priors (Req 15).** Each scale's center is the aggregate center times $`w_s^{0.7}`$. Here $`w_s`$ is the sector's share of total nonfarm NSA employment over 2015–19, from the latest `cesvinall` vintage. For a LogNormal scale the log-SD is $`\sqrt{s_0^2+0.6^2}`$, with $`s_0`$ the aggregate log-SD. A HalfNormal scale is multiplied by $`w_s^{0.7}`$. Means are multiplied by $`w_s^{0.7}`$ (my call: Req 15's $`\theta`$ is shared across sectors in a hierarchy, and independent fits cannot share it, so it is fixed at its prior mean of 0.7. Its 0.6 sector spread stays in the log-SD).
- **Factor priors (Req 15).** Monthly factor news S and T: LogNormal(log 15, 0.7) at total scale. Annual factor news B: LogNormal(log 75, 0.7) per year, spread evenly over 12 months as the pilot spreads `sigma_news_annual`. Factor noise: HalfNormal(10) at total scale. All are translated by $`w_s^{0.7}`$.
- **Initial state.** The level and lagged value are centered on the sector's 2003-04 NSA level in the latest `cesvinall` vintage, and the slope on its 2002–2003 average monthly change. The SDs are wide, in the pilot's proportions (for example, 5,000 of an 89,408 level becomes about 5.6% of the sector's level). The plan sets the exact values with a source line for each, as `INITIAL_MEAN` does.

`derived()` returns the noise SDs and the six shares. Each share is the news variance of one revision over the news variance plus the noise variance of that revision, at post-2003 scale and without rounding, as the pilot's `derived()` does:

| Share | Revision | News variance | Noise variance |
|---|---|---|---|
| `share_s` | NSA F→S, monthly | $`\sigma^2_{N,S}`$ | $`\operatorname{Var}(e_S-e_F)`$ |
| `share_t` | NSA S→T, monthly | $`\sigma^2_{N,T}`$ | $`\operatorname{Var}(e_T-e_S)`$ |
| `share_b` | NSA T→B, one benchmark year | $`\sigma^2_{N,B,\text{annual}}`$ | $`12\operatorname{Var}(e_T)+2\sigma^2_\xi`$ |
| `share_s_sa`, `share_t_sa` | SA F→S and S→T, monthly | $`\operatorname{Var}(n^N_k-n^A_k)`$ | NSA noise variance of the same revision plus $`\operatorname{Var}(e^A_{k}-e^A_{k-1})`$ |
| `share_b_sa` | SA T→B, one benchmark year | $`12\operatorname{Var}(n^N_B-n^A_B)`$ | $`12\operatorname{Var}(e_T)+2\sigma^2_\xi+12\operatorname{Var}(e^A_B-e^A_T)`$ |

The T→B revision of a benchmark year sums 12 monthly post-T news terms, less 12 third-print noise terms, plus the change between two benchmark errors. The SA revision is the NSA revision less the change in the adjustment (Req 9's identity), so its news is $`n^N-n^A`$ and its noise adds the factor noise. The plan derives each noise term from the stated rows and tests it against simulation. If the plan finds the table inconsistent with the rows, the rows win, and the plan records the deviation.

### Simulator and prior predictive (`sector_model/simulate.py`)

The simulator draws parameters from the prior and panels from the model, with the real panel's mask, for the prior predictive check and the SBC. The prior predictive check runs for each supersector and again with doubled log-scale SDs, as Stage 2 did (`docs/runs/stage-6/prior-predictive-doubled.json`). It applies Req 15's checks, scaled to the sector by $`w_s^{0.7}`$. For example, the median monthly first-to-third absolute revision is usually in 20–100 thousand times $`w_s^{0.7}`$, and annual March revisions are commonly below 0.5 percent of the level. A failure adjusts the priors before any fit is read. The checks run on the Mac.

### SBC (`sector_model/sbc.py`)

One run: 100 replicates on the design of sector `10`, mining and logging, at the fit's settings (target acceptance 0.95, four chains). This is my call: it is the smallest sector, so rounding is largest against its revisions, and it is the hardest case for separating noise from news. The pass rule is Stage 2's, pre-registered: every quantity passes the γ-ECDF test at the Bonferroni level $`0.05/n`$. For each of the six shares, the median contraction is at least 0.25, and at most 5% of the replicates have a posterior z-score beyond 3 (`pilot/sbc.py`, `FAMILY_ALPHA`, `CONTRACTION_MIN`, `LARGE_Z`, `LARGE_Z_SHARE_MAX`). Replicates are sharded as the pilot's are: each shard has its own `--start` and `--stop`, and `sbc-summary` exits 1 and names any missing replicate. A failed SBC stops the stage before the 11 fits are read, and the session reports to the owner.

### Fits and parallel runs (`scripts/sector_model_run.py`)

The commands follow `scripts/pilot_run.py`: `prior-predictive`, `fit --sector CODE`, `sbc`, `sbc-summary`, `shares` and `shares-report`. Each fit is one process with four host devices, one chain on each. The command takes a cap on the CPU threads that XLA may use (`--threads`), so that 11 processes side by side do not compete for every core. The run directory goes to `data/runs/` through `ces_revisions.runs`, with its provenance. The spec gives the owner one command line for each fit, and one loop that starts all 11 side by side on the chosen host. The plan writes both, and the run commands never depend on which host runs them.

### Failure rule

A fit that fails Req 18 is refit once with target acceptance 0.99 and `max_tree_depth` 12, with the same seed. If the refit also fails, the findings report that sector as failing Req 18, with its diagnostics, and give no share for it as an estimate. The stage then exits only with the owner's ruling. This rule is mine, set before any fit, so that one sector cannot stall the stage without a record.

### April 2020 check

For each fit, the pilot's April 2020 check (`pilot/checks.py`, `april_2020`) runs on the sector's smoothed NSA change. It needs the whole 90% interval within ±5% of the T print. The findings report the result for each sector. A failure is flagged and does not void the shares (my call: Stage 2 used the check to choose a layout, and Stage 10 has no layout choice).

### Findings and report

- `shares` summarizes the 11 fitted runs into `docs/runs/stage-10/news-shares.json`: for each sector and share, the posterior median and 90% interval, with the run directory, its seconds, its host and its Req 18 status. It refuses a run that was fit to other data than the current panel, as `pilot_run.py shares` does.
- `shares-report` rewrites the generated table of `specs/findings/ces-revision-drivers-stage-10-findings.md` from that JSON alone. A test checks that the table is `shares-report`'s rendering of the JSON, as `tests/test_pilot_news_shares.py` does for Stage 2.
- The findings also show the national NSA F→S and S→T shares from Stage 2 beside the supersectors, and state that they cover 1979–2026, not 2003–2026. They also give the SBC verdict, the prior predictive results, the April 2020 checks, the measured cost of each fit and of the SBC, the host (D1), and the sessions used.
- The prose names the six shares in words at first use. It states the limits: independent fits with no cross-sector factor, no M, no preliminary benchmark, Gaussian errors, channel (a) only, and calibration on one sector's design.
- Small JSON evidence goes to `docs/runs/stage-10/`, and run directories to `data/runs/`.

## Sequence

1. Panel, with tests on the built data: cell counts, the March-only anchors, the B-only `aB` cells, and a hand check of a few cells against `cesvinall`.
2. Layout and state-space arrays, with unit tests of each row against the equations above.
3. Model, priors and `derived()`, with a test of each share's noise term against simulation.
4. Simulator, prior predictive check for each sector (on the Mac), and the doubled-SD check.
5. A synthetic recovery smoke fit on the Mac, in the `slow` tier.
6. Commands, run harness wiring and the parallel launch loop.
7. **Owner gate:** the owner chooses the host (D1) and runs the SBC there. The session reads the copied-back shards and runs `sbc-summary`.
8. **Owner gate:** one timed real-panel fit of one sector. The session reports its seconds and leapfrog steps, and its projection for the other 10 fits, and the owner decides how to run them.
9. The other 10 fits, then refits under the [failure rule](#failure-rule) where needed.
10. `shares`, `shares-report` and the findings file.

Steps 1 to 6 need no rented host. Steps 7 to 9 run on the owner's host.

## Left to the builder

- The exact initial-state values and their source lines.
- The exact form of each share's noise term, derived from the rows and tested against simulation.
- Warmup and sample counts, if the run harness's defaults (1000 and 1000) do not meet Req 18's ESS. The plan states any change.
- The prior predictive statistics' code, on the pattern of `pilot/checks.py` and `docs/runs/stage-6/prior-predictive.json`.
- The launch loop's form on the chosen host.
- Whether the rounding of the NSA and SA levels shared by an NSA row and an adjustment row is modeled as correlated, or left independent with a stated reason.
- Rebuilding `data/operators/` with `scripts/operator_artifacts.py build` in a fresh worktree, beside the two panel builds.

## Rollout

> Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 10 — on plan completion, tick the stage and
> re-validate later stages against what shipped.

The spec commit also amends:

- The roadmap's "Where models run" line, with D1.
- `specs/deferred_items.md`, with a new section for what this stage leaves out: the M stage, the post-March recursion and the B→M transition; the exact rank-one wedge; and the preliminary benchmark, which has no supersector data. The parked items in § ces-revisions-roadmap whose Done when reads "the stage that delivers O6 ticks" get a note: Stage 10 covers the final-benchmark anchor of parked Stage 8 and channel (a) of parked Stage 9 for each supersector only. Their remaining parts, and all of parked Stage 7, wait for the joint model item.
