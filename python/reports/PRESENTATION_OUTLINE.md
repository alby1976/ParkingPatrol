
# Slide 1 — ParkingPatrol: Detecting Unusual Parking Patterns

### Presentation Highlights

- Our clinic has 38 customer-only parking spaces.
- Imagine Car B appearing every Monday afternoon for six months.
- Could machine learning find unusual patterns compared with other vehicles?
- Unusual parking does not automatically mean illegal parking.

## The Problem
- A customer-only parking lot has 38 spaces.
- Staff manually record vehicles during one or two inspections per day.
- Repeated observations may indicate unusual parking patterns.
- Observations alone cannot prove a parking violation.

## Research Question
Can unsupervised machine learning identify unusual repeat-parking observations compared with a simple rule-based approach?

## Methods
- Rule-based detection
- Local Outlier Factor (LOF)
- Isolation Forest

## Data
- Approximately 10 days of initial real-world observations.
- Separately generated synthetic data for software testing and demonstrations.


### Speaker Cues

#### OUR BUSY CLINIC
- Imagine a clinic with only 38 parking spaces.
- The parking lot is often full.

#### THE UNHAPPY PATIENTS
- Patients struggle to find parking.
- Some arrive late for appointments.
- They complain about the lack of spaces.

#### THE MYSTERY
- Are all these cars visiting the clinic?
- Or are some taking spaces meant for patients?

#### MEET CAR B
- Imagine Car B appearing every Monday.
- Is it taking advantage of the lot?
- Or is the driver attending regular appointments?

#### BECOMING DETECTIVES
- Staff collect clues during parking inspections.
- Machine learning helps spot unusual patterns.
- But a clue is not proof!

## Slide 2 — How ParkingPatrol Collects Data

### Presentation Highlights

- Staff walk around the parking lot and record vehicles.
- Google Forms collects the observations.
- Google Sheets stores the records.
- Actual vehicle arrival and departure times are unknown.

- Customer-only parking lot with 38 spaces.

- Staff usually inspect twice daily, sometimes once.

- Google Forms records observed vehicles and timestamps.

- Google Sheets stores the inspection records.

- Arrival and departure times are not measured.

- Python analyzes observation patterns, not confirmed violations.


### Speaker Cues

#### OUR PARKING DETECTIVES
- Our staff become parking detectives.
- They walk around the lot looking at cars.

#### COLLECTING CLUES
- They write down licence plate numbers.
- They record the date and time.

#### OUR DIGITAL NOTEBOOK
- Google Forms collects the clues.
- Google Sheets keeps them together.

#### THE MISSING CLUE
- We don't know exactly when each car arrives.
- We don't know exactly when it leaves.

#### THE BIG QUESTION
- Can we spot patterns using only these clues?

## Slide 3 — Understanding the Dataset

### Presentation Highlights

- I started with about 10 days of real observations.
- I created fictional data to test my program.
- My initial simulation had 18 inspections and 448 vehicle sightings.
- Synthetic data cannot prove real-world detection accuracy.

### Real Parking Data
- Initially available: approximately 10 days of observations.
- 38 parking spaces, with usually one or two inspections daily.
- No recorded arrival or departure times.

### Synthetic Dataset
- 10 simulated days.
- 18 fictional inspection rounds.
- 448 fictional vehicle sightings.
- Generated reproducibly using random seed 120.

### Important Limitation
- Synthetic records are used for testing and demonstrations only.
- Repeated observations do not prove unauthorized parking.

### Speaker Cues

#### NOT ENOUGH CLUES
- We have about 10 days of real observations.
- That is a small dataset.

#### OUR PRETEND PARKING LOT
- We create imaginary cars and inspections.
- This is called synthetic data.

#### THE PRACTICE NUMBERS
- 10 days of imaginary parking activity.
- 18 inspection rounds.
- 448 vehicle sightings.

#### TESTING OUR DETECTIVE TOOLS
- We use pretend records to test the program.
- We look for unusual parking patterns.

#### THE IMPORTANT WARNING
- Imaginary cars are not proven offenders.
- Synthetic results do not prove real-world accuracy.

## Slide 4 — Data Cleaning and Feature Engineering

### Presentation Highlights

- I cleaned the parking records and handled duplicates.
- How often was each vehicle observed?
- How many inspection opportunities were there?
- How much time passed between sightings?

### Data Cleaning
- Normalize vehicle identifiers and timestamps.
- Remove duplicate vehicle observations within the same inspection.
- Preserve incomplete inspections and identify missing information.

### Feature Engineering (Implemented)

Six numerical features are calculated for each vehicle-day:

1. `same_day_distinct_checks` — Distinct inspections observing the vehicle that day.
2. `distinct_days_30d` — Distinct observation days within the 30-day window.
3. `area_completed_checks_day` — Completed inspection opportunities for that area and day.
4. `observed_fraction_day` — Fraction of completed inspections observing the vehicle.
5. `distinct_areas_day` — Number of distinct areas observing the vehicle that day.
6. `check_hour_span` — Time span between recorded observations, not parking duration.

