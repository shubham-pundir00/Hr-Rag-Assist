
from qdrant_client import QdrantClient
from hr_assistant import config

client = QdrantClient(
    url=config.QDRANT_URL,
    api_key=config.QDRANT_API_KEY,
)

try:
    points, _ = client.scroll(
        collection_name=config.QDRANT_COLLECTION_NAME,
        limit=3,
        with_payload=True,
        with_vectors=False,
    )

    print("Total sample points:", len(points))

    for point in points:
        payload = point.payload or {}

        print("\nPoint ID:", point.id)
        print("Payload keys:", list(payload.keys()))

        metadata = payload.get("metadata", {})

        print("Metadata:", metadata)
        print("Top-level source:", payload.get("source"))
        print("Top-level document_hash:", payload.get("document_hash"))

finally:
    client.close()
