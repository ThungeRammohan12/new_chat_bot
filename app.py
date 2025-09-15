import streamlit as st
from prompt_utils import generate_greeting, get_candidate_questions
import json
import os

st.set_page_config(page_title="TalentScout Hiring Assistant", layout="centered")
st.title("🤖 TalentScout - Hiring Assistant Chatbot")

# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "submitted" not in st.session_state:
    st.session_state.submitted = False
if "questions" not in st.session_state:
    st.session_state.questions = []
if "answers" not in st.session_state:
    st.session_state.answers = {}
if "debug_info" not in st.session_state:
    st.session_state.debug_info = ""   # store API debug messages

# Candidate Details Form
with st.form("candidate_form"):
    full_name = st.text_input("Full Name")
    email = st.text_input("Email Address")
    phone = st.text_input("Phone Number")
    experience = st.slider("Years of Experience", 0, 30, 1)
    position = st.text_input("Desired Position")
    location = st.text_input("Current Location")
    tech_stack = st.text_input(" ")

    submitted = st.form_submit_button("Start Interview")

# Handle form submission
if submitted:
    st.session_state.submitted = True
    st.session_state.chat_history = []
    st.session_state.chat_history.append(("bot", generate_greeting(full_name)))
    st.session_state.chat_history.append(("user", f"My tech stack includes: {tech_stack}"))
    st.session_state.chat_history.append(("bot", "Great! Let me ask you a few technical questions."))

    # Always generate questions from LLM (with fallback inside prompt_utils)
    questions = get_candidate_questions(tech_stack)

    # Detect if API failed (starts with ⚠️ from prompt_utils)
    if isinstance(questions, str) and questions.startswith("⚠️"):
        st.session_state.debug_info = questions
        st.session_state.questions = []
    else:
        st.session_state.questions = questions
        st.session_state.debug_info = "✅ Questions generated successfully from AI."
 
    st.session_state.answers = {}  # Reset previous answers

# Display chat history
if st.session_state.submitted:
    for role, msg in st.session_state.chat_history:
        if role == "bot":
            st.markdown(f"**🤖 {msg}**")
        else:
            st.markdown(f"> {msg}")

    # Show debug info
    if st.session_state.debug_info:
        st.info(st.session_state.debug_info)

    # Show questions + input boxes
    if st.session_state.questions:
        st.subheader("📝 Your Answers:")
        for i, question in enumerate(st.session_state.questions):
            answer = st.text_area(f"{i+2}. {question}", key=f"answer_input_{i}")
            st.session_state.answers[question] = answer
    else:
        st.warning("⚠️ No AI questions available (API failed). Please check your API key.")

    # Submit Answers
    if st.button("Submit Answers"):
        st.success("✅ Thank you! Your answers have been recorded.")

        # Display the final answers
        st.subheader("📋 Your Responses:")
        for q, a in st.session_state.answers.items():
            st.markdown(f"**Q:** {q}")
            st.markdown(f"**A:** {a if a else '*No answer provided*'}")