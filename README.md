# Enterprise RAG Evaluation Harness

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

## Roadmap

- JSON Schema validation for fixture contracts
- per-domain and per-risk-segment gates
- adapter interfaces for live retrievers and model providers
- historical trend output for observability systems

MIT licensed. Built by [Mkrtych Oganyan](https://www.moganyan.com).
