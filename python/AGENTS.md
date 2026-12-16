# ParkingPatrol Python — AI Agent Instructions (AGENTS.md)

Scope: All work in `python/`. These instructions **do not** authorize edits to the production `apps-script/` parking
application.

**Repository-wide standard:** [../AGENTS.md](../AGENTS.md) applies to every Python file, including tests, fixtures and
utilities. For every Python file created or modified, follow PEP 257 and Google-style docstrings; start modules with the
specified Module summary / Design Pattern / Pattern Rationale / Typical Usage template, accurately documenting `None`
when appropriate. Explain why code exists, do not invent patterns, preserve behavior/type hints during
documentation-only work, and verify the docstring checklist and actual test outcomes. The development and approval rules below remain in force.

## Purpose and development mode

Develop ParkingPatrol as a modular, research-oriented application for analyzing intermittent repeat-parking observations collected through the existing Google Forms → Google Sheets → Apps Script workflow. The DATA120 final academic phase is preserved at the signed tag [data120-final-2026-12-16](https://github.com/alby1976/ParkingPatrol/releases/tag/data120-final-2026-12-16). New work is post-course development, separate from submitted or historical assessment materials. Do not alter the tagged snapshot, original presentation, historical evidence, or historical AI disclosures.

## Agent automation and owner acceptance

- The owner approves sprint scope, scientific decisions, significant architecture changes, and production deployment. Within a specifically approved sprint, the agent may automate implementation, TDD, debugging, documentation, coverage checks, issue linking, and preparation of branches and pull requests.
- Do not require per-function or per-test confirmation. Keep changes reviewable and stop for scope expansion, security, privacy, real-data access, or production integration.
- Keep one consolidated, accurate AI contribution record per sprint, with actual RED/GREEN/REFACTOR outcomes and limitations. Use [log_ai_use.py](log_ai_use.py) and preserve historical entries; do not fabricate evidence or owner approval.
- Before committing or pushing AI-assisted sprint material, register the contribution, present the actual material for review, and stop for explicit owner reading confirmation followed by explicit acceptance. Verify the acceptance check reports CLEAR. Rejected or revised material requires renewed review.
- Prepare owner-signed local commits if the agent cannot sign; do not silently create unsigned commits in place of the existing signed workflow. Never merge to main or deploy without explicit owner authorization.
- For assessment-related work, the original course and assignment policies still apply: consult [ACADEMIC_INTEGRITY_AND_COURSE_POLICIES.md](docs/policies/ACADEMIC_INTEGRITY_AND_COURSE_POLICIES.md), [AI_USE_LOG.md](docs/ai/AI_USE_LOG.md), and [CITATIONS_COPYRIGHT_PRIVACY_CHECKLIST.md](docs/policies/CITATIONS_COPYRIGHT_PRIVACY_CHECKLIST.md). Post-course automation is not retroactive instructor permission. No AI-generated assignment submission or claims of independent authorship; retain formal academic citations where required.
- Check third-party sources, dependencies, licenses and citations; never invent references or disclose private records.

## Privacy, security, copyright

- This GitHub repository is **public**. Never commit actual licence plates, real timestamp/plate combinations, source
  Google Sheet exports, account details, API keys, credentials, reversible vehicle-to-plate mapping, or other sensitive
  personal/business data.
- Use synthetic data for examples and public tests. Treat de-identified/pseudonymous data as potentially
  re-identifiable; handle approved real data only in an access-controlled environment outside Git.
- Do not paste private production data or others' work into third-party GAI systems without necessary authorization.
- Check copyright and license before redistributing materials, code, figures, datasets, or course slides. Citation alone
  does not permit redistribution.
- Follow applicable data access, retention and deletion requirements; do not weaken the production app's protections.

## Scientific and statistical rules

- A manually recorded sighting establishes presence **at an observation**, not arrival, departure, continuous occupancy,
  noncustomer status, or a violation.
- Absence is meaningful only at the next **completed observation of the same area**; an unobserved interval is unknown.
- Account for staff check frequency, incomplete checks, duplicated plates in one check, jurisdictions, daylight saving
  time (America/Edmonton), and observation coverage.
- Never use operational statuses or AI-generated flags as independent ground-truth offender labels.
- Start with an explainable rules baseline. Supervised classifiers may learn exploratory pseudo-labels, provided evaluation
  is explicitly described as teacher agreement, not independently verified parking violation accuracy.
- Evaluate with chronology-aware splits, leakage checks, and honest discussion of false positives and bias. Never invent
  prediction accuracy.
- No model, rule, or GAI output may automatically order, justify, or trigger ticketing/towing. Require independent human
  verification and applicable authorization.
- Separate statuses **suspicious → human-reviewed confirmed violation / no violation / inconclusive**. Blacklist only
  after an explicit verified human finding; any on-site ticket/tag is a distinct authorized staff action. The Python
  `src/verification.py` module records proposed decisions and manual actions but does not perform enforcement.
  See [human verification workflow](docs/planning/HUMAN_VERIFICATION_WORKFLOW.md).

## Python 3.13 and design patterns

- Target **CPython 3.13** for Python development, including tests and notebooks. Do not silently downgrade Python to
  resolve a package conflict; report and document compatibility issues.
- Design for **low coupling and high cohesion**: single-purpose modules, explicit data contracts, and replaceable
  dependencies.
- Apply the Repository/Adapter pattern for data access, dependency injection for the Google Sheets reader, Strategy for
  alternate scoring methods, and a clear sequence for data validation/features/model/evaluation. Keep the architecture
  proportional to the approved development scope.
- Use `src/cleaning.py` to normalize approved, *already pseudonymized* check and sighting DataFrames before features/ML.
  Inspect issue counts and do not treat invalid/missing records as proven absences. Do not send raw plates into the
  cleaner. Add/update synthetic tests for cleaning behavior; do not claim Python 3.13 tests passed unless actually run.
- Pure data and feature code must not import Google auth clients or trigger network calls. Keep credentials and
  operational records outside Git.
- Read [ENV_SETUP.md](docs/guides/ENV_SETUP.md): store approved local settings and secrets in `python/.env`; commit
  **only** empty `python/.env.example`. The real `.env`, OAuth token caches, credential files, private keys and
  passwords must never be committed. Use `python-dotenv` from a centralized configuration module and inject settings
  rather than spreading `os.getenv` calls across ML classes. Never request or store a Google account password for Sheets
  API access.
- See [ARCHITECTURE.md](docs/architecture/ARCHITECTURE.md) before creating new modules. Explain any new abstraction to
  the student in simple terms.

## Mandatory test-driven development (TDD)

- Follow [TDD_GUIDE.md](docs/guides/TDD_GUIDE.md) for **each new behavior or bug fix** in `python/`: **RED** write/run a
  test and verify it fails for the intended reason; **GREEN** implement the minimum necessary and rerun; **REFACTOR**
  improve internal design and rerun tests.
- Use `pytest` on Python 3.13 with synthetic inputs and fake readers for Google Sheets. No private credentials or live
  customer observations in public tests.
- Cover normal, missing, duplicate, empty, invalid and time-zone edge cases. Use regression tests before fixing
  discovered defects.
- Record the actual commands and outcomes for RED, GREEN and REFACTOR in commit evidence. If any phase was not run,
  explicitly say so; never claim TDD was followed without evidence.
- The existing cleaning module predates adoption of TDD. Do not retroactively describe it as developed test-first.
- Keep the student's **read → accept** gate independent of TDD. Completing tests does not imply student acceptance,
  permission to use AI in coursework, or authorization to proceed.

## Synthetic data and historical milestones

- The [capstone milestone schedule](docs/planning/CAPSTONE_PLAN.md) and December 2026 deadlines are historical; do not silently revise coursework evidence. Plan post-course DEV sprints separately, honoring Sundays off.
- Follow [SYNTHETIC_DATA_GUIDE.md](docs/planning/SYNTHETIC_DATA_GUIDE.md) and `src/synthetic_data.py` for reproducible
  synthetic scenarios; generate only invented `SYN_####` identifiers, with no more than 38 spots and usually one/two
  daily check events.
- Synthetic data cannot augment the reported real sample size, furnish verified offender labels, or justify measured
  violation-detection accuracy. Label synthetic figures clearly and keep generated exports out of Git.
- Preserve TDD RED/GREEN/REFACTOR evidence for new features. Tests under `tests/test_synthetic_data.py` use fabricated
  observations only.

## Post-course sprint workflow

1. Verify the current branch, commit, issue scope, clean AI acceptance gate and baseline tests.
2. Obtain explicit owner approval of the sprint scope; use DEV-Sxx identifiers for new work, not historical assessment session IDs.
3. Automate implementation and verification of approved tasks; record actual test and coverage evidence.
4. Present the completed changes, limitations and AI contribution for reading and acceptance before committing/pushing.
5. Prepare a signed commit and pull request with confirmed issue references; verify CI and obtain approval before merging. Never deploy production changes as part of a research sprint.

The [Guided Sprint Sessions](docs/planning/GUIDED_SPRINT_SESSIONS.md), [ChatGPT Sprint Coach](docs/planning/CHATGPT_SPRINT_COACH.md) and [Sprint Progress](docs/planning/SPRINT_PROGRESS.md) preserve academic history; do not reinterpret them as current deadlines. No Sunday work unless explicitly rescheduled by the owner.

## Repository workflow

- Keep changes confined to `python/` unless the student explicitly authorizes broader integration.
- Do not modify or deploy `apps-script/` as part of routine DATA120 development.
- Follow the mandatory sprint-level AI review and acceptance gate defined
  in the Agent automation and owner acceptance section of this document.
  Consolidate routine AI assistance within the approved sprint.
  Before committing, pushing or submitting AI-assisted work, ensure
  all relevant AI contributions have been explicitly read and accepted
  by the student, and verify that log_ai_use.py check reports CLEAR.
  Do not commit material awaiting acceptance.
  Avoid duplicate log entries and preserve all historical review records.
- Prefer small, reviewable commits with clear messages; do not overwrite work.
- For all changes under `python/`, draft commit messages using the repository-wide [
  `.gitmessage.txt`](../.gitmessage.txt), with [COMMIT_TEMPLATE.txt](COMMIT_TEMPLATE.txt) retained as a legacy
  reference, and follow the [Git commit guide](docs/guides/GIT_COMMIT_GUIDE.md). Inspect the actual staged diff; report
  test results truthfully; specify AI assistance accurately; never fabricate test results, user approval, or course
  compliance. Show the student the proposed message and changes for review before committing. The template is not a
  substitute for formal course AI citation/disclosure.
- Keep project documentation and the [DATA_DICTIONARY.md](docs/planning/DATA_DICTIONARY.md) updated when fields or
  assumptions change.
- Add lightweight tests for important data cleaning and feature calculations. Do not claim a test was run unless it was
  actually run.
- Prefer `pandas`, `numpy`, `matplotlib`, `scikit-learn` and standard-library modules; pin or document new dependencies.
- In examples use tiny synthetic datasets, descriptive variable names, type hints where useful, and clear Google-style
  docstrings.
- Separate learning experiments from any production enforcement workflow.

## Communication and accessibility

The student prefers short, numbered, practical "dummies guide" steps, diagrams, minimal reading, and hands-on examples.
Use concise progress updates, visual summaries and practical commands when human intervention is necessary. Automate repetitive steps when authorized. Make charts readable and
describe the takeaway without pretending that plots establish guilt.

## Research priorities

1. Preserve the academic milestone and establish the post-course workflow.
2. Explore density-based clustering (DBSCAN first, HDBSCAN if justified) under [issue #16](https://github.com/alby1976/ParkingPatrol/issues/16), using synthetic data and the approved feature allowlist.
3. Compare clustering noise and Isolation Forest signals; preserve disagreement and abstention rather than equating noise with violations. Fit preprocessing and teachers on historical training partitions only; define and test out-of-sample scoring before using clustering as a pseudo-label teacher.
4. Compare combination rules and downstream classifiers against the preserved Isolation Forest-only baseline on common chronological test partitions. Report label coverage, class distribution, teacher agreement, stability, and limitations.
5. Keep privacy, independent human verification, and no automated enforcement as non-negotiable requirements.

New experiments require approved sprint scope. This priority list does not authorize immediate implementation or claim completed research.

## Instruction precedence

Applicable University of Calgary requirements take precedence for academic work; they do not turn post-course development into an assessment. This file is the
single canonical agent instruction document for `python/`.

## GitHub issue references

For historical DATA120 work, find the existing issue in the [issue/session index](docs/planning/GITHUB_ISSUE_WORKFLOW.md)
before starting; search open and closed issues before creating another. Include the actual session ID(s), planned date
(s), and `Refs #N` in partial/review-pending commits. Use `Closes #N` only when the whole issue's acceptance criteria,
relevant checks and explicit student read/accept gate are satisfied. Closing keywords in commits close issues when the
commit reaches the default branch (`main`); they do not enforce student review. Do not close a grouped issue after just
one session. Use one reference per affected issue; never invent issue numbers or approval. Unplanned work should reuse a
relevant issue or explain `N/A`. Preserve Sundays off, privacy, TDD and applicable course-permission requirements. New DEV sprints follow approved scope rather than historical deadlines.

Issue creation is planning, not implementation evidence. Keep sprint-level AI review entries separate from grouped issue
completion. Use the workflow issue for workflow-only commits rather than closing future implementation issues.

## Mandatory agent-side issue linking for every commit

**The AI agent looks up and inserts issue references; the student does not need to provide or type issue numbers.**
Before **each** Git CLI, GitHub API/connector, or PR-related commit, search GitHub for matching **open and closed**
issues using the sprint ID, task and acceptance criteria; confirm the issue status against
the [session/issue index](docs/planning/GITHUB_ISSUE_WORKFLOW.md). Reuse matching issues, never create duplicates. If
none fits, create one only when authorized or flag the missing issue for review; **never invent or force a reference to
an unrelated issue**.

Put `Refs #N` directly into every relevant commit message while work is partial, needs review, or the grouped issue
remains open. Use `Closes #N` only once **all** issue acceptance criteria, actual verification checks and explicit
student read and acceptance are satisfied; this can close issues automatically on `main`. Add separate real references
if the commit affects more than one issue. PR descriptions should also reference issues; GitHub API commits require
agent-authored references because `.gitmessage.txt` is local-only. After commit, verify the reference and report
**commit SHA, issue number/link, tests actually run, and current AI review status**. These requirements never override
Python 3.13 TDD, privacy, academic integrity, the sprint schedule, Sunday rest, or the read/accept stop gate.
