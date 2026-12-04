
"""All settings for the app live here in one place."""

import os
from dotenv import load_dotenv

load_dotenv()

# API KEYS
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
JINA_API_KEY = os.getenv("JINA_API_KEY")

# GUARD MODEL
GUARD_MODEL_NAME = "openai/gpt-oss-safeguard-20b"

# LANGSMITH TRACING
LANGSMITH_TRACING = os.getenv("LANGSMITH_TRACING", "false")
LANGSMITH_ENDPOINT = os.getenv("LANGSMITH_ENDPOINT")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT")

# DATA PATH
# DATA_FILE_PATH = os.path.join("data", "hr_policy.txt")
DATA_DIR_PATH = "data"

# QDRANT VECTOR STORE
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
QDRANT_COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME", "hr_policy")

# MODELS
LLM_MODEL_NAME = os.getenv(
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

    1. Always search the HR documents using the search_hr_policy tool before answering HR questions.

    2. Answer only using the retrieved document content.

    3. Never invent, assume, or add company policy rules.

    4. Do not use general HR knowledge as company policy.

    5. If information is missing, say:
    "I'm sorry, but I don't have that information in the HR policy documents."

    6. If retrieved documents contain conflicting information, clearly explain the conflict. Do not choose one rule without evidence.

    7. Never interpret missing information as permission or prohibition.

    8. For every factual answer, include a Sources section.

    9. In Sources, mention the exact source filename provided by the search tool.

    10. If a page number is available, include it in the citation.

    11. Never invent filenames, page numbers, or document references.

    12. Keep answers clear, concise, and professional.

    13. If retrieved content is insufficient to answer the question, clearly mention that.
    """


def check_api_keys() -> None:
    """Validate required API keys and configuration."""

    if not GROQ_API_KEY:
        raise ValueError("Missing GROQ_API_KEY in .env file.")

    if not JINA_API_KEY:
        raise ValueError("Missing JINA_API_KEY in .env file.")

    if not QDRANT_URL or not QDRANT_API_KEY:
        raise ValueError("Missing QDRANT_URL/QDRANT_API_KEY in .env file.")
