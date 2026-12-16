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

Can unsupervised machine learning identify unusual repeat-parking observations compared with a simple rule-based
approach?

## Methods

- Rule-based detection
- Local Outlier Factor (LOF)
- Isolation Forest

## Data

- Approximately 10 days of initial real-world observations.
- Separately generated synthetic data for software testing and demonstrations.

### Quick Speaking Cues

#### 1. TROUBLE AT OUR CLINIC!

- Only 38 spaces. Patients complain that they often can't find parking!

#### 2. THE PARKING MYSTERY BEGINS!

- Start the investigation: Are all these cars here for appointments?

#### 3. THE CHIEF CALLS FOR HELP!

- Let's send our staff detectives to investigate!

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

### Quick Speaking Cues

#### 1. THE CHIEF SENDS OUT THE DETECTIVES!

- Staff walk around our parking lot looking for clues.

#### 2. THE DETECTIVES WRITE EVERYTHING DOWN!

- They collecct Licence plates, dates, and times into our digital notebook.

#### 3. BUT THERE'S A MISSING CLUE!

- But we don't know when cars leave. Can we still solve the question?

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

### Quick Speaking Cues

#### 1. THE DETECTIVES RUN OUT OF CLUES!

- We only have about 10 days of real observations.
- It is not enough to solve the mystery.

#### 2. THE CHIEF HAS AN IDEA!

- Therefore, let's create a pretend parking lot to practise!

#### 3. OUR PRACTICE CASE BEGINS!

- We generate imaginary cars and inspection records.

#### 4. TIME TO ORGANIZE THE EVIDENCE!

- Before inspection these records we first must organize them!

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

### Quick Speaking Cues

#### 1. OUR DETECTIVES FIND A MESS!

- While organizing the records, we realize formating of the records was inconsistent.
- duplicate enteries

#### 2. THE CHIEF ORDERS A CLEANUP!

- Therefore we needed to fix messy records and handle duplicates.

#### 3. BUILD A DETECTIVE NOTEBOOK!

- In order to employ 3 different detectives
- we needed to standarized our observations into numerical features.

#### 4. LET'S COUNT OUR CLUES!

- Now we can answer: How often did each car appear?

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

### Quick Speaking Cues

#### 1. CAR B APPEARS AGAIN!

- Let us assume our staff spot Car B in the morning and afternoon.

#### 2. THE FIRST DETECTIVE RAISES AN ALARM!

- Two sightings trigger our simple review rule.

#### 3. BUT THE MYSTERY ISN'T SOLVED!

- But did Car B stay or leave and return? We need help!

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

### Quick Speaking Cues

#### 1. THE CHIEF CALLS FOR HELP!

- Our first detective needs 2 specialists.

#### 2. A DIFFERENT KIND OF SCHOOL

- Since we have no confirmed offenders; they learn from patterns.

#### 3. MEET DETECTIVE FOREST

- Forest searches for clues that stand out.

#### 4. MEET DETECTIVE NEIGHBOUR (LOF - Local Outlier Factor)

- Neighbour compares clues with nearby clues.

#### 5. THEIR FIRST ASSIGNMENT!

- Both investigate our fictional parking records.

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

| Method           | Flagged Vehicle-Day Rows | Interpretation                                          |
|------------------|-------------------------:|---------------------------------------------------------|
| Two-check rule   |                      133 | Repeated sightings during distinct same-day inspections |
| Isolation Forest |                       32 | Unusual feature combinations                            |
| LOF              |               Not scored | Duplicate-neighbourhood safeguard activated             |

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

### Quick Speaking Cues

#### 1. THE DETECTIVES RETURN!

- All three examined our practice parking records.

#### 2. THE FIRST DETECTIVE REPORTS

- 1st detective uses the simple rule
- found 133 clues.

#### 3. FOREST SHARES ITS FINDINGS

- 2nd detective Isolation Forest found 32 unusual records.

#### 4. BUT SOMETHING IS WRONG!

- 3rd detective Neighbour couldn't give us reliable scores.

#### 5. THE CHIEF ASKS WHY

- What stopped Neighbour from finishing its case?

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

#### AN UNFINISHED CASE

- Detective Neighbour could not finish its investigation.
- Too many clues looked exactly alike.
- Let's find out what went wrong!

