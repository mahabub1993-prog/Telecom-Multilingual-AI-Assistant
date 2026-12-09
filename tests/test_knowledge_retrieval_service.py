import pytest
from unittest.mock import MagicMock

from app.services.knowledge_retrieval_service import (
    KnowledgeRetrievalService,
)


@pytest.fixture
def service():
    return KnowledgeRetrievalService(
        top_k=3,
        max_distance=0.65,
    )


@pytest.fixture
def mock_collection():
    collection = MagicMock()
    collection.count.return_value = 2

    collection.query.return_value = {
        "ids": [["FAQ001", "FAQ002"]],
        "documents": [[
            "Restart your device and check network settings.",
            "Check whether mobile data is enabled.",
        ]],
        "metadatas": [[
            {
                "question": "Why is my internet slow?",
                "category": "internet",
                "source": "Demo Telecom Support FAQ",
            },
            {
                "question": "How do I enable mobile data?",
                "category": "mobile_data",
                "source": "Demo Telecom Support FAQ",
            },
        ]],
        "distances": [[0.25, 0.45]],
    }

    return collection


def test_service_initialization():
    service = KnowledgeRetrievalService(
        top_k=3,
        max_distance=0.65,
    )

    assert service.top_k == 3
    assert service.max_distance == 0.65


def test_invalid_top_k():
    with pytest.raises(ValueError):
        KnowledgeRetrievalService(top_k=0)


def test_invalid_max_distance():
    with pytest.raises(ValueError):
        KnowledgeRetrievalService(max_distance=2.5)


def test_retrieve_rejects_empty_question(service):
    with pytest.raises(ValueError):
        service.retrieve("")


def test_retrieve_rejects_whitespace_question(service):
    with pytest.raises(ValueError):
        service.retrieve("   ")


def test_retrieve_returns_relevant_documents(service, mock_collection):
    service._collection = mock_collection

    results = service.retrieve("My internet is slow")

    assert len(results) == 2
    assert results[0]["id"] == "FAQ001"
    assert results[0]["category"] == "internet"
    assert results[0]["distance"] == 0.25
    assert results[1]["id"] == "FAQ002"


def test_retrieve_filters_irrelevant_documents(service, mock_collection):
    mock_collection.query.return_value["distances"] = [[0.25, 0.85]]
    service._collection = mock_collection

    results = service.retrieve("My internet is slow")

    assert len(results) == 1
    assert results[0]["id"] == "FAQ001"


def test_retrieve_returns_empty_when_collection_is_empty(service, mock_collection):
    mock_collection.count.return_value = 0
    service._collection = mock_collection

    results = service.retrieve("My internet is slow")

    assert results == []
    mock_collection.query.assert_not_called()


def test_retrieve_returns_empty_when_collection_unavailable(service, monkeypatch):
    monkeypatch.setattr(service, "_get_collection", lambda: None)

    results = service.retrieve("My internet is slow")

    assert results == []


def test_retrieve_limits_top_k_to_collection_size(service, mock_collection):
    mock_collection.count.return_value = 2
    service._collection = mock_collection

    service.retrieve("My internet is slow")

    mock_collection.query.assert_called_once_with(
        query_texts=["My internet is slow"],
        n_results=2,
        include=["documents", "metadatas", "distances"],
    )


def test_format_context_returns_formatted_faqs(service):
    results = [{
        "id": "FAQ001",
        "question": "Why is my internet slow?",
        "category": "internet",
        "source": "Demo Telecom Support FAQ",
        "content": "Restart your device.",
        "distance": 0.25,
    }]

    context = service.format_context(results)

    assert "FAQ 1" in context
    assert "Category: internet" in context
    assert "Question: Why is my internet slow?" in context
    assert "Information: Restart your device." in context
    assert "Source: Demo Telecom Support FAQ" in context


def test_format_context_returns_empty_string(service):
    assert service.format_context([]) == ""
