# DATA120 Sprint Progress

S01 environment checks were verified from student-provided PyCharm terminal screenshots and **S01 is completed**
following explicit student reading and acceptance on November 7, 2026 at 21:38:57 MST. S02's baseline tests, synthetic
generation, and eight-slide presentation outline are verified; **the complete outline was accepted on November 15,
2026**. Remaining S02/Issue #2 closure checks are not marked complete merely from this approval. S03–S31 are not
verified as completed.

See [calendar](GUIDED_SPRINT_SESSIONS.md) and [coach instructions](CHATGPT_SPRINT_COACH.md).

For each session, record ID, date, objective, actual minutes, tests observed, changed files, presentation progress, next
task, and review decision. Sundays remain free.

## S01 — Environment checks (observed by November 7, 2026)

- Status: **Completed** — student read and accepted the verified summary on 2026-11-07T21:38:57-07:00.
- Verified output: `python --version` returned `Python 3.13.14`; prompt showed active `.venv`.
- Verified Git output: `git status --short --branch` showed `main...origin/main` and `?? .idea/` at the time checked.
  This does not prove the branch is synchronized with the live remote.
- Verified ignore-rule output: `git check-ignore -v .idea/` identified `.gitignore:26`, and
  `git check-ignore -v python/.env` identified `.gitignore:17`.
- Caution: The observed `?? .idea/` entry predates the later ignore checks; if needed, re-run Git status to confirm that
  current output is clean. Ignore rules do not retroactively untrack previously tracked secrets.
- Code changes: None observed; tests: Not run / not applicable for environment checks; Python installer via `py`
  launcher was not available, but active Python 3.13.14 works.
- AI coaching/review ID: `s01-environment-20261107` (**Accepted**; read and decision timestamps both 2026-11-07T21:38:
  57-07:00).
