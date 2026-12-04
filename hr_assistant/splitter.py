
"""Split documents into searchable chunks."""

from langchain_text_splitters import RecursiveCharacterTextSplitter

from hr_assistant import config
from hr_assistant.logger import get_logger

logger = get_logger(__name__)


def split_into_chunks(documents, document_hash=None):
    """Split documents and attach tracking metadata."""

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
    )

    chunks = text_splitter.split_documents(documents)

    for chunk in chunks:
        chunk.metadata["document_hash"] = document_hash

    logger.info("Created %d chunks", len(chunks))

    return chunks
