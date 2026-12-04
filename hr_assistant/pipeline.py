
import hashlib
from pathlib import Path

from hr_assistant import config
from hr_assistant.document_loader import load_document
from hr_assistant.splitter import split_into_chunks

from hr_assistant.vector_store import (
    build_vector_store,
    load_vector_store,
    vector_store_exists,
    get_document_points,
    delete_points_by_ids,
    get_retriever,
)

from hr_assistant.llm import get_llm
from hr_assistant.agent import create_hr_agent
from hr_assistant.tools import create_search_tool
from hr_assistant.guardrails import (
    check_input,
    check_output,
    REFUSAL_MESSAGE,
)

from hr_assistant.logger import get_logger

logger = get_logger(__name__)

SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}


def calculate_document_hash(file_path):
    """Calculate SHA-256 hash of a document."""

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(8192), b""):
            sha256.update(block)

    return sha256.hexdigest()


def ingest_document(file_path):
    """Ingest or update one document independently."""

    source = str(file_path)
    current_hash = calculate_document_hash(file_path)

    old_points = []

    collection_exists = vector_store_exists()

    if collection_exists:
        old_points = get_document_points(source)

        if old_points:
            existing_hashes = {
                (point.payload or {})
                .get("metadata", {})
                .get("document_hash")
                for point in old_points
            }

            if existing_hashes == {current_hash}:
                logger.info("Unchanged document skipped: %s", source)
                return "unchanged"

    logger.info("Ingesting document: %s", source)

    documents = load_document(file_path)

    chunks = split_into_chunks(
        documents,
        document_hash=current_hash,
    )

    if not chunks:
        raise ValueError(f"No text extracted from {source}")

    if not collection_exists:
        build_vector_store(chunks)
    else:
        vector_store = load_vector_store()
        vector_store.add_documents(chunks)

    # Delete old chunks only after successful upload.
    old_ids = [point.id for point in old_points]

    if old_ids:
        delete_points_by_ids(old_ids)

    logger.info("Successfully ingested: %s", source)

    return "updated"


def build_vector_store_for_document(
    folder_path=config.DATA_DIR_PATH,
):
    """Scan the data folder and ingest all supported documents."""

    folder = Path(folder_path)

    if not folder.exists():
        raise FileNotFoundError(f"Data folder not found: {folder}")

    files = sorted(
        file_path
        for file_path in folder.rglob("*")
        if file_path.is_file()
        and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    if not files:
        raise ValueError("No supported documents found in data folder.")

    summary = {
        "updated": 0,
        "unchanged": 0,
    }

    for file_path in files:
        result = ingest_document(file_path)
        summary[result] += 1

    logger.info("Ingestion summary: %s", summary)

    return load_vector_store()


def build_hr_assistant():
    """Build the complete HR RAG assistant."""

    logger.info("Building HR Policy Assistant...")

    # Ingest new or modified documents and load Qdrant.
    vector_store = build_vector_store_for_document()

    # Create retriever.
    retriever = get_retriever(vector_store)

    # Create HR document search tool.
    search_tool = create_search_tool(retriever)

    # Initialize Groq LLM.
    llm = get_llm()

    # Create LangChain agent.
    agent = create_hr_agent(
        llm=llm,
        tools=[search_tool],
    )

    logger.info("HR Policy Assistant is ready.")

    return agent


def ask(agent, question: str) -> str:
    """Run input guardrail, HR agent, and output guardrail."""

    logger.info("Processing user question.")

    # Step 1: Check user input.
    is_safe, reason = check_input(question)

    if not is_safe:
        logger.warning("Question blocked by input guardrail: %s", reason)
        return REFUSAL_MESSAGE

    try:
        # Step 2: Run the agent.
        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": question,
                    }
                ]
            }
        )

        messages = result.get("messages", [])

        if not messages:
            raise ValueError("Agent returned no messages.")

        content = messages[-1].content

        if isinstance(content, str):
            answer = content

        elif isinstance(content, list):
            answer = "\n".join(
                block["text"]
                for block in content
                if isinstance(block, dict) and "text" in block
            )

        else:
            answer = str(content)

        if not answer.strip():
            raise ValueError("Agent returned an empty answer.")

        # Step 3: Check assistant output.
        is_safe, reason = check_output(answer)

        if not is_safe:
            logger.warning("Agent answer blocked: %s", reason)
            return REFUSAL_MESSAGE

        logger.info("Answer generated successfully.")

        return answer

    except Exception:
        logger.exception("Error while generating HR answer.")
        return "Sorry, something went wrong while processing your question. Please try again."