- Related issue: [#2](https://github.com/alby1976/ParkingPatrol/issues/2) (keep issue open; S02 is still pending).
- Next: S02 baseline tests and synthetic data/slide outline on a **non-Sunday** day after required review.

## S02 — Baseline tests and synthetic data (in progress, November 9–10, 2026)

- **Status:** In progress. The privacy-test correction is accepted; the 10-day synthetic generator and complete
  eight-slide outline are **verified**; outline approval recorded on November 15, 2026. S02 issue-level acceptance
  criteria remain to be reviewed before closing #2.
- **Environment:** Python 3.13.14; pytest 9.2.0 in active `.venv` (student terminal output).
- **TDD evidence:** The initial full run reported 27 passed / 2 failed. A historical DST fixture was already corrected
  in the version tracked by Git. The unknown-check test's contradictory assertion was repaired, then strengthened with
  fictional ID `PRIVATE_TEST_CHECK_987654` and a diagnostic schema assertion; RED reproduced, GREEN focused 1 passed in
  0.69 seconds, and full regression **29 passed in 2.00 seconds**.
- **Verified
  commit:** [d29b1238](https://github.com/alby1976/ParkingPatrol/commit/d29b1238efea0e445edd3fedfcab811c5f90ea87),
  `test(cleaning): check invalid IDs stay hidden`,
  referencing [issue #4](https://github.com/alby1976/ParkingPatrol/issues/4).
- **Approval:** student explicitly read and accepted privacy-test correction; AI review ID `s02-privacy-20261110`;
  read/accept time `2026-11-10T21:47:38-06:00`.
- **Next:** run existing 10-day synthetic data generator, then create slide outline. Keep S02 and grouped issue #2 open
  until all acceptance criteria are satisfied. Sundays remain rest days.

### S02 presentation and synchronization verification — November 12, 2026

- **Synthetic generation verified:** `python python/src/synthetic_data.py --days 10 --seed 120` returned **18
  inspections, 448 fictional sightings**. Student confirmed both ignored CSVs in `python/generated/`; observations are
  synthetic, not real evidence.
- **Presentation milestone:** [PRESENTATION_OUTLINE.md](../../reports/PRESENTATION_OUTLINE.md) contains Slides 1–3:
  project/research question, staff observation collection, and real-vs-synthetic data. Actual file reviewed via staged
  diff; no private plates/credentials present.
- **Git commit:** [9b13643](https://github.com/alby1976/ParkingPatrol/commit/9b136431376b609a9d8c018f853d86484f616492),
  `docs(data120): add initial presentation outline`, `Refs #2`; one Markdown file, 49 insertions. Pushed to GitHub via
  merge [9312336](https://github.com/alby1976/ParkingPatrol/commit/93123369e8b8f88c1f2abd02d1f2946c4da047fe).
- **Local sync:** student ran `git status --short --branch` and observed only `## main...origin/main` (no tracked or
  untracked local changes shown).
- **Testing:** no tests executed for documentation-only presentation change; existing independently reported Python
  regression was 29 passed in 2.00 seconds.
- **AI review:** `s02-outline-20261112` is **Accepted**; the current outline commit message accurately describes pending
  review.
- **Remaining S02 work:** complete or revise the eight-slide skeleton and required approval.
  Keep [issue #2](https://github.com/alby1976/ParkingPatrol/issues/2) open; never close it for three slides alone.

### S02 full eight-slide outline accepted — November 15, 2026

- **Approved artifact:** [PRESENTATION_OUTLINE.md](../../reports/PRESENTATION_OUTLINE.md), complete outline for Slides
  1–8; model findings still marked as pending.
- **Student GitHub
  commit:** [f8857eb](https://github.com/alby1976/ParkingPatrol/commit/f8857eb036d98f31cb02a37561e1145fdb29be0a),
  documentation only, `Refs #2`; verified on the remote repository.
- **AI review:** `s02-eight-slide-outline-20261115` **Accepted**; reading and acceptance confirmed together at
  `2026-11-15T21:15:51-06:00`.
- **Tests:** No new tests for the Markdown change; previous student full regression was 29 passed. The existing 10-day
  synthetic generation reported 18 checks and 448 fictional sightings.
- **Remaining:** Confirm all grouped Issue #2 acceptance criteria before changing its status. The outline is not a final
  presentation with evaluated model results. No new development scheduled on Sunday.

## Recovery rebaseline proposed — November 16, 2026 (awaiting student review)

- **Reason:** As of November 15, only S01 and S02's main deliverables have recorded verification; sessions S03–S08 do
  not have complete closeout evidence. That is an evidence gap of six scheduled sessions, not proof that no code was
  written.
- **Revised calendar:** [GUIDED_SPRINT_SESSIONS.md](GUIDED_SPRINT_SESSIONS.md), recovery commit `6745a90`.
- **Revised implementation plan:** [CAPSTONE_PLAN.md](CAPSTONE_PLAN.md), recovery commit `7a4a6f1`.
- **Immediate Monday Nov 16 gate:** inspect existing cleaning/pattern-detection/test modules and S02–S08 issues; run
  baseline tests and identify the smallest missing feature/test. No source changes or tests were executed while
  preparing this revision.
- **Revised priorities:** use fictional data without waiting for live Sheets credentials; build comparable
  completed-check features; verify two-check rule; test LOF/Isolation Forest against identical features; prepare
  evidence and public-safe charts.
- **Scope cut:** optional kNN is removed from the capstone critical path. New Apps Script deployment, write-back and
  enforcement automation stay out of scope. If by Nov 21 two ML models are unready, explicitly select baseline plus one
  reliable unsupervised model.
- **Hard dates unchanged:** Dec 4 analysis freeze, Dec 8 presentation, Dec 11 submission; Sundays Nov 22, 29 and Dec 6
  remain off.
- **Approval:** The student explicitly **read and accepted** this revised plan on 2026-11-17T08:36:42-06:00
  (America/Edmonton). Review ID `sprint-recovery-20261116`. This approves the schedule, not outstanding S03–S08
  implementation or tests.
- **Git/issue caution:** GitHub-file edits may place remote `main` ahead of local PyCharm `main`; fetch/pull only after
  checking local status and avoiding overwriting uncommitted work.

## S09 — Recovery code audit accepted (November 18, 2026)

- **Status:** Audit completed and **explicitly accepted** by the student at `2026-11-18T22:01:13-06:00`
  (America/Edmonton); AI review ID `s09-audit-20261118`. This does not complete S03–S08 or close grouped Issue #4.
- **Actual baseline test command:** `python -m pytest python/tests -v`. Student supplied Windows 11 / Python 3.13.14 /
  pytest 9.2.0 terminal output: **33 passed in 18.36 seconds**, 0 failed.
- **Source inventory:** `cleaning.py`, `pattern_detection.py`, `staff_status.py`, `synthetic_data.py`,
  `verification.py`; five corresponding test modules. `features.py` and `test_features.py` not present in observed local
  inventory.
- **Reused functions:** `build_vehicle_day_features` (6 defined vehicle-day features), `mark_repeat_check_suspicious` (2
  distinct observed checks/day), and `score_anomalies` (exploratory in-sample Isolation Forest with minimum eligible
  sample and data-quality checks).
- **ID audit:** The fictional generator creates unique `check_id` values in its single area; its tests assert
  uniqueness. Cleaning explicitly excludes a `check_id` reused in multiple areas and records
  `check_id_used_for_multiple_areas`. Student confirmed **no exact assertion** for that diagnostic in
  `python/tests/test_cleaning.py` using `Select-String`. This is a targeted regression-test gap, not a verified
  production fault.
- **Remaining:** Add RED-first synthetic collision/quarantine test, then audit/extend shared comparable-inspection
  feature schema for LOF and Isolation Forest; keep future exploratory/prospective enhancements (#12/#13), optional kNN,
  bootstrapping and external datasets off critical path.
- **Evidence boundaries:** These findings are from student-shared local code excerpts and pytest output; no code files
  were changed as part of S09 audit, and no live source data or secrets were shared.
- **Next step:** Begin one small TDD regression test for cross-area inspection-ID collision in S10 / Issue #4; ask
  student to approve the actual code change before implementation proceeds.

## S10 — Cross-area check-ID regression test accepted (November 18, 2026)

- **Scope:** First S10 test-only task, **accepted**, but S10 feature engineering and Issue #4 are **not completed**.
- **Test added:** `test_check_id_reused_across_areas_is_quarantined` in `python/tests/test_cleaning.py`; fictional
  EAST/WEST duplicated check ID is excluded, collision diagnostic recorded, linked sightings omitted. Existing cleaning
  implementation unchanged; this previously untested behavior passed on first run (not a RED→GREEN implementation
  cycle).
- **Student-observed results:**
  `python -m pytest python/tests/test_cleaning.py::test_check_id_reused_across_areas_is_quarantined -v`: **1 passed in
  0.65s**. `python -m pytest python/tests -q`: **34 passed in 2.05s**. `git diff --cached --check` produced no output.
- **Git:** student committed and
  pushed [42ead3c](https://github.com/alby1976/ParkingPatrol/commit/42ead3c2117d3fa547daec0b0411aac99fd5e53b),
  `Refs #4`; GitHub remote commit verified. No private identifiers or operational data in the test.
- **AI review:** `s10-cross-area-20261118` **Accepted**, student explicitly confirmed reading and acceptance at
  `2026-11-18T22:58:16-06:00` (America/Edmonton).
- **Next:** safely synchronize local PyCharm main with updated remote documentation, then test-first review of shared
  comparable-completed-check features for LOF/Isolation Forest. Optional kNN, bootstrapping, external backup datasets,
  and future Issues #12/#13 stay deferred.

### S10 zero-completed-check regression accepted — November 18, 2026

- **Test:** `test_no_completed_checks_keeps_coverage_unknown` in `python/tests/test_pattern_detection.py`; all checks in
  the synthetic fixture marked incomplete, `SYN_B` retains one positive sighting, zero completed comparable checks and
  `NaN` observation fraction.
- **TDD evidence:** Initial student run failed `assert 2 == 0` because fixture retained two completed checks; corrected
  fixture passed focused **1 test in 1.17s** without production edits. Full suite **35 passed in 1.46s**, student
  reported; existing logic was confirmed, not newly implemented.
- **Git:** [4b8ccb8](https://github.com/alby1976/ParkingPatrol/commit/4b8ccb8a98473d2121cc803b5b1642f67bedb32c),
  `Refs #4`, uploaded and independently verified.
- **AI review:** `s10-zero-coverage-20261118` **Accepted** by explicit student reading/acceptance at
  `2026-11-18T23:41:40-06:00` America/Edmonton.
- **Remaining:** S10 feature-table design/comparison not done; grouped #4 remains open. Continue with a small audit/test
  for numeric feature eligibility for both LOF and Isolation Forest. Synchronize local Git first because AI log and
  tracker were updated remotely.

## S11 — Exploratory LOF implementation accepted (November 19, 2026)

- **Status:** S11 LOF implementation and tests **accepted** at `2026-11-19T01:12:12-06:00` (America/Edmonton); review ID
  `s11-lof-20261119`. Grouped Issue #5 remains open.
- **Commit:** [ed36ff0](https://github.com/alby1976/ParkingPatrol/commit/ed36ff0619dd99557e9432093ba27345c9f67640),
  student-created and pushed to GitHub, `Refs #5`; `python/src/pattern_detection.py` and
  `python/tests/test_pattern_detection.py`.
- **Actual TDD:** initial LOF missing-function `ImportError` RED; small-sample GREEN; scoring `NotImplementedError` RED
  and scoring GREEN; mixed duplicate-neighbour assertion RED with scikit-learn warning; conservative
  `duplicate_neighborhood` GREEN; docstring/neighbor-count refactor; student-supplied final
  `python -m pytest python/tests -q` **39 passed in 1.68s**. No additional tests run by tracking-file updates.
- **Synthetic-only study:** 18 rounds, 448 sightings, 315 eligible vehicle-day rows, 23 unique numerical feature
  patterns; largest duplicate group 74. Exploratory baseline flagged 133 vehicle-day rows; Isolation Forest flagged 32;
  LOF with 20 neighbors warned and flagged 23; exploratory LOF with 80 neighbors flagged 32 without warning, overlapping
  Isolation Forest on only 10 rows. These are not validated offender metrics.
- **Accepted safeguard:** The committed LOF function conservatively marks all 315 existing synthetic feature rows
  `duplicate_neighborhood` with **no scores**, rather than claiming none were anomalous. Results from 80-neighbour
  terminal diagnostics are not yet integrated as validated model output.
- **Next critical path:** Safely synchronize local PyCharm with the remote documentation commits, then build a
  reproducible rule-versus-Isolation Forest-versus-LOF comparison that transparently reports LOF unavailable where
  duplicate safeguards apply. Keep optional kNN, bootstrapping, external backup datasets and prospective enhancements
  #12/#13 deferred. Preserve December 4 freeze and December 8 presentation.

## S12 — Reproducible three-method comparison accepted (November 19, 2026)

- **Status:** S12 comparison implementation **accepted** on `2026-11-19T08:25:23-06:00` (America/Edmonton), AI review ID
  `s12-three-method-20261119`. Grouped issue #5 remains open pending comparison-chart, interpretation, and further
  acceptance criteria.
- **Commit:** [0754258](https://github.com/alby1976/ParkingPatrol/commit/07542580dd10b759a24d04b9e4111255462a2184),
  `Refs #5`; two files changed, 41 lines added; pushed and independently verified.
- **Implementation:** `compare_review_methods()` composes `mark_repeat_check_suspicious()`, `score_anomalies()`
  (Isolation Forest), and `score_lof_anomalies()` on the same cleaned pseudonymous vehicle-day feature rows. Separate
  rule, model flags, scores and statuses are retained.
- **Student-reported TDD evidence:** initial test failed with missing `compare_review_methods` import (RED);
  implementation passed focused **1 in 1.25s** (GREEN); full `python -m pytest python/tests -q` **40 passed in 1.61s**,
  and staged whitespace check showed no output. No additional Python tests were run for tracker updates.
- **Synthetic experiment:** Existing 10-day fictional files contain 18 inspection rounds and 448 sightings, yielding 315
  vehicle-day rows. The rule flagged **133** and Isolation Forest flagged **32**; LOF status `duplicate_neighborhood`
  for **all 315**, **not scored**. These are model review signals, not confirmed parking violations; never report LOF as
  having zero anomalies.
- **Next — S13:** Generate a reproducible, privacy-safe **synthetic-only comparison figure/table** with LOF explicitly
  marked `Not scored`; then update presentation methods/results and limitations from actual verified evidence. Avoid
  optional kNN, bootstrapping, external backup datasets and new Apps Script deployment before main deliverables.

## S13 — Synthetic comparison chart accepted (November 19, 2026)

- **Status:** Student explicitly answered **“yes”** to the S13 review and acceptance question at
  `2026-11-19T21:54:29-06:00` (America/Edmonton), AI review ID `s13-chart-20261119`. This accepts the **chart and its
  evidence only**; remaining S13 presentation interpretation and all grouped Issue #5 acceptance criteria are not yet
  complete.
- **Git:** [4a31746](https://github.com/alby1976/ParkingPatrol/commit/4a31746fa2075343a5952614c65381979dbcd3b4),
  `Refs #5`, pushed to `main`, independently verified. Three new files: `python/reports/model_comparison_chart.py`,
  `python/reports/model_comparison.png`, `python/tests/test_model_comparison_chart.py`. PNG intentionally staged with
  `git add -f` because `.gitignore` ignores `*.png` by default.
- **Reproducibility:** Script reads fictional `python/generated/synthetic_checks.csv` and `synthetic_sightings.csv`,
  builds vehicle-day features and calls the existing `compare_review_methods()` rather than hardcoding results.
  Generated chart visually inspected by student and assistant; comparison labels are readable.
- **Observed synthetic-only results:** 315 vehicle-day rows; two-check rule **133** flagged, Isolation Forest **32**
  flagged, LOF **0 rows scored** with `duplicate_neighborhood` status on all 315. The chart labels LOF **Not scored**.
  Neither anomaly flag is proof of parking violations or model accuracy.
- **Tests:** Student ran targeted `python -m pytest tests/test_model_comparison_chart.py -q`: **1 passed in 1.61s**.
  After pytest fixture cleanup, the student ran `python -m pytest -q`: **41 passed in 3.66s**. No new tests were run by
  documentation-only GitHub updates.
- **Next:** Safely pull these remotely committed acceptance notes into local PyCharm before making more edits. Continue
  S13 presentation Slides 4–6: methods, model findings, duplicate-feature limitations, and appropriate human-review
  caveats. Defer new clustering Issue #16, kNN, bootstrapping, and external datasets until required evidence is
  complete. Issue #5 remains open; December 4 freeze and December 8 presentation still apply.

## S13 — Presentation outline findings accepted (November 21, 2026)

- **Status:** Student explicitly stated **“read and accept”** at `2026-11-21T01:14:11-07:00` (America/Edmonton, MST); AI
  review ID `s13-outline-20261121`. This accepts the updated eight-slide **outline**, not a completed slide deck or
  independent model validation.
- **Commit:** [724f1c1](https://github.com/alby1976/ParkingPatrol/commit/724f1c108d1a3d184d20da493eefddae25433b65),
  `Refs #5`, pushed to `main` and independently verified. One Markdown file changed:
  `python/reports/PRESENTATION_OUTLINE.md`.
- **Changes:** Slide 4 reflects six implemented vehicle-day features; Slide 6 reports implemented Isolation Forest and
  LOF with the duplicate-neighbourhood **Not scored** limitation; Slide 7 includes the generated synthetic comparison
  chart and 133 rule / 32 Isolation Forest flags across 315 fictional vehicle-day rows; Slide 8 reports conclusions,
  sampling caveats, human-review requirement and deferred DBSCAN/HDBSCAN Issue #16.
- **Verification:** Student listed all eight headings (Slides 1–8) exactly once after correcting a duplicated Slide 7
  heading and leading-space Slide 4 heading. Git reported only an LF/CRLF advisory on Windows. Earlier S13 full `pytest`
  suite had **41 passed in 3.66s**; Markdown-only changes did not require rerunning Python tests.
- **Remaining:** Build/verify final presentation slides, evaluate interpretive and sensitivity limits as feasible, and
  ensure assignment requirements and final submission evidence are met. Grouped Issue #5 stays open until its complete
  acceptance criteria are reviewed. December 4 analysis freeze, December 8 presentation, December 11 submission remain
  unchanged. Safely synchronize local PyCharm with these remotely committed acceptance notes before further edits.

## Rubric-aligned next-work baseline — November 22, 2026 (planning update; not completion evidence)

- **Assignment rubric verified from student-uploaded D2L PDF:** 40 points ML pipeline/evaluation, 30 coding, 20
  presentation, 10 one-page summary. A **Python script or notebook** is accepted. Full presentation **must be under 10
  minutes**; upload completed paper and presentation to D2L Mini capstone dropbox.
- **Most recent student-reported evidence:** 52 Python tests passed (2.30 s), eight-slide PowerPoint rebuilt and Slide 7
  visually reviewed; local synthetic comparison 10d: 315 vehicle-day rows, rule 133, Isolation Forest 32, LOF unscored;
  30d: 965 rows, rule 409, Isolation Forest 97, LOF unscored. The 30-day sensitivity analysis was documented and merged
  through PR #22. This is *not* an independent estimate of anomaly-detection accuracy.
- **ML evaluation (40 pts):** existing results require clear exploratory analysis, sample/missingness/duplicate-pattern
  description, LOF explanation, contamination caveat, and no inferred true violations. **Not yet marked
  rubric-complete.**
- **Optional notebook:** not started/verified; existing scripts satisfy the submission format option. Consider a thin,
  reproducible narrative notebook (EDA, figures, analysis, limitations) only if it improves interpretation without
  disrupting mandatory work.
- **Presentation:** eight-slide deck exists, but an **under-10-minute timed rehearsal has not been evidenced**. Plan 8–9
  minutes. Confirm actual presentation date: Dec 8 plan vs course outline's Week 6 Dec 9 entry.
- **Submission:** Dec 11 due, exact deadline time unverified. Confirm D2L dropbox upload contents; maintain AI
  attribution and privacy checks.
- **Issue tracking:** evaluation #7, freeze #8, presentation #9, final audit #10; optional notebook
  stretch [Issue #24](https://github.com/alby1976/ParkingPatrol/issues/24). No tasks or tests marked complete merely by
  this schedule change. Sundays and Dec 4 analysis freeze unchanged.

## S15 — Inspection-process clarification recorded November 22, 2026 (student input; not implemented)

**Student-confirmed business facts:** staff inspect the full 38-space lot each time a round is performed; first round ~
10:15–10:30, second ~12:30 if workload permits (sometimes skipped), third ~15:30 if time permits or someone complains of
no parking. Thus 1–3 **completed performed** checks may occur; **a skipped round is not a partial/incomplete check**.
When a vehicle is absent at the next performed completed round, operations **assume departure by that round**, without
knowing the departure instant or whether the car returned in between; without a subsequent round, status remains
unknown. Extra checks driven by complaints can bias observed repeat rates.

**Historical synthetic baseline (still unchanged):** 10d: 18 rounds, 448 sightings, 315 vehicle-day rows; 30d: 55
rounds, 1,374 sightings, 965 vehicle-day rows. These generated runs use old 09:00/15:00 times, at most two rounds/day,
and possible incomplete checks. S15 read-only inspection coverage audit reported 10d 17 complete/1 incomplete and 30d 51
complete/4 incomplete; CSV missing-value audit reported **no missing values** in required fields. These are simulation
artifacts, not contradictions about real staff behavior.

**Status:** Workflow clarification/documentation **recorded**, synthetic generator correction, RED/GREEN/REFACTOR, new
reproducible datasets, model evaluation and final slide updates **not started or verified**. Continue under Issue #7
(with generator tests as needed). Do not alter public charts/PowerPoint until regenerated outputs are independently
checked. This documentation update required no Python tests and does not close any issue.
