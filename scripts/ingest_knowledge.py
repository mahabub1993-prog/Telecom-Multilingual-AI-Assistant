import json
from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction


BASE_DIR = Path(__file__).resolve().parents[1]

KNOWLEDGE_FILE = BASE_DIR / "data" / "knowledge_base" / "telecom_faq.json"
CHROMA_DB_PATH = BASE_DIR / "data" / "chroma_db"

COLLECTION_NAME = "telecom_knowledge"


def load_knowledge_base():
    """Load and validate FAQ records from the JSON file."""

    if not KNOWLEDGE_FILE.exists():
        raise FileNotFoundError(
            f"Knowledge Base file not found: {KNOWLEDGE_FILE}"
        )

    with KNOWLEDGE_FILE.open("r", encoding="utf-8-sig") as file:
        records = json.load(file)

    if not isinstance(records, list) or not records:
        raise ValueError("Knowledge Base must contain a non-empty JSON list.")

    required_fields = ("id", "category", "question", "answer", "source")
    seen_ids = set()

    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"Record {index} must be a JSON object.")

        for field in required_fields:
            value = record.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"Record {index} has a missing or invalid '{field}'."
                )

        record_id = record["id"].strip()

        if record_id in seen_ids:
            raise ValueError(f"Duplicate FAQ ID found: {record_id}")

        seen_ids.add(record_id)

    return records


def ingest_knowledge():
    """Create embeddings and upsert FAQ documents into ChromaDB."""

    records = load_knowledge_base()

    CHROMA_DB_PATH.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))

    embedding_function = DefaultEmbeddingFunction()

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_function,
        metadata={"hnsw:space": "cosine"},
    )

    ids = []
    documents = []
    metadatas = []

    for record in records:
        question = record["question"].strip()
        answer = record["answer"].strip()

        ids.append(record["id"].strip())

        documents.append(
            f"Question: {question}\nAnswer: {answer}"
        )

        metadatas.append(
            {
                "category": record["category"].strip(),
                "question": question,
                "source": record["source"].strip(),
            }
        )

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
    )

    print("\nKnowledge Base ingestion completed successfully!")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Records processed: {len(records)}")
    print(f"Total records in collection: {collection.count()}")
    print(f"Storage location: {CHROMA_DB_PATH}")


if __name__ == "__main__":
    try:
        ingest_knowledge()
    except Exception as error:
        print(f"\nKnowledge Base ingestion failed: {error}")
        raise
