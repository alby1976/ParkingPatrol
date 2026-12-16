# DATA120 — Preliminary Data Dictionary

**Status:** Proposed normalized research schema. These are *candidate analytical fields*, not a verified copy of Google
Sheet column headers. Actual mappings must be checked **without uploading real plates or private rows**.

## Google Sheets as the Python data source

**Planned connection:** An authorized, read-only Google Sheets API client will retrieve selected worksheets from the
existing Google Forms/Sheets/Apps Script system into Python pandas DataFrames. Map actual worksheet names and column
headers before implementing the connector. Credentials, source rows and vehicle identifiers remain private and must
never be committed to this public repository.

**Proposed extraction metadata (not necessarily columns already in the Sheet):**

| Field               | Meaning                                                      |
|---------------------|--------------------------------------------------------------|
| `sheet_name`        | Name of source worksheet used for this import                |
| `extracted_at`      | Timestamp of the API retrieval                               |
| `source_row_number` | Optional internal location for error diagnosis; keep private |
| `schema_version`    | Locally assigned version of the verified column mapping      |

The connector should read both vehicle sightings and completed/empty area checks when such data is available. The
operational Google Sheet is the **data source**, not the prediction output target.

## Source record concepts

| Suggested field      | Type                    | Description                                                                       | Critical caveat                                                               |
|----------------------|-------------------------|-----------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| `vehicle_id`         | string                  | Private, keyed pseudonymous identifier for normalized plate **plus jurisdiction** | Never store the raw plate or secret in Git; synthetic IDs in public examples  |
| `check_id`           | string                  | Identifier for each staff inspection/check                                        | Used to deduplicate observations                                              |
| `area_id`            | string                  | Part of lot inspected                                                             | Checks in another area cannot establish absence                               |
| `observed_at`        | timezone-aware datetime | When a staff member observed the vehicle                                          | **Not** arrival time                                                          |
| `check_at`           | timezone-aware datetime | **Start** of an inspection/check                                                  | Not a vehicle arrival time; a completed check can have zero observed vehicles |
| `check_complete`     | nullable boolean        | Whether area survey is confirmed complete                                         | Null/incomplete is not evidence of absence                                    |
| `record_source`      | string                  | Origin, e.g. Form response vs reviewed export                                     | Record lineage; confirm actual source columns                                 |
| `operational_status` | string, optional        | Existing assumed/potential/most-likely/confirmed review label                     | **Not** independently verified model target                                   |
| `verified_outcome`   | string, optional        | Separate documented human-verified outcome                                        | Only if authorized, definition and verification method recorded               |

### Linked research tables (recommended)

**`checks`** (one row per check, including empty completed checks): normalized required fields `check_id`, `area_id`,
`check_at`, `check_complete`. The **S17 synthetic export** additionally contains `duration_minutes`,
`inspection_reason`, and `complaint_at`. These additional columns are simulation metadata, not confirmed Google Sheet
source fields and not guaranteed to survive the current `normalize_observations()` pipeline.

**`sightings`** (one row per vehicle/check/area after deduplication): `vehicle_id`, `check_id`, `area_id`,
`observed_at`.

Avoid reconstructing an empty check solely from the `sightings` table. Verify every `check_id` has a matching check
record and that area and time agree.

## Per-plate staff status — previously ticketed Violator is historically confirmed

A companion Google Form (see [administrator setup guide](../../../docs/Per_Vehicle_Status_Setup.md)) collects **one
plate per response** with three required questions: `Plate`, `Province`, and `Staff-reported status` (choose
**Unknown**, **Suspicious**, **Violator**). It is separate from the existing multi-plate inspection-round Form. The
status response sheet holds raw private plate information and **must not** be copied into the public Python repository.

Before Python import, a future authorized adapter must pseudonymize `Plate + Province` within a restricted environment,
map the Form response timestamp with an explicit timezone offset, and retain only the following columns:

| Python field   | Meaning                                             | Rule                                                                                                |
|----------------|-----------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| `vehicle_id`   | Already-pseudonymized plate+province identity       | Only approved opaque IDs; never raw plate                                                           |
| `staff_status` | Staff category: `unknown`, `suspicious`, `violator` | Required; `violator` means staff verified a previously issued ticket in private operational records |
| `reported_at`  | Offset-aware time of the staff category submission  | The submission time, not the actual observation or violation time                                   |

