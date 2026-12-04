
"""Search HR documents and preserve source metadata."""

from langchain.tools import tool

from hr_assistant.logger import get_logger

logger = get_logger(__name__)


def create_search_tool(retriever):
    """Create a source-aware HR document search tool."""

    @tool
    def search_hr_policy(question: str) -> str:
        """Search HR policy documents for relevant company rules and procedures."""

        logger.info("HR policy search query: %s", question)

        matching_chunks = retriever.invoke(question)

        logger.info("Retrieved %d matching chunks", len(matching_chunks))

        if not matching_chunks:
            return "NO_RELEVANT_INFORMATION_FOUND"

        results = []

        for index, chunk in enumerate(matching_chunks, start=1):
            metadata = chunk.metadata

            source = metadata.get("source", "Unknown source")
            page = metadata.get("page")

            citation = f"Source: {source}"

            if page is not None:
                citation += f" | Page: {page + 1}"

            results.append(
                f"[Document {index}]\n"
                f"{citation}\n"
                f"Content:\n{chunk.page_content}"
            )

        return "\n\n".join(results)

    return search_hr_policy