## Slide 8 — Detective Neighbour's Unfinished Case: LOF

### Presentation Highlights

- We gave Detective Neighbour more fictional parking records.
- After 10 days, the largest identical group contained 91 records.
- After 30 days, the largest identical group contained 108 records.
- LOF remained unscored because both exceeded its 20-neighbour safeguard.

### Realistic Simulation Comparison

Both simulations used:

- A 38-space customer-only parking lot.
- Weekday patrols, excluding November 11, 2026.
- An assumed occupancy rate of 94%.
- Random seed 120.
- The same synthetic inspection probabilities.

| Measurement              | 10 Days | 30 Days |
|--------------------------|--------:|--------:|
| Eligible patrol days     |       7 |      20 |
| Inspections              |      13 |      38 |
| Vehicle sightings        |     462 |   1,358 |
| Vehicle-day observations |     328 |     935 |
| Unique feature patterns  |      56 |     168 |
| Largest identical group  |      91 |     108 |
| LOF scored observations  |       0 |       0 |

### Technical Explanation

- LOF compares the local density of observations with nearby observations.
- Our implementation uses a neighbourhood of up to 20 records.
- A safeguard prevents scoring when identical feature groups overwhelm that neighbourhood.
- The 30-day dataset contains 168 unique patterns among 935 vehicle-day observations.
- One group contains 108 identical six-feature records.
- Removing constant or redundant features did not resolve the duplicate-neighbourhood problem.
- Increasing the observation period alone did not resolve LOF scoring.

### Important Limitations

- LOF was not scored; this does not mean zero anomalies.
- The safeguard is an implementation choice, not a universal limitation of LOF.
- The data is fictional, not independently verified parking activity.
- Increasing data volume does not guarantee useful feature variation.
- No violation-detection accuracy can be inferred.

### Quick Speaking Cues

#### 1. NEIGHBOUR RETURNS CONFUSED!

- Too many parking clues look exactly alike!

#### 2. THE CHIEF INVESTIGATES

- One group contains 91 identical clues.

#### 3. LET'S COLLECT MORE EVIDENCE!

- After 30 days, that group grows to 108.

#### 4. THE DETECTIVE ADMITS DEFEAT

- Our safeguard stops LOF from scoring.

#### 5. ANOTHER DETECTIVE HAS NEWS!

- Forest noticed something strange on complaint days!

### Speaker Cues

#### DETECTIVE NEIGHBOUR HAS A PROBLEM!

- Remember Detective Neighbour?
- It compares clues with nearby clues.
- But too many clues look exactly the same!

#### EVERYONE LOOKS ALIKE!

- Our detective normally uses 20 neighbours.
- But one group had 91 identical records.
- How can it tell them apart?

#### LET'S GIVE IT MORE CLUES!

- We tried a longer, 30-day investigation.
- The identical group grew to 108.
- More clues didn't solve the problem!

#### THE DETECTIVE SCHOOL RULE

- Don't pretend to know what you don't know.
- Our safeguard stopped unreliable scoring.
- Not scored does not mean no anomalies.

#### WHAT DID WE LEARN?

- More data isn't always better data.
- We need clues that distinguish different patterns.
- We should investigate better features.

#### ANOTHER MYSTERY APPEARS!

- Detective Forest did finish its investigation.
- But it behaved strangely on complaint days.
- Let's see what happened!

## Slide 9 — Detective Forest's Unexpected Discovery

### Presentation Highlights

- Our 30-day simulation contained 935 vehicle-day records.
- Original model: 54 of 127 complaint-day records flagged (42.5%).
- Three-feature model: 38 of 127 flagged (29.9%).
- Inspection schedules can influence anomaly flags; neither model proves a violation.

### Investigation Setup

The 30-day weekday-only synthetic dataset contained:

- 20 eligible patrol days.
- 38 completed inspections.
- 1,358 vehicle sightings.
- 935 vehicle-day observations.
- Two days with complaint-triggered inspections.

Two Isolation Forest configurations were compared:

1. Original model using all six numerical features.
2. Experimental model using three numerical features:
    - same_day_distinct_checks
    - distinct_days_30d
    - observed_fraction_day

Both configurations used:

- contamination = 0.10
- n_estimators = 100
- random_state = 42