Implemented offline validation: `src/staff_status.py` → `normalize_staff_reports(reports)`. Synthetic tests in
`tests/test_staff_status.py` cover missing statuses, unsupported categories, plate-like IDs, raw plate columns and
timezone offsets. The actual Google Sheets read-only adapter and data join **remain unimplemented**.

**Interpret `staff_status == "violator"` as a confirmed historical violator (previous ticket issued), not an unverified
suspicion.** Staff must verify the prior ticket in restricted records before selecting it. This is not evidence of a
*new* violation, does not itself trigger a new ticket/tow, and the Python status validator cannot authenticate ticket
history. Keep historical ticket confirmation separate from model predictions and independently verified current
incidents. Explicit independently verified outcomes remain separate in the human verification workflow. Avoid time
leakage: never join future staff reports into historical feature rows.

## Engineered columns — one vehicle × area × cutoff

| Feature                       | Definition                                                            | Missing-value rule                                               |
|-------------------------------|-----------------------------------------------------------------------|------------------------------------------------------------------|
| `sightings_30d`               | Count of distinct vehicle/check observations during the prior 30 days | Zero with adequate documented coverage; otherwise context needed |
| `distinct_days_30d`           | Number of distinct Edmonton-local dates when seen                     | Zero if no sightings                                             |
| `distinct_weeks_30d`          | Number of distinct local calendar weeks when seen                     | Zero if no sightings                                             |
| `first_to_last_seen_days_30d` | Elapsed calendar days between first and last sightings                | Null if fewer than two sightings                                 |
| `complete_area_checks_30d`    | Number of completed checks of the **same area**                       | Zero when no completed checks                                    |
| `observed_check_fraction_30d` | Completed checks where observed / all completed same-area checks      | Null if denominator is zero; do not treat as occupancy           |
| `observed_hour_bins_30d`      | Count of distinct local hour buckets of observed sightings            | Null if timestamps unusable                                      |
| `area_count_30d`              | Distinct areas seen for same vehicle across the window                | Vehicle-level feature; document join method                      |

**Window definition:** A cutoff must be defined once (e.g. `(cutoff - 30 days, cutoff]`); records after the cutoff must
not enter features. For model comparison, consistently represent zero-sighting candidate vehicles and inspection
opportunities, or disclose if the analysis is limited to previously sighted vehicles.

## Normalization output (implemented)

The `src/cleaning.py` function accepts two pandas DataFrames with the **normalized proposed column headers** from the
tables above; an actual Google Sheets-to-schema mapping remains to be implemented.

`normalize_observations(checks, sightings)` returns:

- `checks`: normalized `check_id`, `area_id`, `check_at` (Edmonton timezone), `check_complete` (bool).
- `sightings`: normalized `vehicle_id` (already pseudonymized), `check_id`, `area_id`, `observed_at` (Edmonton
  timezone), deduplicated per vehicle/check/area.
- `issues`: source table name, zero-based input row position and non-sensitive reason code. Invalid records are
  **excluded** from cleaned outputs, not silently corrected.

The normalizer accepts common boolean spellings such as yes/no, trims and capitalizes identifiers, and rejects
ambiguous/nonexistent naive local times (for example, DST transition times) unless timestamps contain a reliable UTC
offset. Contradictory duplicate check rows are quarantined. Completed checks with no vehicles remain in the checks
table. No parking duration or actual absence is inferred. Real plate/jurisdiction identifiers must be pseudonymized
*before* calling the normalizer; this module does not itself anonymize data. It does not read `.env` or Google Sheets
and is safe to test with synthetic IDs.

## Same-day suspicion and exploratory anomaly fields

See [SUSPICIOUS_PATTERN_MODEL.md](SUSPICIOUS_PATTERN_MODEL.md).

| Field                       | Meaning                                                                                |
|-----------------------------|----------------------------------------------------------------------------------------|
| `day`                       | Calendar date of the **check timestamp**, interpreted in America/Edmonton              |
| `same_day_distinct_checks`  | Count unique check IDs recording the vehicle on that date                              |
| `rule_suspicious`           | True when `same_day_distinct_checks >= 2`                                              |
| `distinct_days_30d`         | Number of days with sightings over the previous 30 local calendar days (inclusive)     |
| `area_completed_checks_day` | Completed same-day check opportunities across areas in which the vehicle was seen      |
| `observed_fraction_day`     | Seen-in-completed-checks fraction over those comparable completed checks; null if none |
| `distinct_areas_day`        | Areas containing positive sightings that day                                           |
| `check_hour_span`           | Hours between earliest and latest **check timestamps**, not parking duration           |
| `anomaly_score`             | Relative IsolationForest unusualness, not guilt probability                            |
| `anomaly_suspicious`        | Exploratory ML outlier for staff review                                                |
| `model_status`              | Scored or reason the model did not score                                               |
| `suspicious`                | Rule or anomaly flagged; never a confirmed offender label                              |
| `flag_source`               | Rule, anomaly, both, or none                                                           |

