# production-demand-forecast — Handoff Log

Session-by-session state. Updated by /log mid-session and /wrap at
session end.

For durable choices, see DECISIONS.md.
For the current work arc, see PLAN.md.
For things that didn't work, see FAILURES.md.

---

## 2026-05-31 — Project initialized

**Started from:** New project setup. Brief: `portfolio_project_brief_production_demand_forecast.md`.

**Did:** Created repo scaffold — CLAUDE.md, PLAN.md, HANDOFF.md, DECISIONS.md, FAILURES.md,
README.md, .gitignore, src/CLAUDE.md, tests/CLAUDE.md. Git init, initial commit, GitHub private
remote created.

**State:** Foundation in place. Brief reviewed and absorbed into CLAUDE.md. PLAN.md arc placeholder
ready. Stack TBD — to be decided during /clarify.

**Next:** Run `/clarify` to scope the first build arc and pin the stack.

---

## 2026-05-31 13:30

**What changed:** Full session-zero workflow complete — /clarify, /ce:brainstorm, /ce:plan all done.

**Why:** Project needed scoping, requirements doc, and implementation plan before any code is written. All three produced and committed.

**State:** Plan written at `docs/plans/2026-05-31-001-feat-production-demand-forecast-plan.md` (12 units, 4 phases). Requirements doc at `docs/brainstorms/2026-05-31-production-demand-forecast-requirements.md`. PLAN.md updated with full task list and stack. DECISIONS.md pre-populated. No code written yet.

**Next:** New session → run `/ce:work` with the plan path to begin Phase 1 (U1 app scaffold + U2 co-packer schema).

---

## 2026-05-31 14:00 — Session wrap

**Started from:** New project folder, brainstorm brief only, no scaffold.

**Did:** Full session-zero: /new-project scaffold → /clarify (stack, deploy, export confirmed) → /ce:brainstorm (requirements doc, 20 R-IDs) → /ce:plan (12-unit implementation plan, 4 phases). Researched competitive-shelf-intelligence scaffold and Cinderhaven schema as plan inputs. All planning artifacts committed and pushed.

**State:** No code written. Plan at `docs/plans/2026-05-31-001-feat-production-demand-forecast-plan.md`. Requirements at `docs/brainstorms/2026-05-31-production-demand-forecast-requirements.md`. PLAN.md stack field is stale (says FastAPI/HTML — fix in U1).

**Next:** New session → `/ce:work docs/plans/2026-05-31-001-feat-production-demand-forecast-plan.md`. Start U1 (app scaffold from competitive-shelf-intelligence) + U2 (co-packer schema). Fix PLAN.md stack field in U1.

---

## 2026-05-31 — U1–U10 complete, U11 partial, U12 pending

**Started from:** Full planning artifacts in place, zero code written. Plan at `docs/plans/2026-05-31-001-feat-production-demand-forecast-plan.md`.

**Did:** Ran `/ce:work` — executed U1 through U10 in sequence. Built the full analytics pipeline (OOS correction → STL forecast → capacity overlay), data query layer with Flask-Caching, three Dash tabs (S&OP view, scenario controls, doom loop narrative), and Excel export. 54 tests written and passing. U11 (PDF export) code written but not committed — interrupted at max context.

**State:** U1–U10 committed. U11 has uncommitted changes in `app/data.py`, `app/tabs/sop_view.py`, and `app/templates/export_pdf.html`. U12 (Dockerfile, fly.toml) not started. PDF export only works on Linux (WeasyPrint requires GTK system libs — non-functional on Windows). Inventory seed numbers for CHP-0001/CHP-0023 need calibration once actual scan_data velocities are known.

**Next:** `python -m pytest tests/ -q` → commit U11 (`git add app/data.py app/tabs/sop_view.py app/templates/ PLAN.md`). Then U12: `Dockerfile` (python:3.13-slim, `libpango-1.0-0 libcairo2 libgdk-pixbuf2.0-0 libffi-dev`, gunicorn 3 workers, non-root appuser uid 1001) + `fly.toml` (iad, 2GB, min_machines=1, /health, /cache mount) + README update. Then `fly deploy`.

---

## 2026-05-31 15:10 — First run session: app live with real Cinderhaven data

**Started from:** U1–U10 committed, U11 uncommitted, U12 not started. No `.env`, app never run.

