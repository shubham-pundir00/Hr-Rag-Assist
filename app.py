
"""Modern, compact Streamlit UI for HR RAG Assist."""

import streamlit as st

from hr_assistant.logger import get_logger
from hr_assistant.pipeline import ask, build_hr_assistant

logger = get_logger(__name__)

st.set_page_config(
    page_title="HR Assist | AI Policy Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
    /* Main application */
    .stApp {
        background: #F5F7FB;
    }

    /* Compact page spacing */
    [data-testid="stAppViewBlockContainer"],
    [data-testid="stMainBlockContainer"] {
        padding-top: 0.4rem !important;
        padding-bottom: 0.3rem !important;
    }

    [data-testid="stVerticalBlock"] {
        gap: 0.55rem !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #101827;
    }

    [data-testid="stSidebar"] * {
        color: #E5E7EB;
    }

    .brand {
        font-size: 25px;
        font-weight: 750;
        color: #60A5FA;
        letter-spacing: -0.7px;
    }

    /* Hero section */
    .hero {
        background: linear-gradient(120deg, #172554, #2563EB);
        padding: 17px 24px;
        border-radius: 16px;
        color: white;
        margin: 2px 0 8px 0;
    }

    .hero h1 {
        color: white;
        font-size: 27px;
        margin: 0 0 5px 0;
        font-weight: 750;
    }

    .hero p {
        color: #DBEAFE;
        margin: 0;
        font-size: 14px;
    }

    /* Section heading */
    h3 {
        margin-top: 4px !important;
        margin-bottom: 8px !important;
    }

    /* Suggestion cards */
    .suggestion {
        background: white;
        padding: 15px 16px;
        border: 1px solid #E2E8F0;
        border-radius: 13px;
        min-height: 76px;
        box-sizing: border-box;
        transition: all 0.2s ease;
    }

    .suggestion:hover {
        border-color: #93C5FD;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.08);
    }

    .suggestion-title {
        font-weight: 650;
        color: #172554;
        font-size: 14px;
    }

    .suggestion-desc {
        color: #64748B;
        font-size: 12px;
        margin-top: 5px;
        line-height: 1.5;
    }

    /* Suggestion button spacing */
    .suggestion-button {
        margin-top: 12px;
        margin-bottom: 12px;
    }

    .suggestion-button .stButton button {
        min-height: 36px;
        padding: 5px 10px;
        border-radius: 9px;
        font-weight: 550;
    }

    /* General buttons */
    .stButton button {
        border-radius: 9px;
        font-weight: 550;
    }

    /* Chat messages */
    [data-testid="stChatMessage"] {
        border: 1px solid #E5EAF2;
        border-radius: 14px;
        padding: 12px;
        background: white;
    }

    /* Chat input */
    [data-testid="stChatInput"] {
        border-radius: 14px;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #94A3B8;
        font-size: 10px;
        padding: 4px 0;
        margin: 0;
    }

    /* Hide Streamlit toolbar and branding */
    #MainMenu,
    [data-testid="stToolbar"],
    [data-testid="stHeader"],
    [data-testid="stFooter"],
    .stDeployButton {
        display: none !important;
    }

    /* Smaller laptop screens */
    @media (max-height: 800px) {
        .hero {
            padding: 12px 20px;
            margin-bottom: 5px;
        }

        .hero h1 {
            font-size: 24px;
        }

        .suggestion {
            min-height: 68px;
            padding: 11px 13px;
        }

        .suggestion-button {
            margin-top: 7px;
            margin-bottom: 8px;
        }

        [data-testid="stVerticalBlock"] {
            gap: 0.4rem !important;
        }

        .footer {
            display: none;
        }
    }

    /* Mobile screens */
    @media (max-width: 768px) {
        .hero {
            padding: 16px;
        }

        .hero h1 {
            font-size: 22px;
        }

        .suggestion {
            min-height: 76px;
        }
    }
</style>
""", unsafe_allow_html=True)


# ---------------- AGENT ----------------

@st.cache_resource(show_spinner="Initializing HR Assistant...")
def get_agent():
    return build_hr_assistant()


# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown(
        '<div class="brand">🤖 HR Assist</div>',
        unsafe_allow_html=True,
    )

    st.caption("AI-powered HR Policy Assistant")

    st.divider()

    st.markdown("### Navigation")

    if st.button("➕ New conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_question = None
        st.rerun()

    st.markdown("### About")

    st.markdown("""
    Your intelligent HR policy companion.

    Ask questions about:
    - Employee handbook
    - Leave policies
    - Work from home
    - Attendance
    - Employee conduct
    """)

    st.divider()

    st.markdown("### Technology")

    st.caption("🐍 Python · Streamlit")
    st.caption("🦜 LangChain · Groq")
    st.caption("🔎 Qdrant · Jina Embeddings")

    st.divider()

    st.caption("HR Assist | Portfolio Project")
    st.caption("Answers are based on available HR documents.")


# ---------------- MAIN HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>How can I help you today? 👋</h1>
    <p>
        Get clear answers about company HR policies.
        Ask your question in natural language.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- WELCOME SCREEN ----------------

if not st.session_state.messages:

    st.markdown("### Explore HR policies")

    suggestions = [
        ("📅 Leave Policy", "What is the company's leave policy?"),
        ("🏠 Work From Home", "What are the work from home rules?"),
        ("👥 Employee Conduct", "What are the employee conduct rules?"),
        ("⏰ Attendance", "What are the attendance rules?"),
    ]

    columns = st.columns(2, gap="large")

    for index, (title, question_text) in enumerate(suggestions):

        with columns[index % 2]:

            # Card
            st.markdown(
                f"""
                <div class="suggestion">
                    <div class="suggestion-title">{title}</div>
                    <div class="suggestion-desc">
                        Click below to ask this question.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Separate button container with proper spacing
            with st.container(key=f"suggestion_button_{index}"):
                st.markdown(
                    '<div class="suggestion-button">',
                    unsafe_allow_html=True,
                )

                if st.button(
                    f"Ask about {title.split(' ', 1)[-1]}",
                    key=f"suggestion_{index}",
                    use_container_width=True,
                ):
                    st.session_state.pending_question = question_text
                    st.rerun()

                st.markdown("</div>", unsafe_allow_html=True)


# ---------------- CHAT HISTORY ----------------

for message in st.session_state.messages:

    avatar = "🧑" if message["role"] == "user" else "🤖"

    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])


# ---------------- QUESTION INPUT ----------------

question = st.chat_input(
    "Ask anything about company HR policies..."
)

if st.session_state.pending_question:
    question = st.session_state.pending_question
    st.session_state.pending_question = None


# ---------------- GENERATE RESPONSE ----------------

if question:

    logger.info("New question received: %s", question)

    st.session_state.messages.append({
        "role": "user",
        "content": question,
    })

    with st.chat_message("user", avatar="🧑"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="🤖"):

        with st.spinner(
            "Searching HR documents and preparing your answer..."
        ):

            try:
                agent = get_agent()
                answer = ask(agent, question)

            except Exception:
                logger.exception("Chat response generation failed")
                answer = (
                    "Sorry, something went wrong. "
                    "Please try again."
                )

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
    })


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    Powered by Shubham Kumar ·
    Always verify important HR decisions with HR.
</div>
""", unsafe_allow_html=True)