**Event definition:** Distinct area/check ID. A duplicate entry within the same check does not increase the count. A
vehicle observed twice may have remained parked throughout. Incomplete checks can record positive sightings but cannot
establish absence. Model training/scoring currently use a supplied snapshot and must not be treated as leakage-free
prospective validation.

## Human verification outcomes (separate operational review data)

These fields represent **independently verified human decisions**, not outcomes inferred from the unsupervised model:

| Field             | Meaning                                                                   |
|-------------------|---------------------------------------------------------------------------|
| `review_status`   | `confirmed_violation`, `no_violation` or `inconclusive`                   |
| `reviewer_id`     | Restricted opaque human-reviewer identifier                               |
| `evidence_ref`    | Restricted private reference to independently checked supporting evidence |
| `reviewed_at`     | Timezone-aware human review timestamp                                     |
| `blacklisted`     | True only when the human finding is a confirmed violation                 |
| `manual_action`   | Separately recorded `ticket` or `tag` performed by authorized staff       |
| `action_staff_id` | Restricted opaque ID of staff who actually recorded the action            |
| `action_ref`      | Private ticket/tag reference                                              |
| `action_at`       | Timezone-aware timestamp of the recorded action                           |

The Python research code only provides a representation of these decisions; it cannot verify that an actual staff member
checked the evidence or issued a ticket. Do not upload real enforcement details to the public repository.
See [HUMAN_VERIFICATION_WORKFLOW.md](HUMAN_VERIFICATION_WORKFLOW.md).

## Required data-quality checks

1. Plate identity: preserve jurisdiction, normalize carefully, and flag unreadable/ambiguous observations for human
   review.
2. Dates: timezone `America/Edmonton`; daylight saving changes; distinguish observation vs submission date.
3. Deduplication: same vehicle in same area/check counts once; do not merge distinct checks.
4. Coverage: missing/incomplete checks do not imply absence; include completed **empty** area checks.
5. Sampling bias: extra walk-arounds mean extra opportunities to observe a vehicle.
6. Validation: no inferred true driver identity, actual parking duration, or illegal parking outcome from these fields
   alone.
7. Security: never commit confidential row-level exports, raw plates, keys, or realistic linkable examples in this
   public repository.

## Still to confirm from the live system

- [ ] Exact Google Sheet headers and which sheet holds completed checks
- [ ] Whether each observation has area, check ID, and observed time separately
- [ ] How a completed **empty check** is represented
- [ ] Time zone and timestamp parsing conventions
- [ ] Whether independently validated review outcomes exist at all
- [ ] Approved Google Sheets read-only access, private credentials and pseudonymization method
- [ ] Which worksheets contain sightings and completed/empty parking rounds
- [ ] Whether worksheet access and API quotas support the intended refresh frequency

This dictionary is a design aid, not proof that all fields are already collected.

## November 22, 2026 — Confirmed inspection-round semantics

- **Actual practice (student-confirmed):** first full-lot round is approximately 10:15–10:30; second ~12:30 can be
  skipped for workload; third ~15:30 may occur if time permits or complaints arise. Every **performed** round is
  complete; absence of a round means **not performed**, not `check_complete=False`.
- **Schema mapping:** each performed round gets a distinct `check_id`, `check_at`, `area_id`, and `check_complete=True`.
  Existing nullable/False `check_complete` remains useful for exception handling/tests but does not describe the normal
  workflow. A completed empty round has a check row and zero sightings; a skipped round has **no check row**.
- **Vehicle interpretation:** positive sighting = present at observation; if not recorded in the next performed
  completed same-area round, derive **assumed departed before that round** as a separate operational inference, not a
  departure timestamp or confirmed length of stay. If there was no next round, departure status = unknown. Reappearance
  later may indicate a separate visit but exact visit boundaries are unobserved.