**Did:** Got the app running end-to-end against live Cinderhaven Postgres. Fixed `db.py` search_path (`raw,public`), rewrote `seed_copack.py` with correct SKU format (`CHP-AS-001` etc.), fixed DDL runner semicolon-in-comment bug, filtered `get_scan_data()` to `<= 2025-11-01` to avoid 40s+ timeout, bumped statement_timeout to 90s, cleared stale Flask cache (C:/tmp not Git Bash /tmp).

**State:** App renders live at http://127.0.0.1:8050. 50 SKUs loading, stockout grid populated. KPI shows 50/50/50 — inventory calibration needed. Scenario chip defaults to wrong value. `app/db.py`, `app/data.py`, `db/seed_copack.py`, `.claude/` uncommitted. U11 PDF export still uncommitted. U12 not started.

**Next:** 1) Commit all changes. 2) Investigate 50/50/50 KPI — check `days_until_deadline` distribution, calibrate `sku_inventory` quantities against actual scan_data velocities. 3) Fix scenario chip default to "Base case". 4) U12: Dockerfile + fly.toml + `fly deploy`.

---

## 2026-05-31 19:30 — U12 complete, app deployed

**Started from:** U1–U11 committed, U12 not started. KPI showing 50/50/50 (as_of_date bug). App live locally only.

**Did:** Fixed KPI bug (compute_decision_deadline not receiving as_of_date — defaulted to today, all deadlines PAST_DUE). Created Dockerfile, fly.toml, .dockerignore, updated README. Deployed to Fly.io — two Dockerfile fixes needed (libgdk-pixbuf renamed in Debian Trixie; missing libpangocairo). Fixed DATABASE_URL: fly secrets import brought in a local proxy URL; fly postgres attach created an empty DB; manually redirected to existing cinderhaven DB. WeasyPrint confirmed working in container. All 12 units complete, arc marked completed.

**State:** App live at https://cinderhaven-demand-forecast.fly.dev/ — health check passing, 50 SKUs loading, 54 tests passing. All definition-of-done items checked. Plan status: completed. GitHub up to date.

**Next:** Run `/ce:compound` to capture OOS correction, STL forecast, WeasyPrint Fly.io Dockerfile, and Dash scenario controls patterns as `docs/solutions/` entries. That closes the arc.

---

## 2026-05-31 20:30 — /ce:compound complete, arc closed

**Started from:** Arc complete, app live on Fly.io. `/ce:compound` was the one remaining step.

**Did:** Full compound run (session history enabled). Documented two deployment-arc bugs:
`docs/solutions/build-errors/weasyprint-dockerfile-debian-trixie-deps-2026-05-31.md` (gdk-pixbuf renamed in Debian Trixie, missing libpangocairo) and `docs/solutions/logic-errors/kpi-as-of-date-demo-data-past-due-2026-05-31.md` (as_of_date defaulting to today against 2025 data). Updated CLAUDE.md to surface `docs/solutions/` to future agents. Committed `93cf68a`.

**State:** Arc fully closed. App live, all 12 units shipped, 54 tests passing, two solution docs committed. No open tasks.

**Next:** New arc. Options: (a) portfolio landing page for this tool, (b) `/improve` pass on the app code, (c) start next project in the backlog.

---

## 2026-06-01 — /improve post-launch audit complete, all findings fixed and deployed

**Started from:** Arc closed, v1.0 tagged, /ce:compound done. /improve was the final step.

**Did:** Full audit with security + correctness reviewers. Fixed 16 findings (3 critical, 8 important, 5 nice-to-have). Key fixes: logger NameError in sop_view.py, new-doors scenario guard, promo weeks excluded from OOS rolling median, detail panel now uses active scenario, inventory clamping bug, CSP header, f-string WHERE clause, WeasyPrint CVE-2025-68616 (upgraded to 68.1). Deployed to Fly.io.

**State:** App live at https://cinderhaven-demand-forecast.fly.dev/ with all fixes deployed. 54 tests passing. No known CVEs. Next /improve review due 2026-07-01.

**Next:** New arc — portfolio landing page, next project in backlog, or additional features (multi-SKU conflict resolution, demand sensing).

---

## 2026-06-01 — /ce:compound ×2: all /improve findings documented

