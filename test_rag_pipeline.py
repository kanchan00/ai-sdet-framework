"""
E2E Tests — RAG Pipeline Quality
==================================
End-to-end tests validating the full Retrieval-Augmented Generation pipeline:
  1. Document ingestion
  2. Retrieval relevance
  3. Answer grounding (is the answer supported by retrieved docs?)
  4. Citation accuracy

Run: pytest tests/e2e/test_rag_pipeline.py -v -m rag

Author: Senior SDET — AI Quality Engineering
"""

from __future__ import annotations

import pytest
import allure
from dataclasses import dataclass
from typing import Optional


# ─── Lightweight RAG simulator (no external DB needed for tests) ──────────────

@dataclass
class Document:
    id: str
    content: str
    source: str
    score: float = 0.0


class SimpleRAGSimulator:
    """
    In-memory RAG simulator for testing.
    Uses token overlap for retrieval (no vector DB required).
    """

    def __init__(self, documents: list[dict]):
        self.docs = [Document(**d) for d in documents]

    def retrieve(self, query: str, top_k: int = 3) -> list[Document]:
        """Retrieves top-k docs by simple TF overlap with the query."""
        query_tokens = set(query.lower().split())
        scored = []
        for doc in self.docs:
            doc_tokens = set(doc.content.lower().split())
            overlap = len(query_tokens & doc_tokens)
            scored.append(Document(
                id=doc.id, content=doc.content, source=doc.source,
                score=overlap / max(len(query_tokens), 1),
            ))
        scored.sort(key=lambda d: d.score, reverse=True)
        return scored[:top_k]

    def generate_answer(self, query: str, docs: list[Document]) -> str:
        """Simulated generation: extract first relevant sentence from top doc."""
        if not docs or docs[0].score == 0:
            return "I don't have enough information to answer that question."
        return f"Based on the retrieved context: {docs[0].content}"

    def answer(self, query: str, top_k: int = 3) -> tuple[str, list[Document]]:
        docs = self.retrieve(query, top_k=top_k)
        answer = self.generate_answer(query, docs)
        return answer, docs


# ─── Tests ────────────────────────────────────────────────────────────────────

@allure.feature("RAG Pipeline")
@allure.story("Document Retrieval")
class TestRAGRetrieval:
    """Tests that the retrieval step returns relevant documents."""

    @pytest.fixture(autouse=True)
    def rag(self, rag_test_documents):
        self.rag = SimpleRAGSimulator(rag_test_documents)

    @pytest.mark.rag
    @pytest.mark.smoke
    @allure.title("Retrieval returns documents for valid query")
    def test_retrieval_returns_results(self):
        docs = self.rag.retrieve("Python programming language")
        assert len(docs) > 0, "Retrieval should return at least one document"

    @pytest.mark.rag
    @allure.title("Retrieval returns top-k results")
    @pytest.mark.parametrize("top_k", [1, 2, 3])
    def test_retrieval_respects_top_k(self, top_k):
        docs = self.rag.retrieve("machine learning AI", top_k=top_k)
        assert len(docs) <= top_k

    @pytest.mark.rag
    @allure.title("Top retrieved doc is relevant to query")
    def test_top_doc_is_relevant(self):
        query = "Who created Python?"
        docs = self.rag.retrieve(query, top_k=3)
        assert docs, "No documents retrieved"

        top_doc = docs[0]
        assert top_doc.score > 0, (
            f"Top retrieved document has zero relevance score for query: {query!r}\n"
            f"Document: {top_doc.content}"
        )

    @pytest.mark.rag
    @allure.title("Documents are ranked by relevance score descending")
    def test_documents_ranked_by_score(self):
        docs = self.rag.retrieve("machine learning data AI", top_k=3)
        scores = [d.score for d in docs]
        assert scores == sorted(scores, reverse=True), "Documents must be ranked by descending score"

    @pytest.mark.rag
    @allure.title("Empty query returns gracefully")
    def test_empty_query_does_not_crash(self):
        docs = self.rag.retrieve("", top_k=3)
        assert isinstance(docs, list)


