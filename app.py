
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

import streamlit as st

from bayesian_model import build_model, predict_readiness
from utility import recommend_action
from calendar_service import schedule_study_session


st.set_page_config(
    page_title="Bayesian Study Planner",
    page_icon="📚"
)

st.title("📚 Bayesian Study Planner")

st.write(
    "A personalized study planner using Bayesian networks."
)

# --------------------------------------------------
# 1. Student Information
# --------------------------------------------------

st.subheader("Student Information")

exam_date = st.date_input(
    "When is your exam?",
    min_value=date.today()
)

concepts = [
    "ER Diagrams",
    "SQL Queries",
    "Normalization"
]

st.subheader("Concept Difficulties")

difficulties = {}

for i, concept in enumerate(concepts, start=1):
    difficulties[f"Concept{i}Difficulty"] = st.selectbox(
        f"How difficult is {concept}?",
        ["Easy", "Hard"]
    )

stress = st.selectbox(
    "What is your current stress level?",
    ["Low", "High"]
)

days_remaining = (exam_date - date.today()).days


# --------------------------------------------------
# 2. Bayesian Inference
# --------------------------------------------------

if st.button("Generate Study Plan"):

    evidence = {
        **difficulties,
        "Stress": stress,
        "DaysRemaining": (
            "Few" if days_remaining <= 3 else "Many"
        )
    }

    st.success("Your information has been recorded!")

    st.write("**Course:** Databases")

    for i, concept in enumerate(concepts, start=1):
        st.write(
            f"**{concept}:**",
            difficulties[f"Concept{i}Difficulty"]
        )

    st.write("**Stress Level:**", stress)
    st.write("**Exam Date:**", exam_date)
    st.write("**Days Remaining:**", days_remaining)

    display_evidence = {
        concept: difficulties[f"Concept{i}Difficulty"]
        for i, concept in enumerate(concepts, start=1)
    }

    display_evidence["Stress"] = stress
    display_evidence["Days Remaining"] = evidence["DaysRemaining"]

    st.subheader("Student Evidence")
    st.write(display_evidence)

    # Build and run Bayesian Network
    model = build_model()
    result = predict_readiness(model, evidence)

    high_readiness = float(
        result.get_value(ExamReadiness="High")
    )

    low_readiness = float(
        result.get_value(ExamReadiness="Low")
    )

    st.subheader("Exam Readiness Prediction")

    st.write(f"High Readiness: {high_readiness:.2%}")
    st.write(f"Low Readiness: {low_readiness:.2%}")

    st.progress(high_readiness)

    # --------------------------------------------------
    # 3. Expected Utility and MEU
    # --------------------------------------------------

    best_action, utilities = recommend_action(
        high_readiness,
        stress
    )

    # Save results across Streamlit reruns
    st.session_state["recommended_action"] = best_action
    st.session_state["utilities"] = utilities
    st.session_state["high_readiness"] = high_readiness
    st.session_state["low_readiness"] = low_readiness

    st.subheader("Expected Utility Analysis")

    for action, utility in utilities.items():
        st.write(f"**{action}:** {utility:.2f}")

    st.subheader("Recommended Study Action")
    st.success(f"Recommended Action: {best_action}")

    st.write(
        f"This action has the highest expected utility "
        f"({utilities[best_action]:.2f}), based on your "
        f"exam readiness and stress level."
    )

    st.info(
        "Exam readiness has been calculated "
        "using Bayesian inference."
    )


# --------------------------------------------------
# 4. Google Calendar Integration
# --------------------------------------------------

# IMPORTANT:
# This section is outside the Generate Study Plan block.

if "recommended_action" in st.session_state:

    st.subheader("Schedule Your Study Session")

    st.write(
        "**Recommended Action:**",
        st.session_state["recommended_action"]
    )

    calendar_date = st.date_input(
        "Choose a study date",
        min_value=date.today(),
        key="calendar_date"
    )

    calendar_time = st.time_input(
        "Choose a start time",
        value=time(14, 0),
        key="calendar_time"
    )

    timezone = "America/Vancouver"

    if st.button("Add to Google Calendar"):

        start_time = datetime.combine(
            calendar_date,
            calendar_time,
            tzinfo=ZoneInfo(timezone)
        )

        if start_time <= datetime.now(ZoneInfo(timezone)):
            st.error(
                "Please select a future date and time."
            )

        else:
            try:
                event = schedule_study_session(
                    action=st.session_state["recommended_action"],
                    start_time=start_time,
                    concept="Databases",
                    timezone=timezone
                )

                st.session_state["calendar_event"] = {
                    "summary": event.get("summary"),
                    "link": event.get("htmlLink")
                }

            except Exception as error:
                st.error(
                    f"Calendar scheduling failed: {error}"
                )

    # Keep the success message visible after reruns
    if "calendar_event" in st.session_state:

        st.success(
            "Study session added to Google Calendar!"
        )

        event_link = st.session_state["calendar_event"]["link"]

        if event_link:
            st.link_button(
                "View Event in Google Calendar",
                event_link
            )