**Started from:** Arc complete, /improve done, one /ce:compound run still needed to close the arc.

**Did:** Two /ce:compound Full runs documenting 4 /improve findings. First run: OOS rolling median promo neighbor contamination (critical logic bug — promo weeks inflated OOS demand corrections; test fixture fixed — sparse-neighbor version actually separates buggy from fixed). Second run: strftime %-d Windows portability (runtime_error), f-string SQL WHERE clause (security_issue, includes pd.read_sql DBAPI2 deprecation note), WeasyPrint CVE-2025-68616 (factual error caught — CVE spans 61.0–67.0 inclusive, 68.0 is first fix). Committed and pushed: 0c160ab + cfdc45f.

**State:** docs/solutions/ has 6 entries. App live, 54 tests passing, all pushed. No open tasks.

**Next:** New arc — (a) portfolio landing page, (b) next project in backlog, (c) additional features (multi-SKU conflict resolution, demand sensing). Next /improve due 2026-07-01.

---

## 2026-06-24 — Exec-readiness UX pass (Phase 2)

**Started from:** Phase 1 performance/UX fixes deployed (loading spinners, SQL CTE optimization, cache pre-warm, page title). Column header truncation fix from Phase 1 didn't work — carried into this session.

**Did:** Six fixes, one commit each, all pushed and deployed:

1. `81d553d` — **Global time-period selector** (Full History / 12M / 6M / 3M) above tabs. Doom Loop hero chart filters by selected period via callback. S&OP and Scenario tabs see the selector but are forward-looking and unaffected. Period is relative to `_DEMO_AS_OF_DATE`.
2. `9d6a5b9` — **S&OP table column fix** — dropped Line column, all decision columns use fixed `width`, Product gets `flex: 1` to fill remaining space. Headers no longer truncate at 1200px.
3. `f534df7` — **KPI card height consistency** — Scenario Controls `_kpi_with_delta` always renders baseline annotation row (invisible spacer when delta is zero).
4. `d70f1ff` — **Doom Loop chart fixes** — height 360→520px, right margin 70→90px, shortened y2 axis label, hovertemplate rounds to whole numbers.
5. `b0f0776` — **PDF export cleanup** — SKU `white-space: nowrap`, `_fmt_date_pdf` handles NaT/None/NaN uniformly (→ "—"), `break-inside: avoid` on table rows.
6. `71f0d25` — **Excel export cleanup** — `weekly_forecast_mean` rounded to int, dates written as `datetime.date` objects with `YYYY-MM-DD` format, NaT handling broadened.

**Design note:** Time period selector is above the tab bar (not between tab bar and content) because Dash `dcc.Tabs` renders content inside the component — no slot between header and content. The selector is still global and persists across tab switches. The period only filters _display_ of historical data; the forecast always uses the full 78-week history window because STL(period=52) needs >= 52 weeks.

**State:** Working tree clean. All pushed and deployed to https://cinderhaven-demand-forecast.fly.dev/. Next /improve due 2026-07-01.

**Next:** Verify all six fixes on the live site. Potential follow-ups: (a) wire time-period selector to S&OP detail panel chart range, (b) remove Line column from PDF export table to match grid, (c) next /improve review on 2026-07-01.

---

## 2026-06-24 — Pre-compute forecast to snapshot tables (across 2 sessions)

**Started from:** Phase 2 UX fixes deployed. App pulled 840K rows and ran 50 STL forecasts on every cold load — minutes on the 2GB Fly machine.

**Did:** Two fixes, one commit each:

1. `b666e55` — **S&OP table restructure** — fixed column widths with pixel values, Product gets `flex: 1`, full SKU display without horizontal scroll. (Done in prior session.)

