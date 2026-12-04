# """Streamlit chat app for the HR Policy Assistant.

# Run with:  streamlit run app.py
# """

# import streamlit as st

# from hr_assistant.logger import get_logger
# from hr_assistant.pipeline import ask, build_hr_assistant

# logger = get_logger(__name__)

# st.set_page_config(page_title="HR Policy Assistant", page_icon="🤖")
# st.title("🤖 HR Policy Assistant")
# st.caption("Ask me anything about the company HR policy document.")


# @st.cache_resource(show_spinner="Setting up the assistant (only happens once)...")
# def get_agent():
#     return build_hr_assistant()


# agent = get_agent()

# if "messages" not in st.session_state:
#     st.session_state.messages = []

# # Show the past conversation
# for message in st.session_state.messages:
#     with st.chat_message(message["role"]):
#         st.markdown(message["content"])

# # Get a new question from the user
# question = st.chat_input("Ask a question about HR policy...")

# if question:
#     logger.info("=== Streamlit run: new question received ===")
#     st.session_state.messages.append({"role": "user", "content": question})
#     with st.chat_message("user"):
#         st.markdown(question)

#     with st.chat_message("assistant"):
#         with st.spinner("Thinking..."):
#             answer = ask(agent, question)
#         st.markdown(answer)
#     st.session_state.messages.append({"role": "assistant", "content": answer})




"""Modern Streamlit UI for HR RAG Assist."""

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
    .stApp {
        background: #F5F7FB;
    }

    [data-testid="stSidebar"] {
        background: #101827;
    }

    [data-testid="stSidebar"] * {
        color: #E5E7EB;
    }

    .brand {
        font-size: 25px;
        font-weight: 750;
        color: #2563EB;
        letter-spacing: -0.7px;
    }

    .hero {
        background: linear-gradient(120deg, #172554, #2563EB);
        padding: 30px;
        border-radius: 18px;
        color: white;
        margin: 12px 0 25px 0;
    }

    .hero h1 {
        color: white;
        font-size: 30px;
        margin-bottom: 8px;
    }

    .hero p {
        color: #DBEAFE;
        margin-bottom: 0;
        font-size: 15px;
    }

    .suggestion {
        background: white;
        padding: 17px;
        border: 1px solid #E2E8F0;
        border-radius: 13px;
        min-height: 100px;
    }

    .suggestion-title {
        font-weight: 650;
        color: #172554;
        font-size: 15px;
    }

    .suggestion-desc {
        color: #64748B;
        font-size: 12px;
    }

    [data-testid="stChatMessage"] {
        border: 1px solid #E5EAF2;
        border-radius: 14px;
        padding: 14px;
        background: white;
    }

    [data-testid="stChatInput"] {
        border-radius: 14px;
    }

    .footer {
        text-align: center;
        color: #94A3B8;
        font-size: 12px;
        padding: 20px 0;
    }

    #MainMenu, footer {
        visibility: hidden;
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

    columns = st.columns(2)

    for index, (title, question_text) in enumerate(suggestions):
        with columns[index % 2]:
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

            if st.button(
                f"Ask about {title.split(' ', 1)[-1]}",
                key=f"suggestion_{index}",
                use_container_width=True,
            ):
                st.session_state.pending_question = question_text
                st.rerun()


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

        with st.spinner("Searching HR documents and preparing your answer..."):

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
    Powered by LangChain · Groq · Qdrant
    <br>
    Always verify important HR decisions with your HR department.
</div>
""", unsafe_allow_html=True)