These features provide consistent inputs for the rule-based and machine-learning comparison.

### Why It Matters
- Models need consistent numerical inputs.
- Missing observations do not prove that a vehicle was absent.

### Speaker Cues

#### OUR PILE OF CLUES
- We have licence plates, dates, and times.
- The computer needs organized clues.

#### CLEANING THE CLUES
- We fix messy records.
- We remove duplicate sightings when appropriate.

#### COUNTING THE CLUES
- How often did we see each car?
- How many inspection chances were there?
- How far apart were the sightings?

#### OUR DETECTIVE NOTEBOOK
- We turn observations into numbers.
- Machine learning calls these features.

#### THE MISSING PIECE
- A sighting tells us a car was there.
- It does not tell us how long it stayed.

## Slide 5 — Rule-Based Suspicious Parking Detection

### Presentation Highlights

- Morning: Staff observe Car B.
- Afternoon: Staff observe Car B again.
- The two-check rule flags Car B for review.
- Two sightings do not prove continuous parking.

### Existing Rule
- Flag a vehicle observed in two or more distinct inspection rounds on the same local day.
- Duplicate entries within one inspection count only once.
- A day with one inspection cannot trigger the two-check rule.

### Example
- Vehicle SYN_0001 appears during the 9:00 AM and 3:00 PM checks.
- Result: Suspicious — requires human review.

### Limitations
- Two observations do not prove continuous parking.
- Suspicious does not mean a confirmed violation.
- Historical Violator status requires verification of a previously issued ticket.

### Speaker Cues

#### MEET CAR B AGAIN
- Remember our mysterious Car B?
- Imagine we see it in the morning.
- Then we see it again in the afternoon!

#### OUR FIRST DETECTIVE
- We create a simple computer rule.
- Two sightings in one day raise a flag.
- The detective wants us to look closer.

#### BUT WAIT A MINUTE!
- Did Car B stay there all day?
- Or did the driver leave and come back?
- Our detective doesn't know!

#### WE NEED MORE CLUES
- One simple rule isn't enough.
- We need help finding other patterns.

#### THE NEXT CHAPTER
- Let's send two new detectives to school!
- Maybe they can help solve our mystery.

## Slide 6 — Unsupervised Machine Learning

### Presentation Highlights

- I chose unsupervised learning because I lack confirmed offender labels.
- Isolation Forest finds patterns different from most others.
- Contamination 0.10: roughly 10% of unusual observations are flagged for review.
- LOF compares nearby patterns but could not be scored reliably.

### Local Outlier Factor (LOF) — Implemented, but Not Scored

- LOF compares the density around each observation with the density around its neighbours.
- The implementation includes a safeguard for heavily duplicated feature patterns.
- In the synthetic dataset, all 315 vehicle-day rows returned `duplicate_neighborhood`.
- Therefore, LOF produced no usable scores for this experiment.
- "Not scored" does not mean zero anomalies.

### Isolation Forest — Implemented

- Isolation Forest uses random partitions to identify unusual combinations of features.
- It flagged 32 of 315 synthetic vehicle-day observations.
- These are exploratory, in-sample review signals, not verified parking violations.

### Model Comparison

- Both ML methods use the same six-feature vehicle-day representation.
- The two-check rule flagged 133 of 315 synthetic observations.
- Isolation Forest flagged 32; LOF was not scored.
- Neither method establishes offender-detection accuracy.
- All review signals require human interpretation and verification.
### Speaker Cues

#### WELCOME TO DETECTIVE SCHOOL!
- Our first detective found a clue.
- Now two new detectives are here to help.
- Let's see how they learn their jobs!

#### A DIFFERENT KIND OF TRAINING
- We don't have confirmed offenders to teach them.
- So they look for unusual patterns themselves.
- That's called unsupervised learning.

#### DETECTIVE ISOLATION FOREST
- This detective searches for patterns that stand out.
- We chose a 10% contamination setting.
- That controls flagging, not accuracy.

#### DETECTIVE LOF
- This detective compares each record with its neighbours.
- It starts with 20 neighbours.
- Too many identical patterns can cause problems.

#### THE SCHOOL RULE
- Start with established settings.
- Change them only when there's a reason.
- Record and explain our choices.

#### THEIR FIRST ASSIGNMENT!
- Both detectives receive our practice parking records.
- Our simple rule joins them for comparison.
- Let's see what each detective discovers!

## Slide 7 — Model Comparison and Findings

### Presentation Highlights


- Two-check rule: 133 flagged out of 315 synthetic records.
- Isolation Forest: 32 flagged out of 315 synthetic records.
- LOF: Not scored because of duplicate feature patterns.
- More flags do not mean better accuracy.

### Synthetic Dataset Results

| Method | Flagged Vehicle-Day Rows | Interpretation |
|---|---:|---|
| Two-check rule | 133 | Repeated sightings during distinct same-day inspections |
| Isolation Forest | 32 | Unusual feature combinations |
| LOF | Not scored | Duplicate-neighbourhood safeguard activated |