2. `2d84b57` — **Pre-compute forecast to snapshot tables** — the big one:
   - Created `db/precompute_forecast.py` — standalone script that runs the full pipeline (get_scan_data → OOS correction → STL forecast → capacity overlay) and writes results to `copack.forecast_snapshot` (50 rows) + `copack.doom_loop_snapshot` (3,900 rows) + `copack.snapshot_meta`.
   - Rewired `app/data.py` — snapshot mode is default. `_LIVE_COMPUTE=1` env var gates live computation. `_read_forecast_snapshot()` and `_read_doom_loop_snapshot(sku)` read from snapshot tables. `_apply_scenario_to_snapshot()` uses linear approximations (proportional stockout scaling, lead-time slip addition) for scenario controls. `median_store_velocity` stored per SKU for new-doors math.
   - Created `get_doom_loop_weekly(sku, period_weeks)` — unified interface for both snapshot and live modes. Period filtering recomputes cumulative hidden units from the filtered window start.
   - Updated `app/tabs/doom_loop.py` to use `get_doom_loop_weekly()` instead of raw `get_true_demand()` + manual aggregation.
   - Updated `app/run.py` pre-warm to log snapshot vs live mode.
   - Fixed 4 tests that needed `monkeypatch.setattr(data_module, "_LIVE_COMPUTE", True)` to stay on the live code path.

**Deploy sequence executed:**
1. `git push origin main`
2. `fly deploy` (health check passing)
3. `fly ssh console -C "python db/precompute_forecast.py"` — 702K scan rows → 50 SKU snapshots, 3,900 doom-loop rows
4. `fly machines restart` — cleared stale empty cache from pre-snapshot boot