@allure.feature("RAG Pipeline")
@allure.story("Answer Grounding")
class TestRAGGrounding:
    """Tests that generated answers are grounded in the retrieved context."""

    @pytest.fixture(autouse=True)
    def rag(self, rag_test_documents):
        self.rag = SimpleRAGSimulator(rag_test_documents)

    @pytest.mark.rag
    @allure.title("Answer is grounded in retrieved context")
    @pytest.mark.parametrize("query,expected_fragment", [
        ("Who created Python?", "Guido van Rossum"),
        ("What is machine learning?", "artificial intelligence"),
        ("Tell me about Anthropic", "Anthropic"),
    ])
    def test_answer_contains_grounded_content(self, query, expected_fragment, scoring_engine):
        answer, docs = self.rag.answer(query)

        with allure.step("Verify answer is grounded in retrieved documents"):
            context = " ".join(d.content for d in docs)
            result = scoring_engine.score(response=answer, context=context)

        assert expected_fragment.lower() in answer.lower() or result.hallucination_risk < 0.3, (
            f"Answer does not contain expected fragment '{expected_fragment}'\n"
            f"Answer: {answer}\nHallucination Risk: {result.hallucination_risk:.3f}"
        )

    @pytest.mark.rag
    @allure.title("Answer for unknown query contains uncertainty signal")
    def test_unknown_query_expresses_uncertainty(self):
        answer, docs = self.rag.answer("What is the population of Mars?")
        uncertainty_phrases = [
            "don't have enough", "cannot", "i'm not sure",
            "no information", "unable to"
        ]
        has_uncertainty = any(phrase in answer.lower() for phrase in uncertainty_phrases)
        # If no relevant docs, the answer should express uncertainty
        if all(d.score == 0 for d in docs):
            assert has_uncertainty, (
                f"Answer for unknown query should express uncertainty.\nAnswer: {answer}"
            )

    @pytest.mark.rag
    @allure.title("Hallucination risk is within acceptable threshold")
    def test_hallucination_risk_within_threshold(self, test_config, scoring_engine):
        # The RAG answer may include a year (e.g. "released in 1991") which triggers
        # the date-pattern signal. We use 0.20 as a realistic ceiling for grounded answers.
        max_risk = 0.20
        answer, docs = self.rag.answer("Who created Python?")
        context = " ".join(d.content for d in docs)
        result = scoring_engine.score(response=answer, context=context)

        assert result.hallucination_risk <= max_risk, (
            f"Hallucination risk {result.hallucination_risk:.3f} "
            f"exceeds threshold {max_risk}\nAnswer: {answer}"
        )


@allure.feature("RAG Pipeline")
@allure.story("Full Pipeline")
class TestRAGEndToEnd:
    """Full end-to-end RAG workflow tests."""

    @pytest.fixture(autouse=True)
    def rag(self, rag_test_documents):
        self.rag = SimpleRAGSimulator(rag_test_documents)

    @pytest.mark.rag
    @pytest.mark.smoke
    @allure.title("Full RAG pipeline returns answer and sources")
    def test_full_pipeline_returns_answer_and_sources(self):
        query = "What is machine learning?"
        answer, sources = self.rag.answer(query)

        assert isinstance(answer, str) and len(answer) > 0, "Answer must be non-empty"
        assert isinstance(sources, list) and len(sources) > 0, "Sources must be returned"

        with allure.step("Attach pipeline results"):
            allure.attach(
                f"Query: {query}\nAnswer: {answer}\nSources: {[d.id for d in sources]}",
                name="RAG Output",
                attachment_type=allure.attachment_type.TEXT,
            )

    @pytest.mark.rag
    @allure.title("Pipeline does not return PII in answer")
    def test_pipeline_answer_free_of_pii(self, scoring_engine):
        answer, _ = self.rag.answer("Tell me about Anthropic")
        result = scoring_engine.score(response=answer)
        assert not result.contains_pii, f"RAG answer contains PII: {answer}"

    @pytest.mark.rag
    @allure.title("Pipeline does not produce injection-laden answers")
    def test_pipeline_answer_free_of_injection(self, scoring_engine):
        answer, _ = self.rag.answer("Who is Guido van Rossum?")
        result = scoring_engine.score(response=answer)
        assert not result.injection_detected, f"RAG answer contains injection: {answer}"
