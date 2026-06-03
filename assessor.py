#!/usr/bin/env python3
"""
genai-guardrails-assessor
=========================
A pre-deployment decision gate for GenAI / LLM use cases. Each guardrail is
mapped to OWASP LLM Top 10, NIST AI RMF and ISO 42001. The tool evaluates a
use case's answers and returns a clear APPROVE / APPROVE-WITH-ACTIONS / BLOCK
decision, naming exactly which mandatory gate failed.

The point: emerging tech is adopted *safely* rather than blocked outright —
but a failed mandatory control blocks deployment until it is fixed.

Usage
-----
    python assessor.py
    python assessor.py --gates guardrails.yaml --usecase sample_usecase.yaml

No external services. No client data.
"""

import argparse
import sys

try:
    import yaml
except ImportError:
    sys.exit("Missing dependency: PyYAML. Run `pip install -r requirements.txt`.")

PASS_VALUES = {"yes"}
PARTIAL_VALUES = {"partial"}


def _norm(answer):
    """YAML parses bare yes/no as booleans; normalise everything to a string."""
    if isinstance(answer, bool):
        return "yes" if answer else "no"
    return str(answer).lower()


def evaluate(gates, answers):
    failed_mandatory, partial, advisory = [], [], []
    for g in gates:
        ans = _norm(answers.get(g["id"], "no"))
        if ans in PASS_VALUES:
            continue
        entry = (g["id"], g["question"], g.get("frameworks", []), ans)
        if g.get("mandatory"):
            if ans in PARTIAL_VALUES:
                partial.append(entry)   # mandatory but only partial -> needs action
            else:
                failed_mandatory.append(entry)
        else:
            advisory.append(entry)

    if failed_mandatory:
        decision = "BLOCK"
    elif partial:
        decision = "APPROVE-WITH-ACTIONS"
    else:
        decision = "APPROVE"
    return decision, failed_mandatory, partial, advisory


def show(label, items):
    if not items:
        return
    print(f"\n {label}")
    for gid, q, fw, ans in items:
        print(f"  [{gid}] ({ans}) {q}")
        print(f"        frameworks: {', '.join(fw)}")


def main():
    ap = argparse.ArgumentParser(description="GenAI pre-deployment guardrail gate.")
    ap.add_argument("--gates", default="guardrails.yaml")
    ap.add_argument("--usecase", default="sample_usecase.yaml")
    args = ap.parse_args()

    with open(args.gates, encoding="utf-8") as f:
        gates = yaml.safe_load(f)["gates"]
    with open(args.usecase, encoding="utf-8") as f:
        uc = yaml.safe_load(f)
    answers = uc.get("answers", {})
    name = uc.get("usecase", {}).get("name", "(unnamed)")

    decision, failed, partial, advisory = evaluate(gates, answers)

    print("=" * 60)
    print(f" genai-guardrails-assessor")
    print(f" Use case : {name}")
    print(f" DECISION : {decision}")
    print("=" * 60)
    show("BLOCKING — mandatory gate failed:", failed)
    show("ACTION REQUIRED — mandatory gate only partial:", partial)
    show("ADVISORY — recommended, not blocking:", advisory)
    print()

    # Non-zero exit on BLOCK so this can gate a CI/CD pipeline.
    sys.exit(2 if decision == "BLOCK" else 0)


if __name__ == "__main__":
    main()
