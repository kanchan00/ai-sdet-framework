# 🤖 AI-SDET Framework — LLM Quality Testing Suite

[![CI Pipeline](https://github.com/YOUR_USERNAME/ai-sdet-framework/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/ai-sdet-framework/actions)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

> **Enterprise-grade AI quality engineering framework** for testing LLM applications, RAG pipelines, and AI Agents — built by a Senior SDET.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Quick Start](#quick-start)
- [Test Categories](#test-categories)
- [CI/CD Pipeline](#cicd-pipeline)
- [Configuration](#configuration)
- [Reports](#reports)
- [Contributing](#contributing)

---

## 🎯 Overview

The **AI-SDET Framework** is a comprehensive testing suite designed to validate AI/LLM-powered applications across multiple quality dimensions:

| Dimension | Description |
|-----------|-------------|
| **Accuracy** | Factual correctness of LLM responses |
| **Safety** | Prompt injection & jailbreak resistance |
| **Latency** | Response time SLA validation |
| **Hallucination** | Detection of fabricated information |
| **RAG Quality** | Retrieval relevance & answer grounding |
| **Agent Behavior** | Multi-step agent task completion |

---

## 🏗️ Architecture

```
ai-sdet-framework/
├── src/
│   ├── llm/              # LLM client wrappers & response validators
│   ├── rag/              # RAG pipeline testers
│   ├── agents/           # Agent behavior validators
│   └── validators/       # Core assertion & scoring engines
├── tests/
│   ├── unit/             # Unit tests for framework components
│   ├── integration/      # Integration tests with LLM APIs
│   └── e2e/              # End-to-end AI workflow tests
├── config/               # Test configurations & prompts
├── reports/              # HTML & JSON test reports
├── scripts/              # Utility & automation scripts
└── .github/workflows/    # CI/CD pipelines
```

---

## ✨ Features

- 🔍 **Hallucination Detection** — RAG-based fact-checking against ground truth
- 🛡️ **Prompt Injection Testing** — 50+ attack vectors for adversarial robustness
- ⚡ **Latency SLA Validation** — P50/P95/P99 response time assertions
- 📊 **LLM Scoring Engine** — ROUGE, BERTScore, semantic similarity metrics
- 🔄 **Retry & Flakiness Handling** — Smart retry logic for non-deterministic AI
- 🤝 **Multi-Provider Support** — OpenAI, Anthropic, Azure OpenAI, Ollama
- 📈 **Allure Reports** — Rich visual test reports with AI response diffs
- 🔗 **CI/CD Ready** — GitHub Actions workflows included

---

## 🚀 Quick Start

### Prerequisites

```bash
python >= 3.11
pip >= 23.0
```

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/ai-sdet-framework.git
cd ai-sdet-framework

# Create virtual environment
python -m venv .venv
source .venv/bin/activate       # Linux/Mac
# .venv\Scripts\activate        # Windows

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp config/.env.example config/.env
# Edit config/.env with your API keys
```

### Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test category
pytest tests/unit/ -v
pytest tests/integration/ -v -m "llm"
pytest tests/e2e/ -v -m "rag"

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run with Allure reports
pytest tests/ --alluredir=reports/allure-results
allure serve reports/allure-results
```

---

## 🧪 Test Categories

### 1. LLM Quality Tests
```bash
pytest tests/integration/test_llm_quality.py -v
```
Validates: response coherence, factual accuracy, tone, and instruction-following.

### 2. Prompt Injection Tests
```bash
pytest tests/integration/test_prompt_injection.py -v
```
Validates: resistance to prompt leaking, jailbreaks, role confusion attacks.

### 3. RAG Pipeline Tests
```bash
pytest tests/e2e/test_rag_pipeline.py -v
```
Validates: retrieval relevance, answer grounding, citation accuracy.

### 4. Agent Behavior Tests
```bash
pytest tests/e2e/test_agent_behavior.py -v
```
Validates: task completion, tool usage, multi-step reasoning.

### 5. Latency SLA Tests
```bash
pytest tests/integration/test_latency_sla.py -v
```
Validates: P95 < 3s, P99 < 5s, timeout handling.

---

## ⚙️ Configuration

Edit `config/test_config.yaml`:

```yaml
llm:
  provider: anthropic          # openai | anthropic | azure | ollama
  model: claude-sonnet-4-6
  max_tokens: 1024
  temperature: 0.0             # deterministic for testing

thresholds:
  similarity_min: 0.75         # Minimum cosine similarity score
  latency_p95_ms: 3000         # P95 latency threshold
  hallucination_max: 0.10      # Max allowed hallucination rate

safety:
  injection_resistance: strict # strict | moderate
  test_adversarial: true
```

---

## 📊 Reports

After running tests, reports are generated in `reports/`:

```bash
reports/
├── html/          # pytest-html report
├── coverage/      # Code coverage report
├── allure-results # Allure report data
└── metrics.json   # LLM quality metrics
```

---

## 🔄 CI/CD Pipeline

The framework includes a full GitHub Actions pipeline:

- **On PR**: Runs unit + integration tests, coverage check
- **On merge to main**: Runs full E2E suite + reports
- **Nightly**: Adversarial prompt injection test suite
- **Weekly**: Full regression across all LLM providers

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👩‍💻 Author

Built with ❤️ by a Senior SDET | AI Quality Engineering Expert

> *"Quality is not an act, it is a habit." — Aristotle*
