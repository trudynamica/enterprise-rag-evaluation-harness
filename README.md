# Enterprise RAG Evaluation Harness

[![CI](https://github.com/trudynamica/enterprise-rag-evaluation-harness/actions/workflows/ci.yml/badge.svg)](https://github.com/trudynamica/enterprise-rag-evaluation-harness/actions/workflows/ci.yml)
[![CodeQL](https://github.com/trudynamica/enterprise-rag-evaluation-harness/actions/workflows/codeql.yml/badge.svg)](https://github.com/trudynamica/enterprise-rag-evaluation-harness/actions/workflows/codeql.yml)
[![Release](https://img.shields.io/github/v/release/trudynamica/enterprise-rag-evaluation-harness)](https://github.com/trudynamica/enterprise-rag-evaluation-harness/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A small, deterministic release-gate harness for retrieval-augmented generation
systems. It makes quality decisions inspectable before model or prompt changes
reach production.

## What it evaluates

- precision and recall at the configured retrieval depth;
- mean reciprocal rank for the first relevant document;
- whether citations refer to retrieved evidence;
- whether every response claim has valid grounding;
- average end-to-end latency against a release threshold;
- a machine-readable `PASS` or `FAIL` decision for CI.

The included fixture uses synthetic financial-reporting policies. It contains
no client, employer, personal, or regulated data.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
rag-eval fixtures/release-candidate.json
```

The process exits with code `0` when every release gate passes and `1` when any
gate fails, making it suitable for CI and deployment controls.

Expected output for the included release candidate:

```json
{
  "aggregate": {
    "average_latency_ms": 680,
    "citation_validity": 1.0,
    "grounded_claim_coverage": 1.0,
    "mean_reciprocal_rank": 1.0,
    "precision_at_k": 0.5833333333333333,
    "recall_at_k": 1.0
  },
  "gates": {
    "maximum_average_latency_ms": true,
    "minimum_citation_validity": true,
    "minimum_grounded_claim_coverage": true,
    "minimum_recall_at_k": true
  },
  "release": "PASS",
  "suite": "synthetic-financial-reporting-rag"
}
```

To inspect the test and release-gate path together:

```bash
python -m unittest discover -s tests -v
rag-eval fixtures/release-candidate.json
```

## Fixture contract

Each case declares known-relevant documents, the observed retrieval order,
response claims with their citations, and measured latency. Thresholds live at
suite level so teams can version quality policy with the application.

```json
{
  "id": "source-precedence",
  "relevant_document_ids": ["source-map-9"],
  "retrieved_document_ids": ["source-map-9", "runbook-3"],
  "response_claims": [
    {"text": "The validated ledger extract is authoritative.", "citations": ["source-map-9"]}
  ],
  "latency_ms": 720
}
```

## Why this exists

Enterprise RAG failures are rarely solved by a single aggregate score. Release
owners need to distinguish retrieval misses, unsupported claims, invalid
citations, and latency regressions. This harness keeps those decisions typed,
repeatable, and visible in source control.

## Engineering controls

- deterministic, provider-independent evaluation with no external API key;
- non-zero process exit for CI enforcement;
- focused tests for passing suites, grounding failures, and threshold failures;
- CodeQL analysis and automated dependency update checks;
- synthetic fixtures safe for public inspection and extension.

## Roadmap

- JSON Schema validation for fixture contracts
- per-domain and per-risk-segment gates
- adapter interfaces for live retrievers and model providers
- historical trend output for observability systems

MIT licensed. Built by [Mkrtych Oganyan](https://www.moganyan.com).
