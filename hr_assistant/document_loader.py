
"""Load TXT, PDF and DOCX documents."""

from pathlib import Path

from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
    Docx2txtLoader,
)

from hr_assistant.logger import get_logger

logger = get_logger(__name__)


def load_document(file_path):
    """Load a supported document into LangChain Documents."""

    path = Path(file_path)
    extension = path.suffix.lower()

    logger.info("Loading document: %s", path)

    if extension == ".txt":
        loader = TextLoader(str(path), encoding="utf-8")

    elif extension == ".pdf":
        loader = PyPDFLoader(str(path))

    elif extension == ".docx":
        loader = Docx2txtLoader(str(path))

    else:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )

    documents = loader.load()

    # Keep a consistent source identifier for every page/chunk.
    source = str(path)

    for document in documents:
        document.metadata["source"] = source

    logger.info(
        "Loaded %d document page(s) from %s",
        len(documents),
        path,
    )

    return documents
