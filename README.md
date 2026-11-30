
# 📚 Bayesian Study Planner

A personalized study planning application developed for COSC 329 using Bayesian Networks, Expected Utility, and Google Calendar integration.

The application helps students estimate their exam readiness based on concept difficulties, stress level, and remaining time before an exam. It then uses decision theory to recommend a suitable study action and allows students to schedule that action directly in Google Calendar.

## 1. Project Overview

Students often struggle to decide how much to study, which activities to prioritize, and when to take breaks before exams.

The Bayesian Study Planner addresses this problem by combining probabilistic reasoning and decision-making.

The application:

1. Collects information about the student's exam preparation.
2. Uses a Bayesian Network to estimate exam readiness.
3. Calculates Expected Utility (EU) for different study actions.
4. Uses Maximum Expected Utility (MEU) to recommend an action.
5. Allows the student to schedule the recommended action in Google Calendar.

The current implementation focuses on three topics from a Databases course:
- ER Diagrams
- SQL Queries
- Normalization

The underlying Bayesian Network uses generic concept variables so that the model can be adapted to other courses in the future.

## 2. Features

### Student Information Interface

Built using Streamlit, the application allows students to provide:

- Exam date
- Difficulty of ER Diagrams (Easy or Hard)
- Difficulty of SQL Queries (Easy or Hard)
- Difficulty of Normalization (Easy or Hard)
- Stress level (Low or High)

The application automatically calculates the number of days remaining before the exam.

### Bayesian Exam Readiness Prediction

A Bayesian Network estimates the probability of two possible exam readiness states:

- High Readiness
- Low Readiness

The results are displayed as percentages and through a Streamlit progress bar.

### Expected Utility and Study Recommendations

The application evaluates three possible actions:

- Intense Study
- Light Review
- Rest

Expected Utility is calculated for each action based on the predicted exam readiness and the student's stress level.

The action with the highest Expected Utility is selected as the recommended study action.

### Google Calendar Integration

The application connects to Google Calendar using OAuth 2.0.

Students can:
- Select a date for their study session.
- Select a start time.
- Add the recommended action to Google Calendar.
- Open the newly created calendar event.

Session durations depend on the recommended action.

## 3. Technologies Used

- Python
- Streamlit
- pgmpy
- NumPy
- Google Calendar API
- Google OAuth 2.0
- Python unittest
- unittest.mock
- Git and GitHub

## 4. Bayesian Network Model

The Bayesian Network is implemented in `bayesian_model.py` using pgmpy.

It contains seven variables:

| Variable | Possible States | Description |
|---|---|---|
| Concept1Difficulty | Easy, Hard | Difficulty of ER Diagrams |
| Concept2Difficulty | Easy, Hard | Difficulty of SQL Queries |
| Concept3Difficulty | Easy, Hard | Difficulty of Normalization |
| Mastery | Low, High | Estimated overall understanding |
| Stress | Low, High | Student's stress level |
| DaysRemaining | Few, Many | Time remaining before the exam |
| ExamReadiness | Low, High | Predicted exam readiness |

### Network Structure

The Bayesian Network has the following dependencies:

```text
Concept1Difficulty ──┐
                     │
Concept2Difficulty ──┼──> Mastery ──┐
                     │             │
Concept3Difficulty ──┘             │
                                   ▼
Stress ─────────────────────> ExamReadiness
                                   ▲
DaysRemaining ─────────────────────┘
```

The model assumes that the difficulty of individual concepts influences overall mastery.

Exam readiness depends on:
- Mastery
- Stress
- Days remaining before the exam

### Conditional Probability Tables (CPTs)

The model uses manually defined probability distributions.

#### Concept Difficulty Priors

Each concept initially has:

| State | Probability |
|---|---:|
| Easy | 0.50 |
| Hard | 0.50 |

#### Stress Prior

| State | Probability |
|---|---:|
| Low | 0.60 |
| High | 0.40 |

#### Days Remaining Prior

| State | Probability |
|---|---:|
| Few | 0.50 |
| Many | 0.50 |

In the Streamlit interface:
- Few: 0–3 days remaining
- Many: More than 3 days remaining

#### Mastery CPT

Mastery depends on the number of difficult concepts.

| Number of Hard Concepts | P(Mastery = High) | P(Mastery = Low) |
|---|---:|---:|
| 0 | 0.85 | 0.15 |
| 1 | 0.65 | 0.35 |
| 2 | 0.45 | 0.55 |
| 3 | 0.15 | 0.85 |

As the number of difficult concepts increases, the probability of high mastery decreases.

#### Exam Readiness CPT

Exam readiness depends on mastery, stress, and days remaining.

| Mastery | Stress | Days Remaining | P(High Readiness) | P(Low Readiness) |
|---|---|---|---:|---:|
| Low | Low | Few | 0.40 | 0.60 |
| Low | Low | Many | 0.55 | 0.45 |
| Low | High | Few | 0.20 | 0.80 |
| Low | High | Many | 0.35 | 0.65 |
| High | Low | Few | 0.80 | 0.20 |
| High | Low | Many | 0.95 | 0.05 |
| High | High | Few | 0.60 | 0.40 |
| High | High | Many | 0.75 | 0.25 |

