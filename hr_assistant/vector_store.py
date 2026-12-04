
"""Qdrant Cloud vector store operations."""

from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue,
    PointIdsList,
)

from hr_assistant import config
from hr_assistant.embeddings import get_embeddings_model
from hr_assistant.logger import get_logger

logger = get_logger(__name__)


def build_vector_store(chunks):
    """Create a new Qdrant collection from document chunks."""

    logger.info("Uploading %d chunks to Qdrant...", len(chunks))

    return QdrantVectorStore.from_documents(
        chunks,
        embedding=get_embeddings_model(),
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
        collection_name=config.QDRANT_COLLECTION_NAME,
    )


def load_vector_store():
    """Connect to an existing Qdrant collection."""

    logger.info("Connecting to Qdrant collection...")

    return QdrantVectorStore.from_existing_collection(
        embedding=get_embeddings_model(),
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
        collection_name=config.QDRANT_COLLECTION_NAME,
    )


def vector_store_exists():
    """Check whether the collection exists."""

    client = QdrantClient(
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
    )

    try:
        return client.collection_exists(
            config.QDRANT_COLLECTION_NAME
        )
    finally:
        client.close()


def get_document_points(source):
    """Fetch all chunks belonging to one source document."""

    client = QdrantClient(
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
    )

    try:
        points = []
        offset = None

        source_filter = Filter(
            must=[
                FieldCondition(
                    key="metadata.source",
                    match=MatchValue(value=source),
                )
            ]
        )

        while True:
            batch, offset = client.scroll(
                collection_name=config.QDRANT_COLLECTION_NAME,
                scroll_filter=source_filter,
                limit=100,
                offset=offset,
                with_payload=True,
                with_vectors=False,
            )

            points.extend(batch)

            if offset is None:
                break

        return points

    finally:
        client.close()


def delete_points_by_ids(point_ids):
    """Delete specific old document chunks."""

    if not point_ids:
        return

    client = QdrantClient(
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
    )

    try:
        client.delete(
            collection_name=config.QDRANT_COLLECTION_NAME,
            points_selector=PointIdsList(points=point_ids),
            wait=True,
        )

        logger.info("Deleted %d old chunks.", len(point_ids))

    finally:
        client.close()


def get_retriever(vector_store, k=config.TOP_K_RESULTS):
    """Create a retriever for searching relevant chunks."""

    logger.info("Creating retriever with top_k=%d", k)

    return vector_store.as_retriever(
        search_kwargs={"k": k}
    )