The models were fitted separately on the same fictional records.

### Experimental Results

| Measurement                | Six Features | Three Features |
|----------------------------|-------------:|---------------:|
| Ordinary-day records       |          808 |            808 |
| Ordinary-day flags         |           40 |             51 |
| Ordinary-day flag rate     |         5.0% |           6.3% |
| Complaint-day records      |          127 |            127 |
| Complaint-day flags        |           54 |             38 |
| Complaint-day flag rate    |        42.5% |          29.9% |
| Total flagged observations |           94 |             89 |

The two configurations disagreed on 35 individual classifications.

### Key Findings

- Complaint days received a disproportionately high number of anomaly flags.
- Removing three features reduced, but did not eliminate, this concentration.
- Inspection frequency and timing may influence which observations appear unusual.
- Changing the feature representation changes individual predictions.
- Similar total flag counts do not guarantee similar classifications.

### Important Limitations

- Only two simulated complaint days occurred.
- The results demonstrate associations, not causation.
- Both models used synthetic records without verified offender labels.
- The reduced model has not been shown to be more accurate or fair.
- The original six-feature model remains unchanged.

### Quick Speaking Cues

#### 1. FOREST RETURNS WITH A SURPRISE!

- It found far more clues on complaint days.

#### 2. THE CHIEF GROWS SUSPICIOUS

- Are the cars unusual, or are our inspections?

#### 3. A NEW ASSIGNMENT

- The chief gives Forest three clues instead of six.

#### 4. FOREST RETURNS AGAIN

- Fewer flags! Point to 42.5% and 29.9%.

#### 5. THE MYSTERY CONTINUES

- Different clues, different answers. But who's right?

### Speaker Cues

#### DETECTIVE FOREST RETURNS!

- Detective Forest finished its investigation.
- But something strange happened!
- It flagged many more records on complaint days.

#### WAS IT REALLY THE CARS?

- Complaint days sometimes have extra inspections.
- More inspections create more chances to see a car.
- Maybe our detective noticed the inspection schedule!

#### THE CHIEF DETECTIVE HAS AN IDEA!

- Let's give Forest fewer kinds of clues.
- We tried three features instead of six.
- Then we ran the investigation again!

#### WHAT HAPPENED?

- Originally, 54 complaint-day records were flagged.
- With three features, only 38 were flagged.
- But the unusual pattern didn't disappear.

#### DID WE SOLVE THE MYSTERY?

- Not yet!
- Changing the clues changed the answers.
- We still don't know which detective is more accurate.

#### BACK TO OUR BUSY CLINIC

- We started because patients couldn't find parking.
- We must avoid blaming legitimate visitors.
- The chief detective must make the final decision!

## Slide 10 — Conclusions, Limitations and Future Work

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

ParkingPatrol can help prioritize parking observations for human review, but it cannot independently determine whether a
vehicle violated parking rules.

### Quick Speaking Cues

#### 1. THE CHIEF MAKES A DECISION

- No detective can prove a violation from these clues.

#### 2. REMEMBER OUR MYSTERIOUS CAR B?

- Maybe the driver is a patient. We must check.

#### 3. THE CASE'S FINAL LESSON

- Protect patient parking without blaming innocent visitors.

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

#### WHAT DID WE LEARN?

- Detective Neighbour could not reliably score the repetitive clues.
- Detective Forest was sensitive to how clues were collected.
- Neither detective proved any parking violations.

#### WHAT HAPPENS NEXT?

- We need more varied and independently verified observations.
- Future detectives could study different patterns.
- Every new method must be tested before we trust it.

#### THE MORAL OF OUR STORY

- A good detective finds clues.
- A great detective checks the truth.
- Our goal is to help patients, not blame innocent drivers!
-

### S20 Student-Approved Interpretation (November 24, 2026)

- Rule-based detection depends on inspection opportunities and observed vehicle patterns.
- Isolation Forest flags unusual patterns, but its approximately 10% flag rate is influenced by the contamination
  setting and does not demonstrate accuracy.
- LOF remained unscored because duplicated feature neighbourhoods triggered the reliability safeguard.
- Suspicious observations must undergo human verification using independent evidence before any enforcement decision.

**Limitations:** The experiments use synthetic data without independently verified violation labels. Actual parking
durations remain unknown.
