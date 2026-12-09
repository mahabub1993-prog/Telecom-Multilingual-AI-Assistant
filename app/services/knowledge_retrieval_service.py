from pathlib import Path
from typing import Any

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

from app.core.logging_config import logger


BASE_DIR = Path(__file__).resolve().parents[2]

CHROMA_DB_PATH = BASE_DIR / "data" / "chroma_db"

COLLECTION_NAME = "telecom_knowledge"

DEFAULT_TOP_K = 3
DEFAULT_MAX_DISTANCE = 0.65


class KnowledgeRetrievalService:
    """Retrieve relevant telecom FAQ documents from ChromaDB."""

    def __init__(
        self,
        top_k: int = DEFAULT_TOP_K,
        max_distance: float = DEFAULT_MAX_DISTANCE,
    ):
        if top_k < 1:
            raise ValueError("top_k must be at least 1.")

        if not 0.0 <= max_distance <= 2.0:
            raise ValueError(
                "max_distance must be between 0.0 and 2.0."
            )

        self.top_k = top_k
        self.max_distance = max_distance

        self._client = None
        self._collection = None

    def _get_collection(self):
        """Initialize ChromaDB lazily and reuse the collection."""

        if self._collection is not None:
            return self._collection

        if not CHROMA_DB_PATH.exists():
            logger.warning(
                "ChromaDB storage directory does not exist."
            )
            return None

        try:
            self._client = chromadb.PersistentClient(
                path=str(CHROMA_DB_PATH)
            )

            self._collection = self._client.get_collection(
                name=COLLECTION_NAME,
                embedding_function=DefaultEmbeddingFunction(),
            )

            return self._collection

        except Exception:
            logger.exception(
                "Could not initialize the telecom knowledge collection."
            )

            self._client = None
            self._collection = None

            return None

    def retrieve(
        self,
        question: str,
    ) -> list[dict[str, Any]]:
        """Return only FAQ documents within the relevance threshold."""

        if not isinstance(question, str) or not question.strip():
            raise ValueError(
                "Knowledge retrieval question cannot be empty."
            )

        collection = self._get_collection()

        if collection is None:
            return []

        try:
            total_records = collection.count()

            if total_records == 0:
                return []

            results = collection.query(
                query_texts=[question.strip()],
                n_results=min(self.top_k, total_records),
                include=[
                    "documents",
                    "metadatas",
                    "distances",
                ],
            )

            documents = results.get("documents") or [[]]
            metadatas = results.get("metadatas") or [[]]
            distances = results.get("distances") or [[]]
            ids = results.get("ids") or [[]]

            if not documents or not documents[0]:
                return []

            relevant_results = []

            for index, document in enumerate(documents[0]):
                if not isinstance(document, str):
                    continue

                distance = distances[0][index]
                metadata = metadatas[0][index] or {}
                record_id = ids[0][index]

                if distance is None:
                    continue

                distance = float(distance)

                if distance > self.max_distance:
                    continue

                relevant_results.append(
                    {
                        "id": record_id,
                        "question": metadata.get(
                            "question",
                            "",
                        ),
                        "category": metadata.get(
                            "category",
                            "general",
                        ),
                        "source": metadata.get(
                            "source",
                            "Unknown",
                        ),
                        "content": document,
                        "distance": round(distance, 4),
                    }
                )

            return relevant_results

        except Exception:
            logger.exception(
                "Telecom knowledge retrieval failed."
            )
            return []

    def format_context(
        self,
        results: list[dict[str, Any]],
    ) -> str:
        """Format retrieved FAQ documents for the LLM prompt."""

        if not results:
            return ""

        sections = []

        for index, item in enumerate(results, start=1):
            sections.append(
                "\n".join(
                    [
                        f"FAQ {index}",
                        f"Category: {item['category']}",
                        f"Question: {item['question']}",
                        f"Information: {item['content']}",
                        f"Source: {item['source']}",
                    ]
                )
            )

        return "\n\n".join(sections)


knowledge_retrieval_service = KnowledgeRetrievalService()