- Total: 315 fictional vehicle-day observations.
- These counts come from reproducible synthetic data.
- The methods identify review signals, not confirmed offenders.

### Visualization

![Synthetic model comparison](model_comparison.png)

Generated using `model_comparison_chart.py`.

### Key Findings

- The two-check rule flagged more observations than Isolation Forest.
- The synthetic dataset contained only 23 distinct numerical feature patterns.
- Heavy duplication prevented conservative LOF scoring.
- Different flag counts do not establish which method is more accurate.
- No independently verified offender labels were used to calculate accuracy.

### Interpretation

Isolation Forest can help prioritize unusual observation patterns for human review.

However, synthetic-data results cannot establish real-world effectiveness or justify automatic ticketing or towing.

### Speaker Cues

#### THE DETECTIVES RETURN
- Our three detectives have finished their first case!
- They examined the practice parking records.
- Each one brings back a report.

#### THE FIRST REPORT
- Our simple rule spotted 133 records.
- It was looking for repeated same-day sightings.

#### THE SECOND REPORT
- Isolation Forest spotted 32 unusual records.
- Its chosen 10% threshold influenced the result.

#### THE THIRD REPORT
- LOF ran into trouble.
- Too many records looked alike.
- It couldn't give reliable scores.

#### NOW WE HAVE A MYSTERY
- One detective flagged 133 records.
- Another flagged only 32.
- Which detective is right?

#### THE SURPRISE
- We don't know!
- More clues don't mean better detective work.
- We need verified cases to judge accuracy.

#### ONE FINAL QUESTION
- What happens if a detective wrongly suspects a patient?
- That's our final chapter.

## Slide 8 — Conclusions, Limitations and Future Work

### Presentation Highlights

- Repeated parking patterns may be unusual, but not necessarily illegal.
- Car B might attend a weekly support group at the clinic.
- Machine learning helps prioritize observations for investigation.
- Human verification is required before any enforcement decision.

### Conclusions

- ParkingPatrol successfully compares rule-based detection with exploratory unsupervised machine learning.
- The two-check rule flagged 133 of 315 synthetic vehicle-day observations.
- Isolation Forest flagged 32 observations.
- LOF could not produce usable scores because of heavily duplicated feature patterns.
- These results demonstrate different review approaches, not offender-detection accuracy.
- Human verification is required before any enforcement decision.

### Limitations

- Only 23 distinct numerical feature patterns appeared among 315 synthetic vehicle-day observations.
- The synthetic dataset does not establish real-world accuracy or effectiveness.
- The initial real-world observation period is approximately 10 days.
- Staff inspect the lot only once or twice daily.
- Actual vehicle arrival, departure, and parking duration are unknown.
- Repeated observations cannot prove continuous parking or unauthorized use.

### Future Work

- Collect more real observations with appropriate privacy safeguards.
- Evaluate detection methods against independently verified historical outcomes.
- Investigate DBSCAN and HDBSCAN clustering for duplicated feature patterns (GitHub Issue #16).
- Evaluate model stability and sensitivity to inspection frequency.
- Improve secure Google Sheets integration.
- Keep human verification separate from automated review signals.

### Final Takeaway

ParkingPatrol can help prioritize parking observations for human review, but it cannot independently determine whether a vehicle violated parking rules.
### Speaker Cues

#### BACK AT OUR BUSY CLINIC
- Our detectives have finished their investigation.
- They found unusual patterns in our practice records.
- But they haven't proved anyone broke the rules.

#### REMEMBER CAR B?
- Imagine Car B coming every Monday.
- Maybe its driver has a weekly medical appointment.
- That doesn't make the driver an offender!

#### THE CHIEF DETECTIVE STEPS IN
- A human must examine the clues.
- We need real evidence before taking action.
- A computer cannot decide who gets punished.

#### BACK TO OUR PATIENTS
- Remember our patients struggling to find parking?
- Our goal is to protect spaces for legitimate visitors.
- The program could help staff decide what to investigate.

#### WHAT HAPPENS NEXT?
- We need more real observations.
- We need verified examples to evaluate accuracy.
- We must check that our methods work fairly.

#### THE MORAL OF OUR STORY
- A good detective finds clues.
- A great detective checks the truth.
- And our goal is to help patients, not blame innocent drivers!

### S20 Student-Approved Interpretation (November 24, 2026)

- Rule-based detection depends on inspection opportunities and observed vehicle patterns.
- Isolation Forest flags unusual patterns, but its approximately 10% flag rate is influenced by the contamination setting and does not demonstrate accuracy.
- LOF remained unscored because duplicated feature neighbourhoods triggered the reliability safeguard.
- Suspicious observations must undergo human verification using independent evidence before any enforcement decision.

**Limitations:** The experiments use synthetic data without independently verified violation labels. Actual parking durations remain unknown.
