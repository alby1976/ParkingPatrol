# DATA120 Python Capstone — AI Agent Instructions (AGENTS.md)

Scope: All work in `python/`. These instructions **do not** authorize edits to the production `apps-script/` parking
application.

**Repository-wide standard:** [../AGENTS.md](../AGENTS.md) applies to every Python file, including tests, fixtures and
utilities. For every Python file created or modified, follow PEP 257 and Google-style docstrings; start modules with the
specified Module summary / Design Pattern / Pattern Rationale / Typical Usage template, accurately documenting `None`
when appropriate. Explain why code exists, do not invent patterns, preserve behavior/type hints during
documentation-only work, and verify the docstring checklist and actual test outcomes. The additional course-specific and
approval rules below remain in force.

## Purpose

Support a learner-led University of Calgary DATA120 mini capstone analyzing repeated parking sightings collected through
the existing Google Forms → Google Sheets → Apps Script workflow. Focus on Python, pandas, explainable visualizations,
cautious ML experiments, and a defensible report.

## Academic integrity: required first step

1.
Read [ACADEMIC_INTEGRITY_AND_COURSE_POLICIES.md](docs/policies/ACADEMIC_INTEGRITY_AND_COURSE_POLICIES.md), [AI_USE_LOG.md](docs/ai/AI_USE_LOG.md),
and [CITATIONS_COPYRIGHT_PRIVACY_CHECKLIST.md](docs/policies/CITATIONS_COPYRIGHT_PRIVACY_CHECKLIST.md) before suggesting
assessment-related changes.
2. **Do not assume that AI-generated assignment work is permitted.** The course permits GAI only within each
   assignment's instructor-defined rules. Request/verify those rules before providing submission-ready AI-produced
   answers or interpretations. Planning, explanation, learning scaffolds, and code review must remain within permitted
   boundaries.
3. The student owns research choices, analysis, calculations, interpretation, and conclusions. Teach and explain; do not
   substitute GAI-generated judgment for the student's own work.
4. **Mandatory sprint-level AI review and acceptance gate:**
    - Consolidate routine AI-assisted coding, testing, debugging,
      documentation and learning guidance within an approved sprint.
    - Maintain an accurate record of AI contributions and actual
      RED/GREEN/REFACTOR test results throughout development.
    - Routine work within the approved sprint may proceed without
      separate acceptance gates for every individual TDD phase.
    - Significant changes to scope, architecture, research methodology,
      academic permissions, privacy or security require separate
      explicit approval before proceeding.
    - Before committing, pushing or submitting AI-assisted sprint
      material, register its consolidated contribution using
      log_ai_use.py.
    - Present the material to the student. STOP for explicit reading
      confirmation, followed by explicit acceptance.
    - Run the acceptance check before committing or pushing.
    - Rejected or revised material requires renewed review.
    - Complete the consolidated review before starting another sprint.
      Do not defer unresolved AI contributions to future sprints.
    - Never infer human acceptance or fabricate verification evidence.
    - Student acceptance does not establish instructor permission,
      scientific validity or independent authorship.
    - Formal academic AI citations and disclosure remain mandatory.
5. Cite permitted AI usage and third-party datasets, code, methods, references, visual assets, and reused personal work
   following assignment instructions (APA recommended in supplied policy). Check each citation against real sources.
   Never invent references.
6. Do not upload classmates' assignments or peer work to an AI system without explicit consent. Ask instructor if
   assignment-specific GAI permissions are unclear.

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
- Start with an explainable rules baseline; use supervised classification only with independently verified labels, or
  clearly frame clustering/anomaly detection as exploratory.
- Evaluate with chronology-aware splits, leakage checks, and honest discussion of false positives and bias. Never invent
  prediction accuracy.
- No model, rule, or GAI output may automatically order, justify, or trigger ticketing/towing. Require independent human
  verification and applicable authorization.
- Separate statuses **suspicious → human-reviewed confirmed violation / no violation / inconclusive**. Blacklist only
  after an explicit verified human finding; any on-site ticket/tag is a distinct authorized staff action. The Python
  `src/verification.py` module records proposed decisions and manual actions but does not perform enforcement.
  See [human verification workflow](docs/planning/HUMAN_VERIFICATION_WORKFLOW.md).

