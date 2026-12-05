
"""Central configuration for the HR Policy Assistant."""

import os
from dotenv import load_dotenv

load_dotenv()


def get_setting(name: str, default=None):
    """
    Read configuration from environment variables first,
    then fall back to Streamlit Cloud secrets.
    """

    value = os.getenv(name)

    if value:
        return value

    try:
        import streamlit as st

        value = st.secrets.get(name, default)
        return value

    except Exception:
        return default


# API KEYS
GROQ_API_KEY = get_setting("GROQ_API_KEY")
JINA_API_KEY = get_setting("JINA_API_KEY")


# GUARD MODEL
GUARD_MODEL_NAME = "openai/gpt-oss-safeguard-20b"


# LANGSMITH TRACING
LANGSMITH_TRACING = get_setting("LANGSMITH_TRACING", "false")
LANGSMITH_ENDPOINT = get_setting("LANGSMITH_ENDPOINT")
LANGSMITH_API_KEY = get_setting("LANGSMITH_API_KEY")
LANGSMITH_PROJECT = get_setting("LANGSMITH_PROJECT")


# DATA PATH
DATA_DIR_PATH = "data"


# QDRANT VECTOR STORE
QDRANT_URL = get_setting("QDRANT_URL")
QDRANT_API_KEY = get_setting("QDRANT_API_KEY")
QDRANT_COLLECTION_NAME = get_setting(
    "QDRANT_COLLECTION_NAME",
    "hr_policy"
)


# MODELS
LLM_MODEL_NAME = get_setting(
    "LLM_MODEL_NAME",
    "openai/gpt-oss-20b"
)

EMBEDDING_MODEL_NAME = "jina-embeddings-v2-base-en"


# TEXT SPLITTING
CHUNK_SIZE = 500
CHUNK_OVERLAP = 60


# RETRIEVAL
TOP_K_RESULTS = 3


# SYSTEM PROMPT
SYSTEM_PROMPT = """
You are a professional HR Policy Assistant.

Follow these rules strictly:

1. Always search the HR documents using the search_hr_policy
   tool before answering HR questions.

2. Answer only using the retrieved document content.

3. Never invent, assume, or add company policy rules.

4. Do not use general HR knowledge as company policy.

5. If information is missing, say:
   "I'm sorry, but I don't have that information in the HR policy documents."

6. If retrieved documents contain conflicting information,
   clearly explain the conflict. Do not choose one rule without evidence.

7. Never interpret missing information as permission or prohibition.

8. For every factual answer, include a Sources section.

9. In Sources, mention the exact source filename provided
   by the search tool.

10. If a page number is available, include it in the citation.

11. Never invent filenames, page numbers, or document references.

12. Keep answers clear, concise, and professional.

13. If retrieved content is insufficient to answer the question,
    clearly mention that.
"""


def check_api_keys() -> None:
    """Validate required API keys and configuration."""

    missing = []

    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")

    if not JINA_API_KEY:
        missing.append("JINA_API_KEY")

    if not QDRANT_URL:
        missing.append("QDRANT_URL")

    if not QDRANT_API_KEY:
        missing.append("QDRANT_API_KEY")

    if missing:
        raise ValueError(
            "Missing configuration: " + ", ".join(missing)
        )