These probabilities are handcrafted assumptions used to demonstrate Bayesian reasoning. They are not estimated from a real student dataset.

## 5. Bayesian Inference

Bayesian inference is implemented using pgmpy's `VariableElimination`.

The application receives evidence from the Streamlit interface and calculates:

P(ExamReadiness = High | Evidence)

P(ExamReadiness = Low | Evidence)

The evidence includes:
- Concept1Difficulty
- Concept2Difficulty
- Concept3Difficulty
- Stress
- DaysRemaining

Mastery is not entered directly by the student. Instead, it is treated as a hidden variable and incorporated through probabilistic inference.

### Example Scenario

Suppose the student enters:

| Input | Value |
|---|---|
| ER Diagrams | Hard |
| SQL Queries | Hard |
| Normalization | Easy |
| Stress | High |
| Days Remaining | Many |

The network predicts:

- High Readiness: 53%
- Low Readiness: 47%

These probabilities are then passed to the Expected Utility component.

## 6. Expected Utility and Maximum Expected Utility

Expected Utility is implemented in `utility.py`.

The purpose is to select the most suitable study action based on uncertainty about exam readiness.

### Available Actions

| Action | Description |
|---|---|
| Intense Study | Study for 3 hours |
| Light Review | Review for 1 hour |
| Rest | Take a 30-minute break |

### Utility Table

Each action is assigned a utility score for high and low readiness.

| Action | High Readiness | Low Readiness |
|---|---:|---:|
| Intense Study | 2 | 11 |
| Light Review | 8 | 5 |
| Rest | 10 | -5 |

These values represent relative preferences rather than probabilities.

Intense Study is more valuable when readiness is low, while Rest becomes more valuable when readiness is high.

### Stress Adjustments

To account for student stress, the following adjustments are used:

### Stress Adjustments

| Action | Low Stress | High Stress |
|---|---:|---:|
| Intense Study | 0 | -5 |
| Light Review | 0 | -1 |
| Rest | 0 | +2 |

High stress reduces the desirability of intense studying and increases the desirability of rest.

### Expected Utility Formula

For an action `a`:

EU(a) =
P(High) × U(a, High)
+ P(Low) × U(a, Low)
+ StressAdjustment(a, Stress)

### Example Calculation

For a student with:

- P(High Readiness) = 0.53
- P(Low Readiness) = 0.47
- Stress = High

The expected utilities are:

**Intense Study**

EU = (0.53 × 2) + (0.47 × 11) - 5

EU = 1.23

**Light Review**

EU = (0.53 × 8) + (0.47 × 5) - 1

EU = 5.59

**Rest**

EU = (0.53 × 10) + (0.47 × -5) + 2

EU = 4.95

### Maximum Expected Utility

MEU = max(1.23, 5.59, 4.95)

MEU = 5.59

Recommended Action: Light Review

## 7. Google Calendar Integration

Google Calendar functionality is implemented in `calendar_service.py`.

The application uses:
- Google OAuth 2.0 for authorization
- Google Calendar API for event creation
- Python datetime for start and end times
- ZoneInfo for timezone handling

### Calendar Service Functions

**authenticate_google()**

Authenticates the user with Google and creates a Calendar API service.

It uses:
- `credentials.json` for OAuth client configuration
- `token.json` for previously authorized credentials

**create_calendar_event()**

Creates an event containing:
- Event title
- Description
- Start date and time
- End date and time
- Timezone

**schedule_study_session()**

Converts the selected study action into a calendar event with the appropriate duration.

### Study Session Durations

| Recommended Action | Duration |
|---|---|
| Intense Study | 180 minutes |
| Light Review | 60 minutes |
| Rest | 30 minutes |

For example, if Light Review is recommended, the application can create a one-hour event titled:

`Light Review - Databases`

Students choose the date and start time in Streamlit before creating the event.

## 8. Project Structure

```text
COSC329-Bayesian-Study-Planner/
├── app.py
├── bayesian_model.py
├── utility.py
├── calendar_service.py
├── test_utility.py
├── test_calendar_service.py
├── calendar_manual_check.py
├── requirements.txt
├── README.md
├── .gitignore
├── credentials.json
└── token.json
```

### File Descriptions

| File | Description |
|---|---|
| app.py | Streamlit interface and integration |
| bayesian_model.py | Bayesian Network, CPTs, inference |
| utility.py | Expected Utility and MEU |
| calendar_service.py | Google authentication and event creation |
| test_utility.py | Automated Expected Utility tests |
| test_calendar_service.py | Automated Calendar service tests |
| calendar_manual_check.py | Manual live Google Calendar test |
| requirements.txt | Python dependencies |
| README.md | Project documentation |
| .gitignore | Excludes local credentials and other files |

