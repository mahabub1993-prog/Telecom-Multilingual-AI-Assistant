import argparse
from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction


BASE_DIR = Path(__file__).resolve().parents[1]
CHROMA_DB_PATH = BASE_DIR / "data" / "chroma_db"
COLLECTION_NAME = "telecom_knowledge"


def search_knowledge(question: str, top_k: int = 3):
    if not question.strip():
        raise ValueError("Search question cannot be empty.")

    if not CHROMA_DB_PATH.exists():
        raise FileNotFoundError("ChromaDB storage does not exist.")

    client = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))

    collection = client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=DefaultEmbeddingFunction(),
    )

    total_records = collection.count()

    if total_records == 0:
        print("Knowledge Base is empty.")
        return

    results = collection.query(
        query_texts=[question],
        n_results=min(top_k, total_records),
        include=["documents", "metadatas", "distances"],
    )

    print("\nSemantic Search Results")
    print("=" * 60)
    print(f"Question: {question}")
    print(f"Knowledge Base records: {total_records}")

    for index, document in enumerate(results["documents"][0], start=1):
        metadata = results["metadatas"][0][index - 1]
        distance = results["distances"][0][index - 1]
        record_id = results["ids"][0][index - 1]

        print(f"\nResult {index}")
        print("-" * 60)
        print(f"ID: {record_id}")
        print(f"Category: {metadata['category']}")
        print(f"Question: {metadata['question']}")
        print(f"Document: {document}")
        print(f"Source: {metadata['source']}")
        print(f"Cosine distance: {distance:.4f}")

    print("\nSearch completed successfully!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Search the Telecom AI Knowledge Base."
    )

    parser.add_argument(
        "--question",
        required=True,
        help="Question to search in the Knowledge Base.",
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=3,
        help="Number of results to retrieve (default: 3).",
    )

    args = parser.parse_args()

    if args.top_k < 1:
        parser.error("--top-k must be at least 1.")

    try:
        search_knowledge(args.question, args.top_k)
    except Exception as error:
        print(f"\nKnowledge Base search failed: {error}")
        raise
