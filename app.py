"""Streamlit dashboard for Fake Productivity Detector."""

from __future__ import annotations

import pickle
from pathlib import Path

import pandas as pd
import streamlit as st

from model import APP_CATEGORY_MAP, FEATURE_COLUMNS, MODEL_FILE, train_model
# i am developing a new project 


st.set_page_config(
    page_title="Fake Productivity Detector",
    page_icon="FP",
    layout="centered",
)


def load_or_train_model() -> dict:
    """Load the saved model, training it first if needed."""
    if not MODEL_FILE.exists():
        train_model()

    with MODEL_FILE.open("rb") as file:
        return pickle.load(file)


def productivity_score(
    events_per_min: int,
    idle_time: int,
    app_category: str,
    tab_switches: int,
    fake_probability: float,
) -> int:
    """Calculate a readable 0-100 score for the dashboard."""
    activity_score = min(events_per_min / 100, 1.0) * 35
    idle_penalty = min(idle_time / 90, 1.0) * 25
    switch_penalty = min(tab_switches / 30, 1.0) * 20
    app_bonus = {"productive": 25, "mixed": 12, "non_productive": 0}[app_category]
    probability_penalty = fake_probability * 20

    score = activity_score + app_bonus - idle_penalty - switch_penalty - probability_penalty + 35
    return int(max(0, min(100, round(score))))


def explain_prediction(
    events_per_min: int,
    idle_time: int,
    app_category: str,
    tab_switches: int,
    prediction: int,
) -> list[str]:
    """Create concise human-readable reasons for the result."""
    reasons: list[str] = []

    if events_per_min < 35:
        reasons.append("Low activity volume suggests the user may not be actively working.")
    elif events_per_min > 70:
        reasons.append("High activity volume supports real engagement.")

    if idle_time > 45:
        reasons.append("Long idle time is a strong fake-productivity signal.")
    elif idle_time < 15:
        reasons.append("Short idle time supports active work.")

    if app_category == "non_productive":
        reasons.append("The selected app category is non-productive.")
    elif app_category == "productive":
        reasons.append("The selected app category is work-oriented.")

    if tab_switches > 15:
        reasons.append("Frequent switching can indicate distraction or performative activity.")
    elif tab_switches <= 5:
        reasons.append("Low switching frequency suggests focused work.")

    if not reasons:
        reasons.append("The model used the combined pattern of all inputs for this decision.")

    result = "fake productivity" if prediction == 1 else "real productivity"
    reasons.insert(0, f"The model classified this session as {result}.")
    return reasons


bundle = load_or_train_model()
model = bundle["model"]
accuracy = bundle.get("accuracy")
confusion_matrix = bundle.get("confusion_matrix")

st.title("Fake Productivity Detector")
st.caption("Estimate whether a work session looks genuinely productive or performative.")

with st.sidebar:
    st.header("Session Inputs")
    events_per_min = st.slider("Events per minute", min_value=0, max_value=150, value=60)
    idle_time = st.slider("Idle time (seconds)", min_value=0, max_value=120, value=20)
    app_category = st.selectbox("App type", options=["productive", "mixed", "non_productive"])
    tab_switches = st.slider("Tab/window switches per minute", min_value=0, max_value=40, value=6)

input_data = pd.DataFrame(
    [
        {
            "events_per_min": events_per_min,
            "idle_time": idle_time,
            "app_category_code": APP_CATEGORY_MAP[app_category],
            "tab_switches": tab_switches,
        }
    ],
    columns=FEATURE_COLUMNS,
)

prediction = int(model.predict(input_data)[0])
probabilities = model.predict_proba(input_data)[0]
fake_probability = float(probabilities[1]) if len(probabilities) > 1 else float(prediction)
score = productivity_score(events_per_min, idle_time, app_category, tab_switches, fake_probability)

metric_col_1, metric_col_2, metric_col_3 = st.columns(3)
metric_col_1.metric("Productivity score", f"{score}/100")
metric_col_2.metric("Fake probability", f"{fake_probability:.0%}")
metric_col_3.metric("Model accuracy", f"{accuracy:.0%}" if accuracy is not None else "N/A")

if prediction == 1:
    st.warning("Prediction: Fake productivity")
else:
    st.success("Prediction: Real productivity")

st.subheader("Why this result?")
for reason in explain_prediction(events_per_min, idle_time, app_category, tab_switches, prediction):
    st.write(f"- {reason}")

st.subheader("Input Profile")
chart_data = pd.DataFrame(
    {
        "feature": ["Events/min", "Idle seconds", "App category code", "Tab switches"],
        "value": [events_per_min, idle_time, APP_CATEGORY_MAP[app_category], tab_switches],
    }
)
st.bar_chart(chart_data, x="feature", y="value")

if confusion_matrix:
    st.subheader("Training Confusion Matrix")
    st.dataframe(
        pd.DataFrame(
            confusion_matrix,
            index=["Actual real", "Actual fake"],
            columns=["Predicted real", "Predicted fake"],
        ),
        use_container_width=True,
    )

st.info("Tip: run data_collector.py to create activity_log.csv, then use model.py as the place to extend training from real logs.")