`credentials.json` and `token.json` are local files and must not be committed to GitHub.

## 9. Installation and Setup

### Prerequisites

- Python 3.11 or later
- pip
- Google account
- Google Cloud project with Google Calendar API enabled

### Clone the Repository

```bash
git clone https://github.com/NoufMesfer/COSC329-Bayesian-Study-Planner.git
cd COSC329-Bayesian-Study-Planner
```

### Create a Virtual Environment (Recommended)

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install Dependencies

```bash
python3 -m pip install -r requirements.txt
```

The required packages include:

```text
pgmpy
numpy
streamlit
google-api-python-client
google-auth-oauthlib
google-auth-httplib2
```

## 10. Google Calendar API Setup

To use calendar scheduling:

1. Open Google Cloud Console.
2. Create or select a Google Cloud project.
3. Enable the Google Calendar API.
4. Configure the Google Auth Platform consent screen.
5. Select External for the audience when appropriate.
6. Add your Google account as a test user while the application is in testing mode.
7. Create an OAuth client with application type Desktop app.
8. Download the OAuth JSON credentials.
9. Rename the file to `credentials.json`.
10. Place it in the project directory.

The application requests the following OAuth scope:

```text
https://www.googleapis.com/auth/calendar.events
```

On the first authorized request, a Google sign-in page opens in the browser.

After successful authorization, the application stores local authorization information in `token.json`.

### Security

Never commit the following files:

```text
credentials.json
token.json
```

They should be included in `.gitignore`.

The application is currently designed for local execution with a Desktop OAuth client. A publicly hosted multi-user deployment would require a different authentication design.

## 11. Running the Application

From the project directory, run:

```bash
streamlit run app.py
```

Streamlit will display a local URL, commonly:

```text
http://localhost:8501
```

### How to Use

1. Select an exam date.
2. Select the difficulty of each database concept.
3. Select your current stress level.
4. Click **Generate Study Plan**.
5. Review the Bayesian exam readiness prediction.
6. Review the Expected Utility values.
7. Check the recommended study action.
8. Select a study date and start time.
9. Click **Add to Google Calendar**.
10. Open the generated event link to verify the scheduled activity.

## 12. Testing

The project uses Python's built-in unittest framework.

Automated tests verify:
- Expected Utility calculations
- Maximum Expected Utility selection
- Stress adjustments
- Invalid input handling
- Study session durations
- Calendar event titles
- Calendar event payloads
- Mocked Google Calendar API interactions

### Run Automated Tests

```bash
python3 -m unittest discover -p "test_*.py" -v
```

At the time of the latest completed testing, all 19 automated tests passed.

The Calendar service tests use mocks to avoid creating real Google Calendar events.

### Manual Google Calendar Test

The file `calendar_manual_check.py` can be used to test the live Calendar API connection:

```bash
python3 calendar_manual_check.py
```

This creates a real event in the authorized Google Calendar.

The manual test is kept separate from automated test discovery to avoid creating unexpected events.

## 13. Limitations

The current application is a functional prototype with several limitations.

**Handcrafted Probabilities**

The Bayesian Network CPTs were manually defined rather than learned from student performance data.

**Fixed Concept Structure**

The current version supports three database concepts with Easy and Hard difficulty states.

**Simplified Exam Readiness**

Exam readiness is represented using only two states: High and Low.

**Simplified Time Representation**

Days remaining is categorized into Few or Many rather than using the exact number of days.

**Utility Assumptions**

Utility scores and stress adjustments are manually selected and do not represent validated educational recommendations.

**Local Google Authorization**

The current Google Calendar integration uses a locally authorized Google account. It is not a production-ready multi-user authentication system.

## 14. Future Improvements

Possible future improvements include:

- Allow students to enter custom course and concept names.
- Support more than three concepts.
- Learn probability distributions from real student data.
- Add more detailed difficulty and readiness levels.
- Include study history and past performance.
- Improve utility calculations using personalized preferences.
- Generate multi-day study schedules.
- Support secure Google authentication for multiple users.
- Add additional automated Bayesian inference and end-to-end tests.

## 15. References

- pgmpy Documentation: https://pgmpy.org/
- Streamlit Documentation: https://docs.streamlit.io/
- Google Calendar API: https://developers.google.com/workspace/calendar/api/guides/overview
- Google OAuth 2.0: https://developers.google.com/identity/protocols/oauth2
- Python unittest: https://docs.python.org/3/library/unittest.html
- Python zoneinfo: https://docs.python.org/3/library/zoneinfo.html

## 16. Conclusion

The Bayesian Study Planner demonstrates how probabilistic reasoning and decision theory can be combined in an interactive application.

The Bayesian Network estimates exam readiness under uncertainty, Expected Utility selects a study action, and Google Calendar integration allows the student to schedule that activity.

The project combines Bayesian inference, decision-making, software integration, and automated testing in a working study-planning prototype.