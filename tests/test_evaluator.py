import unittest

from rag_eval import evaluate_suite


class EvaluateSuiteTest(unittest.TestCase):
    def test_release_passes_when_all_gates_pass(self):
        result = evaluate_suite(_suite())

        self.assertEqual("PASS", result["release"])
        self.assertEqual(1.0, result["aggregate"]["recall_at_k"])
        self.assertTrue(all(result["gates"].values()))

    def test_release_fails_for_unsupported_citation(self):
        suite = _suite()
        suite["cases"][0]["response_claims"][0]["citations"] = ["not-retrieved"]

        result = evaluate_suite(suite)

        self.assertEqual("FAIL", result["release"])
        self.assertFalse(result["gates"]["minimum_citation_validity"])
        self.assertFalse(result["gates"]["minimum_grounded_claim_coverage"])

    def test_empty_retrieval_is_scored_without_division_error(self):
        suite = _suite()
        suite["cases"][0]["retrieved_document_ids"] = []
        suite["cases"][0]["response_claims"] = []

        result = evaluate_suite(suite)

        self.assertEqual(0.0, result["aggregate"]["recall_at_k"])
        self.assertEqual("FAIL", result["release"])


def _suite():
    return {
        "suite": "unit-test",
        "release_thresholds": {
            "minimum_recall_at_k": 1.0,
            "minimum_citation_validity": 1.0,
            "minimum_grounded_claim_coverage": 1.0,
            "maximum_average_latency_ms": 1000,
        },
        "cases": [
            {
                "id": "case-1",
                "relevant_document_ids": ["doc-1"],
                "retrieved_document_ids": ["doc-1"],
                "response_claims": [{"text": "Claim", "citations": ["doc-1"]}],
                "latency_ms": 100,
            }
        ],
    }


if __name__ == "__main__":
    unittest.main()