- **Selection bias:** an optional/complaint-driven third round increases observation opportunities nonrandomly; an
  inspection reason should be recorded only when actually collected and authorized, **not fabricated** in real data.
- **S16/S17 implementation update (November 23, 2026):** the fictional generator now models a morning round beginning
  10:15–10:30, an optional ~12:30 round, and an optional ~15:30 round. Performed inspections are complete by default.
  S17 adds simulated durations, complaint-triggered inspections, recorded complaint times and inspection reasons; a
  complaint received during an ongoing inspection is satisfied by that same inspection, with no duplicate round.
  Historical 10-day and 30-day synthetic exports must remain unchanged; export revised scenarios to a **new output
  directory** before re-evaluating detection results.

## November 23, 2026 — S17 synthetic inspection and complaint fields

The following are **implemented or under local S17 development** in `src/synthetic_data.py` on
`feature/s17-realistic-dataset` and verified so far by the user's **67-test local regression run**. They are **not**
confirmed operational Google Sheet columns. The S17 branch changes have not yet been merged into `main`.

| Field / setting           | Type / values                                | Definition and limitations                                                                                                                                                                                                                                                                                            |
|---------------------------|----------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `check_at`                | timezone-aware datetime (`America/Edmonton`) | **Actual simulated inspection start**, not the time the vehicle arrived or departed. Existing core field, clarified semantics.                                                                                                                                                                                        |
| `duration_minutes`        | integer, 10–30 in present synthetic model    | Simulated length of one completed staff inspection. Current assumption: 90% uniformly 10–20 minutes; 10% uniformly 21–30 minutes. Expected average is about 16 minutes; the clinic describes **approximately 15 minutes on average, sometimes up to 30**. This is an assumed distribution, not measured frequencies.  |
| `observed_at`             | timezone-aware datetime                      | Vehicle sighting generated between `check_at` and `check_at + duration_minutes` (inclusive). **Not** parking duration, arrival time or departure time.                                                                                                                                                                |
| `inspection_reason`       | `routine` or `customer_complaint`            | Identifies what caused the inspection to be created. A routine inspection **remains `routine`** even if it also satisfies a complaint.                                                                                                                                                                                |
| `complaint_at`            | timezone-aware datetime or empty             | Time the customer complaint was simulated. If it occurs during an active inspection, it is attached to that inspection rather than creating a duplicate. It must not be confused with `check_at`. Current design stores at most one complaint timestamp on a check, and does not constitute an independent event log. |
| `complaint_probability`   | float 0.0–1.0                                | Probability of **one** simulated complaint occurring on a given day; default `0.0`. This is not a count of complaints or an observed clinic rate. Exposed via the `--complaint-probability` CLI option in local S17 code.                                                                                             |
| `one_check_probability`   | float 0.0–1.0                                | Probability the optional midday routine inspection is skipped; default `0.25` in the synthetic scenario, not an empirical rate.                                                                                                                                                                                       |
| `third_check_probability` | float 0.0–1.0                                | Probability of the optional 15:30 routine inspection; default `0.0`, not an empirical rate.                                                                                                                                                                                                                           |

**Scheduling and event semantics:** A simulated complaint time currently falls in a **provisional 09:00–16:59 window**;
clinic operating hours have not been verified for that assumption. If no inspection is underway, the generator creates a
complaint-triggered round. If staff are already inspecting, the ongoing round handles the complaint. The generator
prevents overlap by moving a later inspection start if necessary, and gives actual inspections consecutive IDs. Because
this is a synthetic simulation, no real complaint or inspection should be asserted from it.

**Known limitations before analysis:** The present model supports **at most one complaint per day** and one
`complaint_at` value per check; multiple real complaints may need their own linked `complaints` event table. The current
normalizer's documented output retains only the four core check fields, so additional fields need explicit treatment in
downstream feature-building and reporting. Complaint-triggered checks create **nonrandom extra observation
opportunities**: compare anomaly results with routine-only checks or adjust for check coverage before drawing
conclusions. Neither repeated sightings nor customer complaints prove an unauthorized vehicle or justify automatic
enforcement.

**Reproducibility and safety:** Retain the random seed and CLI parameters for each run, keep the original 10-day and
30-day exports unchanged, write new files under a separate ignored `generated/` subdirectory, and never commit actual
licence plates, raw Google Sheet rows, or clinic enforcement information.
