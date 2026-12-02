from datetime import date, datetime, time
from zoneinfo import ZoneInfo

import streamlit as st

from bayesian_model import build_model, predict_readiness
from utility import recommend_action
from calendar_service import schedule_study_session


st.set_page_config(
    page_title="Bayesian Study Planner",
    page_icon="📚",
    layout="centered"
)

st.title("📚 Bayesian Study Planner")
st.caption(
    "Your personalized AI-powered exam preparation assistant."
)

# --------------------------------------------------
# 1. Student Information
# --------------------------------------------------

st.subheader("📝 Student Information")

exam_date = st.date_input(
    "When is your exam?",
    min_value=date.today()
)

concepts = [
    "ER Diagrams",
    "SQL Queries",
    "Normalization"
]

st.subheader("📖 Concept Difficulties")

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
# 2. Bayesian Inference and Study Recommendation
# --------------------------------------------------

if st.button(
    "Generate Study Plan",
    type="primary",
    use_container_width=True
):

    evidence = {
        **difficulties,
        "Stress": stress,
        "DaysRemaining": (
            "Few" if days_remaining <= 3 else "Many"
        )
    }

    # Display readable evidence
    display_evidence = {
        concept: difficulties[f"Concept{i}Difficulty"]
        for i, concept in enumerate(concepts, start=1)
    }

    display_evidence["Stress"] = stress
    display_evidence["Days Remaining"] = evidence["DaysRemaining"]

    # Build and run Bayesian Network
    model = build_model()
    result = predict_readiness(model, evidence)

    high_readiness = float(
        result.get_value(ExamReadiness="High")
    )

    low_readiness = float(
        result.get_value(ExamReadiness="Low")
    )

    # Calculate Expected Utility
    best_action, utilities = recommend_action(
        high_readiness,
        stress
    )

    # Preserve recommendation across Streamlit reruns
    st.session_state["recommended_action"] = best_action
    st.session_state["utilities"] = utilities

    # Clear previously scheduled event when generating a new plan
    st.session_state.pop("calendar_event", None)

    st.divider()

    st.subheader("🎯 Exam Readiness")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "High Readiness",
            f"{high_readiness:.1%}",
            border=True
        )

    with col2:
        st.metric(
            "Low Readiness",
            f"{low_readiness:.1%}",
            border=True
        )

    st.progress(high_readiness)

    st.subheader("Your Personalized Study Plan")

    with st.container(border=True):
        st.success(f"Recommended Action: {best_action}")

        st.metric(
            "Maximum Expected Utility",
            f"{utilities[best_action]:.2f}"
        )

        st.caption(
            "This recommendation is based on your "
            "exam readiness and stress level."
        )

    st.subheader("📊 Compare Study Actions")

    st.bar_chart(
        utilities,
        horizontal=True,
        height=230
    )

    with st.expander("🔍 View Student Evidence"):
        for key, value in display_evidence.items():
            st.write(f"**{key}:** {value}")


# --------------------------------------------------
# 3. Google Calendar Integration
# --------------------------------------------------

# Keep this section outside Generate Study Plan
# so it remains available when Streamlit reruns.

if "recommended_action" in st.session_state:

    st.divider()
    st.subheader("📅 Schedule Your Study Session")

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

    if st.button(
        "📅 Add to Google Calendar",
        use_container_width=True
    ):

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

    # Preserve confirmation after reruns
    if "calendar_event" in st.session_state:

        st.success(
            "Study session added to Google Calendar!"
        )

        event_link = st.session_state["calendar_event"]["link"]

        if event_link:
            st.link_button(
                "🔗 View Event in Google Calendar",
                event_link,
                use_container_width=True
            )