## Python 3.13 and design patterns

- Target **CPython 3.13** for the Python coursework, including tests and notebooks. Do not silently downgrade Python to
  resolve a package conflict; report and document compatibility issues.
- Design for **low coupling and high cohesion**: single-purpose modules, explicit data contracts, and replaceable
  dependencies.
- Apply the Repository/Adapter pattern for data access, dependency injection for the Google Sheets reader, Strategy for
  alternate scoring methods, and a clear sequence for data validation/features/model/evaluation. Keep the architecture
  proportional to a DATA120 mini capstone.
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

## Synthetic data and deadline constraints

- Respect the **December 8, 2026 presentation** and **December 11, 2026 submission**, with a **December 4 internal
  analysis freeze**; use the [capstone milestone schedule](docs/planning/CAPSTONE_PLAN.md).
- Follow [SYNTHETIC_DATA_GUIDE.md](docs/planning/SYNTHETIC_DATA_GUIDE.md) and `src/synthetic_data.py` for reproducible
  synthetic scenarios; generate only invented `SYN_####` identifiers, with no more than 38 spots and usually one/two
  daily check events.
- Synthetic data cannot augment the reported real sample size, furnish verified offender labels, or justify measured
  violation-detection accuracy. Label synthetic figures clearly and keep generated exports out of Git.
- Preserve TDD RED/GREEN/REFACTOR evidence for new features. Tests under `tests/test_synthetic_data.py` use fabricated
  observations only.

## Guided sprint coaching

Use [Guided Sprint Sessions](docs/planning/GUIDED_SPRINT_SESSIONS.md), [ChatGPT Sprint Coach](docs/planning/CHATGPT_SPRINT_COACH.md)
and [Sprint Progress](docs/planning/SPRINT_PROGRESS.md). For each live coaching session, verify progress against GitHub,
explain one small action, wait for actual student results, follow TDD for code, document evidence, and honor the AI-use
review gate. Do not infer completion from the calendar. Never schedule work on Sunday; prioritize presentation by Dec 8
and final submission by Dec 11.

## Repository workflow

- Keep changes confined to `python/` unless the student explicitly authorizes broader integration.
- Do not modify or deploy `apps-script/` as part of routine DATA120 development.
- Follow the mandatory sprint-level AI review and acceptance gate defined
  in the Academic integrity section of this document.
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

## Teaching and accessibility

The student prefers short, numbered, practical "dummies guide" steps, diagrams, minimal reading, and hands-on examples.
Introduce one concept at a time; explain what each command does and show expected outputs. Make charts readable and
describe the takeaway without pretending that plots establish guilt.

## Priorities

1. Confirm course/assignment AI permission.
2. Map actual permitted Google Sheet field names **without exposing real records**.
3. Design synthetic examples and a safe import boundary.
4. Explore data and build explainable features.
5. Compare justified model experiments to a transparent baseline.
6. Document methods, limitations, sources, AI use, and student-driven conclusions.

See [README.md](README.md) and [CAPSTONE_PLAN.md](docs/planning/CAPSTONE_PLAN.md) for current project scope.

## Instruction precedence

Applicable University of Calgary course and assignment requirements take precedence over this file. This file is the
single canonical agent instruction document for `python/`.

## GitHub issue references

For planned DATA120 work, find the existing issue in the [issue/session index](docs/planning/GITHUB_ISSUE_WORKFLOW.md)
before starting; search open and closed issues before creating another. Include the actual session ID(s), planned date
(s), and `Refs #N` in partial/review-pending commits. Use `Closes #N` only when the whole issue's acceptance criteria,
relevant checks and explicit student read/accept gate are satisfied. Closing keywords in commits close issues when the
commit reaches the default branch (`main`); they do not enforce student review. Do not close a grouped issue after just
one session. Use one reference per affected issue; never invent issue numbers or approval. Unplanned work should reuse a
relevant issue or explain `N/A`. Preserve Sundays off and all DATA120 deadlines, privacy, TDD and course-permission
requirements.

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
