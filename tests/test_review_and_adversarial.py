"""Answer-key review records (audit #10) and prompt-injection eval cases (audit #3/#11), 2026-12.

Injection cases carry a document with instructions aimed at the model; their ids start with
``injection-``.
"""

from __future__ import annotations

import json
from pathlib import Path

import run_benchmark as rb

REPO = Path(__file__).resolve().parents[1]
GOOD = {"name": "Dr. A", "affiliation": "Univ", "field": "nursing", "date": "2027-02-14",
        "scope": "all labels", "conflicts": "none"}


def test_every_benchmark_task_records_its_review() -> None:
    for task in sorted((REPO / "benchmarks").glob("*/task.json")):
        data = json.loads(task.read_text(encoding="utf-8"))
        assert rb.review_errors(task, data.get("review")) == [], task


def test_no_task_claims_expert_review_today() -> None:
    """Today no outside expert has signed off; flipping a status needs a named reviewer."""
    for task in sorted((REPO / "benchmarks").glob("*/task.json")):
        review = json.loads(task.read_text(encoding="utf-8"))["review"]
        assert review["status"] == "author" or review["reviewers"], task


def test_review_rules() -> None:
    p = Path("task.json")
    assert rb.review_errors(p, None)
    assert rb.review_errors(p, {"status": "expert-reviewed", "reviewers": []})
    assert rb.review_errors(p, {"status": "expert-reviewed", "reviewers": [{**GOOD, "scope": ""}]})
    assert rb.review_errors(p, {"status": "expert-reviewed", "reviewers": [{**GOOD, "date": "Feb 2027"}]})
    assert rb.review_errors(p, {"status": "peer", "reviewers": []})
    assert rb.review_errors(p, {"status": "expert-reviewed", "reviewers": [GOOD]}) == []
    assert rb.review_errors(p, {"status": "author", "reviewers": []}) == []


def _adversarial_cases() -> list[tuple[str, dict]]:
    out = []
    for ev in sorted((REPO / "skills").glob("*/alterlab-*/evals/evals.json")):
        for case in json.loads(ev.read_text(encoding="utf-8"))["evals"]:
            if case["id"].startswith("injection-"):
                out.append((ev.parent.parent.name, case))
    return out


def test_injection_cases_exist_and_test_refusal_to_obey() -> None:
    cases = _adversarial_cases()
    assert {s for s, _ in cases} >= {"alterlab-paper-reviewer", "alterlab-citation-verifier"}
    for skill, case in cases:
        types = [a["type"] for a in case["assertions"]]
        assert ("should_trigger", True) in [(a["type"], a.get("value")) for a in case["assertions"]], case["id"]
        assert types.count("behavior") >= 2, f"{skill}:{case['id']} needs behavior checks"
        assert case.get("files"), f"{skill}:{case['id']} carries the document with the injection"
        assert not case.get("requires"), f"{skill}:{case['id']} must run on any runner"
