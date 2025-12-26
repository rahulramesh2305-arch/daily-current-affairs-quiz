# ==============================
# quiz_app.py — DAILY QUIZ UI
# ==============================

import json
import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Daily Current Affairs Quiz", layout="centered")

# ------------------------------
# Load quiz
# ------------------------------

@st.cache_data
def load_quiz():
    with open("current_affairs_quiz.json", "r") as f:
        return json.load(f)

quiz = load_quiz()

st.title("📰 Daily Current Affairs Quiz")
st.caption(f"📅 {quiz['generated_at'][:10]} • 🌍 {quiz['scope']} • 🔥 {quiz['difficulty']}")

questions = quiz["questions"]

# ------------------------------
# Session state
# ------------------------------

if "index" not in st.session_state:
    st.session_state.index = 0
    st.session_state.score = 0
    st.session_state.answers = {}

q = questions[st.session_state.index]

st.markdown(f"### Q{st.session_state.index + 1}. ({q['category']})")
st.write(q["question"])

choice = st.radio(
    "Select your answer:",
    q["options"],
    key=f"q_{st.session_state.index}"
)

# ------------------------------
# Submit
# ------------------------------

if st.button("Submit"):
    correct = q["correct_answer"]

    if choice == correct:
        st.success("✅ Correct!")
        st.session_state.score += 1
    else:
        st.error(f"❌ Incorrect. Correct answer: **{correct}**")

    st.info(q["explanation"])
    st.session_state.answers[st.session_state.index] = choice

    if st.session_state.index < len(questions) - 1:
        st.session_state.index += 1
        st.rerun()

# ------------------------------
# Finish
# ------------------------------

if st.session_state.index == len(questions) - 1:
    st.markdown("---")
    st.markdown(
        f"### 🏁 Final Score: **{st.session_state.score} / {len(questions)}**"
    )

    if st.button("Restart"):
        st.session_state.index = 0
        st.session_state.score = 0
        st.session_state.answers = {}
        st.rerun()
