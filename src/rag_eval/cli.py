from __future__ import annotations

import argparse
import json
from pathlib import Path

from .evaluator import evaluate_suite


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate an enterprise RAG fixture")
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    result = evaluate_suite(json.loads(args.fixture.read_text(encoding="utf-8")))
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        args.output.write_text(f"{rendered}\n", encoding="utf-8")
    print(rendered)
    raise SystemExit(0 if result["release"] == "PASS" else 1)


if __name__ == "__main__":
    main()