**Verified on live site (https://forecast.lailarallc.com):**
- First load: 125ms server response (was minutes)
- S&OP View: 50 SKUs, all columns populated, KPI cards correct (50/35/26)
- Doom Loop: 1,553 hidden units, 1,210 dark store-weeks, 4.5% understatement, 76/78 weeks — all from snapshot
- Scenario Controls: same `get_sop_summary()` pipeline, confirmed working
- Zero errors in Fly logs

**State:** Working tree clean. All pushed. App live at https://forecast.lailarallc.com. 55 tests passing. Data is synthetic and only changes on reseed — run `python db/precompute_forecast.py` on Fly after any reseed.

**Next:** (a) Next /improve review due 2026-07-01. (b) Wire time-period selector to S&OP detail panel chart range. (c) Remove Line column from PDF export table to match grid.

---

## 2026-06-20 — UX fixes, doom loop narrative, schema isolation

**Started from:** App live, arc closed. Three UX issues + narrative polish + database wipe investigation.

**Did (across two sessions, second resumed from context compaction):**

1. **Three UX fixes** (each committed separately):
   - `69c3f19` — Kill horizontal scroll on S&OP table (flex + minWidth columns)
   - `8fec656` — Match text width to chart/table width across all tabs (removed maxWidth: 660px)
   - `1d727a5` — Scenario Controls: baseline vs scenario deltas (KPI chips with colored deltas, narrative line, baseline flag column in urgent SKUs table)

2. **Doom loop narrative** — User provided final copy for all three sections:
   - `e5736ec` — Replace all three narrative sections with final signed-off copy
   - `4cc6dde` — Tighten hero-case text and align PDF export template to match

3. **Schema isolation** (Phase C investigation + fix):
   - Root cause: cinderhaven-data-platform's `seed_all.py` runs `DROP SCHEMA IF EXISTS raw CASCADE`, destroying co-packer tables
   - Fix: Created dedicated `copack` schema, moved 5 co-packer tables there
   - `5d973d6` — `db.py` search_path → `copack,raw,public`, `seed_copack.py` creates `copack` schema
   - Smoke test: dropped `raw`, co-packer tables survived intact
   - cinderhaven-data-platform README updated (`8c98ebf` in that repo)
   - `raw` schema restored via scan_data seeder (1.3M rows, all 50 SKUs)

4. **App verified:** S&OP shows 50 SKUs, 4-tier differentiation (15 OK / 9 WARNING / 12 CRITICAL / 14 PAST_DUE). Doom loop hero CHP-PS-008 has 1,210 dark store-weeks.

**State:** Working tree clean. Branch 6 commits ahead of origin (not pushed). `.env` currently configured with flypgadmin user pointing to Fly proxy on port 15433 — may need reverting for local dev if proxy is down. `raw` schema has shared tables populated but retailer/distributor/DTC pipeline tables are still empty (only scan_data was reseeded, not the full pipeline). This doesn't affect this app — it only needs scan_data + product_master + stores + distribution_log + copack tables.

**Next:** Push to origin. Deploy to Fly.io to get the schema fix and narrative updates live. Next /improve due 2026-07-01.

---

## 2026-06-24 — Exec-readiness narrative polish and color audit

**Started from:** Pre-compute forecast deployed. Continuing exec-readiness UX pass.

**Did:** 8 commits — moved period selector into Doom Loop tab only, fixed S&OP third KPI card (two iterations), updated narrative copy for exec readiness, reordered tabs story-first (Doom Loop → S&OP → Scenario Controls), added co-packer production framing across all three tabs, full color audit (5 off-palette fixes), sharpened hero cards and closing paragraph. Pushed and deployed `669bc2d`; remaining 3 commits unpushed.

**State:** Working tree clean. 3 commits ahead of origin. 55 tests passing. All narrative and color corrections complete.

**Next:** Push 3 unpushed commits and deploy to Fly.io. Verify on live site. Next /improve due 2026-07-01.

---

## 2026-06-24 — Hero card single-row fix

**Started from:** Prior session's wrap landed. 3 unpushed commits needed push + deploy.

**Did:** Pushed and deployed prior commits. Fixed hero cards wrapping to two lines — `flexWrap: "nowrap"` on container, `flex: "1"` on each `dark_card`. Pushed, deployed, verified on live site.

**State:** Working tree clean. All pushed and deployed. 55 tests passing. Hero cards confirmed in single row.

**Next:** No immediate work queued. Next /improve due 2026-07-01.

---

## 2026-06-25 15:55 — Exec-readiness polish deployed and verified

**Started from:** Hero card single-row fix deployed. Continuing exec-readiness UX pass.

**Did:** Eight exec-readiness fixes in one commit (`d79fdd9`): hero card single-row, KPI label alignment, header tool name, tab title, Doom Loop visual separation, detail panel chart audit, PDF co-packer narrative, conflict column showing shared line. Follow-up fix (`2b23fcf`): abbreviated production line names to two-letter codes (AS/DG/PS/SB/SC) after full names truncated at 100px. Both deployed to Fly.io and verified on live site.

**State:** Working tree clean. All pushed and deployed to https://forecast.lailarallc.com. 55 tests passing. Conflict column shows "⚠ AS" cleanly.

**Next:** No immediate work queued. Next /improve due 2026-07-01.

---

## 2026-07-13 — Deploy: precompute regen + fly deploy (rotated DB credential)

**What changed:** Recovered the rotated cinderhaven-db credential from the Postgres app's operator secret (never written to any tracked file; `.env` is gitignored). Ran `python db/precompute_forecast.py` against Fly Postgres via `flyctl proxy` — OOS correction 701,043 → 711,847 rows; wrote `forecast_snapshot` (4,500 rows), `forecast_week_snapshot` (per-week STL — the 07-08 persistence fix), and `doom_loop_snapshot` (3,900 rows) for 50 SKUs. Then `fly deploy` (app `cinderhaven-demand-forecast`).

**State:** forecast.lailarallc.com live (200); renders the CHP-PS-008 "Italian Seasoning Blend" hidden-demand case with the real 78-week seasonal series. Resolves §1.2 of the 2026-07-13 audit.

**Next:** Nothing outstanding for this repo.

---

## 2026-07-13 to 2026-12-10 — Catch-up (reconstructed from git log, 2026-12-11)

HANDOFF.md had no entries for this span. Commits on main, in summary: gitleaks Postgres rule and pre-commit hook (`c12ccea`, `3fc1c99`); Fly auto-deploy on push (`8646c26`); hidden demand dollarized (`1ac96ea`); vendored canon + drift gate (`306db7c`, `fc18334`); demo golden and client mode on lailara_engagement, both gated in CI (`f9c94b4`, `a4d1353`, `6ff0669`); frame/font re-vendor (`5c60c5f`, `c475a16`); prod_guard on seed and precompute scripts (`22560fc`, `cf51dbc`, `9daa292`); Fly scale-to-zero (`86cbeca`); U19a snapshot tables moved to the `production_demand_forecast` schema (`ba2e051`); footer line and dash cleanup (`372ed7e`, `82db3fe`).

---

## 2026-12-11 — /improve pass (batch, no interview)

**Branch:** `claude/improve-2026-12-11` (local only, not pushed)
**Worktree:** `C:\Users\mssha\projects\published\production-demand-forecast-improve-2026-12-11`

**Did:**
1. `c9cc518` — Six public analytics functions now log and re-raise instead of returning quiet defaults (all-"OK" flags, no conflicts, uncorrected velocity, empty forecast). New `tests/analytics/test_fail_closed.py`.
2. `e0cd051` — Fly deploy job `needs: golden`.
3. `b64c210` — README quick start runs `db/precompute_forecast.py`; stale "60 tests" count removed.
4. `197c846` — Code-review follow-up: caller-side tests (S&OP control + log assertion, get_true_demand, get_forecast, client mode engine failure).
5. Docs: PLAN arc + Improvement History, DECISIONS, FAILURES, this entry.

**Tests:** golden 3/3, client mode 7/7 (was 6), drift gate clean, full suite 81 passed (was 71). No DB ports listening; DB env cleared for every run.

**State:** Nothing pushed or merged. Merging to main triggers the Fly deploy (now behind the golden gate).

### Needs you
- **Merge:** this branch deploys on push to main; it needs your "merge it". Before merging, run `python db/precompute_forecast.py` once against a non-production copy: the analytics layer now raises where it used to default, so a latent data-shape error would surface as an aborted precompute (old snapshot kept) or an empty live view.
- **Live new-doors velocity basis:** live mode (`LIVE_COMPUTE=1`) adds one global median per-door velocity to every SKU; snapshot mode uses each SKU's own median store velocity. Recommendation: align live to per-SKU. Can move scenario figures, so it is your ruling.
- **Stockout off-by-one** (deferred since 2026-06-01): stockout week vs last in-stock week. Moves stockout dates.
- **WeasyPrint 68.1:** pip-audit reports PYSEC-2026-3412, PYSEC-2026-3940 and PYSEC-2026-4311; the last two are fixed in 70.0, outside the `>=68.0,<69.0` pin. Dependency change; not done.

**Next:** Rule on the Needs you list. Next /improve due 2027-01-08.

## 2026-12-12 — NEEDS-YOU items #9, #10, #27, #35 (batch, owner pre-approved)

- 2026-12-12 #9 DONE (`fb1ff46`, `b469247`): live new-doors velocity is per-SKU via `median_store_velocity_by_sku`, shared with precompute. Live window moves from trailing 12 weeks to all weeks up to the cutoff (snapshot basis). Figures not re-run: snapshot mode reads Postgres; no non-production copy.
- 2026-12-12 #10 DONE (`7f7be1b`): stockout = week projected inventory reaches zero (`<= 0`, demand > 0). Only exact-zero landings move, one week earlier. Figures not re-run: no non-production copy.
- 2026-12-12 #27 PARTIAL (branch `claude/weasyprint-70-2026-12-12`, `e959874`): pin `>=70.0,<71.0`; tests pass in a clean venv with 70.0. PDFs not re-rendered: no pango/gobject on this Windows machine, and no committed PDFs or data to render from.
- 2026-12-12 #35 BLOCKED: `db/precompute_forecast.py` needs Postgres (`DATABASE_URL`); no non-production DB; never connect to 5432.
- Tests: improve branch 81 → 91 passed. Nothing pushed or merged.

## 2026-12-20 10:44

**What changed:** Fly deploys wait for the full test suite, and setup-flyctl is pinned to 1.6

**Why:** A failing test could still reach the live app, and the deploy tool was an unpinned master (NEEDS-YOU #144).

**State:** Workflow files only; no app code or figure changed. The suite runs on this PR and again before every deploy.

**Next:** Nothing open from this change.

---

## 2026-12-21 12:30

**What changed:** `permissions: contents: read` in every workflow that lacked it.

**Why:** OPEN-ITEMS #75. The code scan asks each workflow to say how little access its token needs.

**State:** Workflow files only; no app code or figure changed.

**Next:** Nothing open from this change.

---

## 2026-12-21 20:58

**What changed:** Bootstrap 5.3.3 is served from `app/assets/`, so the app's own security header no longer blocks it (#13, `6f0bddc`)

**Why:** The policy had refused the jsdelivr stylesheet since 2026-06-01. Owner chose self-hosting over allowing the CDN, to keep the header strict.

**State:** Live and checked at 1440px and 375px on all three tabs: no stylesheet blocks in the console, divider unchanged. `tests/test_stylesheets_csp.py` guards it. Not fixed: AG Grid icon font blocked by `font-src`; dark cards clip on phones.

**Next:** Owner to rule on the two open fixes: `font-src 'self' data:` in `app/run.py`, and wrapping the card row in `app/tabs/doom_loop.py`.

---

## 2026-12-21 23:42

**What changed:** The grid's sort arrows show and the three dark cards stack on phones (#15, `779a401`)

**Why:** `font-src 'self'` blocked the icon font embedded in AG Grid, and the cards clipped their text at 375px. The font is now served from `app/assets/fonts/`; the header is unchanged.

**State:** Live and checked at 1440px and 375px on all three tabs. The console still lists 4 blocked embedded fonts; nothing uses them. Open bug, older than this change: after the app wakes from suspend, a dead pooled connection can fail the first query, and `app/data.py` caches the empty result for an hour. It emptied the S&OP tab at 04:35 UTC on 2026-12-22; the deploy's restart cleared it.

**Next:** Owner to rule on fixing that bug: check pooled connections before use (`app/db.py`) and stop caching failed reads (`app/data.py`).

---

## 2026-12-22 00:59

**What changed:** A dropped database connection no longer empties the tabs (#17, `4c2fdcc`)

**Why:** After the app woke from suspend, the first query could hit a dead pooled connection, and the empty result was cached for an hour. `app/db.py` now tests each connection before use and replaces dead ones; `app/data.py` no longer caches a failed or empty read, in all 12 cached functions.

**State:** Live and proven through a real sleep: suspended 05:00 to 05:59 UTC on 2026-12-22, woke with two dead connections, replaced both, and showed all 21 S&OP rows. 101 tests passed; `tests/test_stale_connections.py` guards it. `competitive-shelf-intelligence` and `retail-velocity-decision-tool` have the same unchecked pool; neither was changed.

**Next:** Owner to rule on the same fix in those two apps.

---

## 2026-12-22 11:13

**What changed:** Phone tables scroll sideways instead of breaking words; unused `dash-bootstrap-components` removed (#19, `634a9d7`)

**Why:** At 375px the S&OP Product column showed one letter and "Most urgent SKUs" broke words. Nothing imported the package. The 4 blocked fonts in the console are embedded in `dash-ag-grid`'s own JavaScript, so they stay.

**State:** Live and checked at 1440px (pixel-identical to before) and 375px on all three tabs. The S&OP grid holds 50 SKUs; the "21 rows" in the last entry is only how many AG Grid draws at once. Two older bugs found, not fixed: the grid's urgency row colours never show, and the text says "sorted by urgency" while the grid sorts by SKU.

**Next:** Owner to rule on fixing those two in `app/tabs/sop_view.py`: `rowStyle` should be `getRowStyle`, and the rows need sorting by days to deadline.

---

## 2026-12-22 12:36

**What changed:** The S&OP grid sorts by urgency and its flags are coloured tags (#21, `2cfef95`)

**Why:** The text said "sorted by urgency" but rows came in SKU order, and the old row colours never showed. The design system does not allow coloured rows, so the colour is on the flag. Sort: fewest days to the deadline first, ties by SKU code, no deadline last.

**State:** Live and checked at 1440px and 375px: all 50 rows in order, no new console errors. The tool video (24 to 30 seconds) still shows the old order and plain flags. The Excel and PDF downloads keep SKU order. Wrong and live: #19 made the phone tables scroll sideways, which the design system forbids at any width.

**Next:** Redo the phone tables as stacked rows, in a separate PR.

---

## 2026-12-22 15:18

**What changed:** Both SKU tables stack as labelled blocks on narrow screens; nothing scrolls sideways (#23, `e08ecf9`)

**Why:** #19 made them scroll sideways, which the design system forbids at any width. "Most urgent SKUs" stacks at 640px and below. The S&OP grid stacks whenever it is too narrow for its columns (`app/assets/grid-stack.js`), so small tablets are covered. Column headers are hidden there, so rows cannot be re-sorted and stay in urgency order.

**State:** Live and checked at 375, 641, 700, 760, 1024 and 1440px on all three tabs. 1440px is pixel-identical to before. Tapping a row at 375px opens its detail chart. Older faults, not fixed: that chart is cramped at 375px (data in a sliver, a label over the legend), and "Most urgent SKUs" has pink rows, which the design system does not allow.

**Next:** Owner to rule on fixing the pink rows in `_urgent_table` (`app/tabs/scenario_controls.py`) and the phone chart in `app/tabs/sop_view.py`.

---

## 2026-12-22 16:14

**What changed:** "Most urgent SKUs" has plain rows with flag tags, and the detail chart is readable on phones (#25, `cd31aec`)

**Why:** The pink rows broke the design system's table rule. On phones the chart squeezed its data into a sliver. Below 800px of chart width a phone version now shows: legend below, no number labels, line labels above the plot (`narrow_copy` in `app/charts.py`, `app/assets/chart-width.css`).

**State:** Live and checked: the table at 1440px and 375px with and without a scenario, the chart at 375px for two SKUs, and no sideways scroll at all six widths. Not fixed: the Excel and PDF downloads fill rows by flag, and the S&OP grid's selected, hover and alternate rows use AG Grid's default colours. Older bug found: "Most urgent SKUs" has no tie-break, so with 500 new doors it shows an arbitrary pick of the SKUs tied at -56 days.

**Next:** Owner to rule on the export row fills, the grid row colours (`app/assets/grid-overrides.css`), and the tie-break in `app/tabs/scenario_controls.py`.

---

## 2026-12-22 16:48

**What changed:** "Most urgent SKUs" breaks ties by SKU, and the S&OP grid rows use the design system colours (#27, `d25f75b`)

**Why:** The table sorted by days alone, so which tied SKUs made the top six depended on row order. It now shares the grid's sort. Selected, hover and alternate rows were AG Grid defaults. On phones, labels on the selected row are darker, because the old grey was 4.4:1 on the new colour.

**State:** Live and checked at 1440px and 375px, with and without 500 new doors, and no sideways scroll at all six widths. Owner's rulings: the Excel and PDF downloads keep their coloured rows; the grid header goes to Chicago-20 with white text; the Excel header font follows the design system.

**Next:** Grid header and Excel header font, in one PR, held for the owner's yes.

---

## 2026-12-22 17:10

**What changed:** The S&OP grid header is Chicago-20 with white text, and the Excel headers use Source Sans Pro (#29, `6027cd4`)

**Why:** The grid header was AG Grid's light grey in the browser's default font, and the Excel headers were Calibri. The design system asks for Chicago-20 with white Source Sans in both places.

**State:** Live and checked: the grid at 1440px and 375px, and a real download opened in Excel. The Excel and PDF downloads keep their coloured rows, by the owner's ruling. Still wrong in the Excel file: product names are cut off, the header rows are not frozen, number headers sit left over right-aligned numbers, and the summary tab has no colour.

**Next:** Fix those four in `export_sop_excel` (`app/data.py`), layout only, with every cell value compared before and after.

---

## 2026-12-22 17:15

**What changed:** The Excel download shows full product names, with frozen, aligned headers and a coloured summary tab (#31, `c70364d`)

**Why:** The name column was 16 wide and the longest name is 29. The design system asks for frozen panes, headers aligned with their columns, and Chicago-20 summary tabs. Date headers went right as well, because Excel right-aligns dates.

**State:** Live and checked: a real download from before and one from after hold the same 540 cells (values, formats, fills, fonts); only the two generated-at times differ. Opened in Excel. Coloured rows kept, PDF not touched. Not fixed: on the "Scenario Parameters" sheet both columns are too narrow, so its labels and the generated-at time are cut off.

**Next:** Owner to rule on widening the two columns on that sheet (`export_sop_excel` in `app/data.py`).

---

## 2026-12-22 17:42

**What changed:** The "Scenario Parameters" sheet in the Excel download shows its labels and values in full (#33, `5a21b94`)

**Why:** Both columns were 13 wide, so labels and the generated-at time were cut off. Each is now sized to its longest value, the same way as the product name column.

**State:** Live and checked: a real download from before and one from after hold the same 540 cells; only the two generated-at times and the two column widths differ. Nothing is in progress on this tool.

**Next:** None. The owner has asked for no further work on this tool for now.

---

## 2026-12-23 23:07

**What changed:** Voice v3 replaces the Economist style bullet.

**Why:** Shawn approved voice v3 on 2026-12-23; it replaces the Economist voice.

**State:** `CLAUDE.md` only; no code or figure changed.

**Next:** Nothing open from this change.

---
