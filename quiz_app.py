import streamlit as st
import json
from datetime import datetime

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="Daily Current Affairs Quiz",
    page_icon="📰",
    layout="centered"
)

st.title("📰 Daily Current Affairs Quiz")
st.caption(f"Quiz of the Day — {datetime.utcnow().strftime('%d %B %Y')}")

# -----------------------------
# LOAD QUIZ DATA
# -----------------------------
QUIZ_FILE = "current_affairs_quiz.json"

try:
    with open(QUIZ_FILE, "r", encoding="utf-8") as f:
        quiz = json.load(f)
except FileNotFoundError:
    st.error("Quiz file not found. Please generate today's quiz first.")
    st.stop()

questions = quiz.get("questions", [])

if not questions:
    st.warning("No questions available for today.")
    st.stop()

# -----------------------------
# SESSION STATE INIT
# -----------------------------
if "q_index" not in st.session_state:
    st.session_state.q_index = 0

if "selected_answer" not in st.session_state:
    st.session_state.selected_answer = None

if "submitted" not in st.session_state:
    st.session_state.submitted = False

if "score" not in st.session_state:
    st.session_state.score = 0

# -----------------------------
# END OF QUIZ
# -----------------------------
if st.session_state.q_index >= len(questions):
    st.success("🎉 Quiz completed!")
    st.markdown(
        f"""
        ### 📊 Your Score  
        **{st.session_state.score} / {len(questions)}**
        """
    )

    st.progress(st.session_state.score / len(questions))

    if st.button("🔁 Restart Quiz"):
        st.session_state.q_index = 0
        st.session_state.selected_answer = None
        st.session_state.submitted = False
        st.session_state.score = 0
        st.rerun()

    st.stop()

# -----------------------------
# CURRENT QUESTION
# -----------------------------
q = questions[st.session_state.q_index]

st.markdown(f"### Question {st.session_state.q_index + 1} of {len(questions)}")
st.markdown(f"**Category:** {q['category']}")

st.write(q["question"])

# -----------------------------
# ANSWER OPTIONS
# -----------------------------
st.session_state.selected_answer = st.radio(
    "Choose one option:",
    q["options"],
    index=None,
    key=f"radio_{st.session_state.q_index}"
)

# -----------------------------
# SUBMIT ANSWER
# -----------------------------
if st.button("✅ Submit Answer", disabled=st.session_state.submitted):
    if st.session_state.selected_answer is None:
        st.warning("Please select an answer first.")
    else:
        st.session_state.submitted = True

        if st.session_state.selected_answer == q["correct_answer"]:
            st.success("✅ Correct!")
            st.session_state.score += 1
        else:
            st.error(f"❌ Wrong! Correct answer: **{q['correct_answer']}**")

# -----------------------------
# EXPLANATION + NEXT
# -----------------------------
if st.session_state.submitted:
    st.markdown("### 📰 What actually happened")
    st.write(q["explanation"])

    st.markdown("---")

    if st.button("➡️ Next Question"):
        st.session_state.q_index += 1
        st.session_state.selected_answer = None
        st.session_state.submitted = False
        st.rerun()



