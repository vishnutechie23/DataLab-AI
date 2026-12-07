
import streamlit as st

from utils.Style import apply_custom_css
from utils.auth import require_auth
from utils.api_client import log_activity

from modules.data_loader import get_active_dataframe
from modules.ai_assistant import get_dataset_answer

require_auth()
apply_custom_css()

st.title("🤖 AI Data Assistant")
st.caption("Ask questions and explore your dataset intelligently.")

st.divider()

df = get_active_dataframe()

if df is None:
    st.warning("Please upload a dataset first.")
    st.stop()

# Dataset Information
st.subheader("📊 Dataset Information")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Records", f"{len(df):,}")

with col2:
    st.metric("Total Columns", f"{df.shape[1]:,}")

with col3:
    st.metric(
        "Missing Values",
        f"{df.isnull().sum().sum():,}"
    )

with st.expander("View Available Dataset Columns"):
    st.write(", ".join(df.columns.astype(str)))

st.divider()

# Suggested Questions
st.subheader("💡 Suggested Questions")

suggested_questions = [
    "How many rows are there?",
    "How many columns are there?",
    "How many missing values are there?",
    "How many duplicate rows are there?",
    "Show numerical columns",
    "Show categorical columns"
]

selected_question = st.selectbox(
    "Choose a suggested question",
    ["Select a question"] + suggested_questions
)

st.divider()

# Ask Question
st.subheader("💬 Ask Your Question")

question = st.text_input(
    "Enter your question",
    placeholder="Example: How many missing values are there?"
)

if st.button("🤖 Get Answer", type="primary"):

    final_question = (
        question.strip()
        if question.strip()
        else (
            selected_question
            if selected_question != "Select a question"
            else ""
        )
    )

    if not final_question:
        st.warning("Please enter or select a question.")

    else:
        try:
            answer = get_dataset_answer(df, final_question)

            st.session_state["last_question"] = final_question
            st.session_state["last_answer"] = answer

            # Activity Logging
            log_activity(
                "ai_assistant",
                {
                    "filename": st.session_state.get("file_name"),
                    "question_length": len(final_question),
                    "question_source": (
                        "custom"
                        if question.strip()
                        else "suggested"
                    )
                }
            )

        except Exception as e:
            st.error(f"Unable to generate answer: {e}")

# Answer Display
if "last_answer" in st.session_state:

    st.divider()

    st.subheader("💬 Assistant Response")

    st.info(
        f"**Question:** {st.session_state['last_question']}"
    )

    st.success(st.session_state["last_answer"])

st.divider()

st.caption(
    "Note: This assistant currently uses rule-based responses. "
    "LLM API integration will be added in a later stage."
)
