from __future__ import annotations

from dataclasses import dataclass
from statistics import mean
from typing import Any


@dataclass(frozen=True)
class CaseScore:
    case_id: str
    precision_at_k: float
    recall_at_k: float
    reciprocal_rank: float
    citation_validity: float
    grounded_claim_coverage: float
    latency_ms: int


def evaluate_suite(suite: dict[str, Any]) -> dict[str, Any]:
    """Score a fixture and return an auditable release decision."""
    cases = [_evaluate_case(case) for case in suite["cases"]]
    aggregate = {
        "precision_at_k": mean(case.precision_at_k for case in cases),
        "recall_at_k": mean(case.recall_at_k for case in cases),
        "mean_reciprocal_rank": mean(case.reciprocal_rank for case in cases),
        "citation_validity": mean(case.citation_validity for case in cases),
        "grounded_claim_coverage": mean(
            case.grounded_claim_coverage for case in cases
        ),
        "average_latency_ms": mean(case.latency_ms for case in cases),
    }
    thresholds = suite["release_thresholds"]
    gates = {
        "minimum_recall_at_k": aggregate["recall_at_k"]
        >= thresholds["minimum_recall_at_k"],
        "minimum_citation_validity": aggregate["citation_validity"]
        >= thresholds["minimum_citation_validity"],
        "minimum_grounded_claim_coverage": aggregate["grounded_claim_coverage"]
        >= thresholds["minimum_grounded_claim_coverage"],
        "maximum_average_latency_ms": aggregate["average_latency_ms"]
        <= thresholds["maximum_average_latency_ms"],
    }
    return {
        "suite": suite["suite"],
        "release": "PASS" if all(gates.values()) else "FAIL",
        "aggregate": aggregate,
        "gates": gates,
        "cases": [case.__dict__ for case in cases],
    }


def _evaluate_case(case: dict[str, Any]) -> CaseScore:
    retrieved = case["retrieved_document_ids"]
    relevant = set(case["relevant_document_ids"])
    retrieved_relevant = [document_id for document_id in retrieved if document_id in relevant]
    claims = case["response_claims"]
    valid_claims = [
        claim
        for claim in claims
        if claim["citations"]
        and set(claim["citations"]).issubset(set(retrieved))
    ]
    first_relevant_rank = next(
        (rank for rank, document_id in enumerate(retrieved, start=1) if document_id in relevant),
        None,
    )

    return CaseScore(
        case_id=case["id"],
        precision_at_k=_ratio(len(retrieved_relevant), len(retrieved)),
        recall_at_k=_ratio(len(set(retrieved_relevant)), len(relevant)),
        reciprocal_rank=0.0 if first_relevant_rank is None else 1 / first_relevant_rank,
        citation_validity=_ratio(
            sum(
                1
                for claim in claims
                for citation in claim["citations"]
                if citation in retrieved
            ),
            sum(len(claim["citations"]) for claim in claims),
        ),
        grounded_claim_coverage=_ratio(len(valid_claims), len(claims)),
        latency_ms=case["latency_ms"],
    )


def _ratio(numerator: int, denominator: int) -> float:
    return 0.0 if denominator == 0 else numerator / denominator
