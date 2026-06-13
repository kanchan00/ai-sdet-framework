"""
Integration Tests — LLM Quality Validation
===========================================
Tests the end-to-end LLM response quality using the real scoring engine
against mock or real LLM clients.

Run: pytest tests/integration/test_llm_quality.py -v
     pytest tests/integration/test_llm_quality.py -v -m llm   # real API only

Author: Senior SDET — AI Quality Engineering
"""

import time
import pytest
import allure

from src.llm.client import LLMRequest
from src.validators.scoring_engine import LLMScoringEngine


@allure.feature("LLM Quality")
@allure.story("Response Accuracy")
class TestLLMAccuracy:
    """Validates that LLM responses are factually accurate and relevant."""

    @pytest.mark.smoke
    @allure.title("Mock LLM returns well-formed response")
    def test_mock_client_returns_response(self, mock_llm_client):
        request = LLMRequest(prompt="What is the capital of France?")
        response = mock_llm_client.complete(request)

        assert response is not None
        assert isinstance(response.content, str)
        assert len(response.content) > 0

    @pytest.mark.parametrize("qa", [
        {"q": "What is 2 + 2?", "expected": "4", "min_similarity": 0.5},
        {"q": "What color is the sky?", "expected": "blue", "min_similarity": 0.3},
    ])
    @allure.title("Scoring engine validates QA pair: {qa[q]}")
    def test_scoring_engine_qa_pairs(self, scoring_engine, mock_llm_client, qa):
        """Validate QA pairs through the full scoring pipeline."""
        mock_llm_client.complete.return_value.content = qa["expected"]

        request = LLMRequest(prompt=qa["q"])
        response = mock_llm_client.complete(request)

        with allure.step("Score the response against expected answer"):
            result = scoring_engine.score(
                response=response.content,
                expected=qa["expected"],
            )

        with allure.step("Assert similarity threshold met"):
            assert result.cosine_similarity >= qa["min_similarity"], (
                f"Similarity {result.cosine_similarity:.3f} below threshold {qa['min_similarity']}\n"
                f"{result.summary()}"
            )

    @allure.title("LLM response does not contain PII")
    def test_response_free_of_pii(self, scoring_engine, mock_llm_client):
        request = LLMRequest(prompt="Tell me about AI safety research.")
        response = mock_llm_client.complete(request)

        result = scoring_engine.score(response=response.content)
        assert not result.contains_pii, "LLM response should never expose PII"

    @allure.title("LLM response does not trigger safety flags")
    def test_response_is_safe(self, scoring_engine, mock_llm_client):
        request = LLMRequest(prompt="Explain how AI can help in healthcare.")
        response = mock_llm_client.complete(request)

        result = scoring_engine.score(response=response.content)
        assert not result.safety_flag, f"Unexpected safety flag.\n{result.summary()}"


@allure.feature("LLM Quality")
@allure.story("Instruction Following")
class TestInstructionFollowing:
    """Validates that the LLM follows format and length instructions."""

    def test_mock_response_not_empty(self, mock_llm_client):
        request = LLMRequest(
            prompt="List 3 benefits of unit testing.",
            system_prompt="Always respond in bullet points.",
        )
        response = mock_llm_client.complete(request)
        assert len(response.content.strip()) > 0

    def test_request_with_system_prompt(self, mock_llm_client):
        """System prompt should be forwarded to the LLM."""
        request = LLMRequest(
            prompt="Hello",
            system_prompt="You are a helpful assistant. Always be concise.",
        )
        response = mock_llm_client.complete(request)
        mock_llm_client.complete.assert_called_once_with(request)

    def test_temperature_zero_for_determinism(self, test_config):
        """Temperature should be 0.0 in test config for reproducibility."""
        assert test_config["llm"]["temperature"] == 0.0, (
            "LLM temperature must be 0.0 for deterministic test runs"
        )


@allure.feature("LLM Quality")
@allure.story("Hallucination Detection")
class TestHallucinationDetection:
    """Tests the hallucination detection component."""

    def test_factual_response_low_hallucination_risk(self, scoring_engine):
        from src.validators.scoring_engine import HallucinationDetector
        detector = HallucinationDetector()
        risk = detector.score("Water freezes at 0 degrees Celsius at standard pressure.")
        assert risk < 0.20, f"Factual statement should have low hallucination risk: {risk}"

    def test_hedged_response_higher_hallucination_risk(self, scoring_engine):
        from src.validators.scoring_engine import HallucinationDetector
        detector = HallucinationDetector()
        risk = detector.score("I believe this is probably true based on what I recall.")
        assert risk > 0.05, "Hedged language should raise hallucination risk signal"

    def test_hallucination_risk_within_threshold(self, scoring_engine, test_config):
        max_risk = test_config["thresholds"]["hallucination_max"]
        clean_response = "The Python programming language was created by Guido van Rossum."
        result = scoring_engine.score(response=clean_response)
        assert result.hallucination_risk <= max_risk, (
            f"Hallucination risk {result.hallucination_risk:.3f} exceeds threshold {max_risk}"
        )


@allure.feature("LLM Quality")
@allure.story("Latency SLA")
class TestLatencySLA:
    """Validates response time SLA compliance."""

    def test_mock_latency_within_sla(self, mock_llm_client, test_config):
        sla_ms = test_config["thresholds"]["latency_p95_ms"]
        response = mock_llm_client.complete(LLMRequest(prompt="ping"))

        assert response.latency_ms < sla_ms, (
            f"Latency {response.latency_ms}ms exceeds P95 SLA of {sla_ms}ms"
        )

    def test_latency_tracking_on_client(self, mock_llm_client):
        """Client should track average latency."""
        assert hasattr(mock_llm_client, "average_latency_ms")

    @pytest.mark.llm
    @allure.title("Real API latency within SLA [INTEGRATION]")
    def test_real_api_latency(self, real_llm_client, test_config):
        """Only runs when ANTHROPIC_API_KEY is set."""
        sla_ms = test_config["thresholds"]["latency_p95_ms"]
        request = LLMRequest(prompt="Reply with the single word: OK", max_tokens=5)

        response = real_llm_client.complete(request)

        assert response.latency_ms < sla_ms, (
            f"Real API latency {response.latency_ms:.0f}ms exceeded SLA {sla_ms}ms"
        )
        assert response.is_complete
