#!/usr/bin/env python3
"""canary_gate.py: pass or fail the live canary from its behavioral record (audit #2, 2026-12).

Ordinary CI never calls a model, so a change could pass every check and still break what a skill
does with a live model. The canary is a fixed set of twelve eval cases
(``benchmarks/canary/cases.txt``) run live with ``run_evals.py --behavioral --runs 1
--case-file ...``. This script reads that run's record and decides:

* the record must be a canary run (its selected cases are exactly the canary set);
* at least ``--min-graded`` cases must have a verdict (PASS or FAIL) on the skilled arm;
  infrastructure errors, refusals and inconclusive judges count against this;
* at least ``--min-pass`` of the graded cases must PASS on the skilled arm.

One run per case on a stochastic model means a FAIL is expected now and then: the full suite
passed 90% of graded cases (schema 1, see docs/behavioral-results.md), so all twelve passing
would happen only about 28% of the time. The defaults (10 graded, 75% passing) fail a run that
loses four or more of twelve; at a true 90% pass rate that happens by chance in about 3% of
runs. They are provisional until the first canary runs on the current schema set a baseline.

    python3 scripts/canary_gate.py eval-results/                 # newest behavioral record
    python3 scripts/canary_gate.py eval-results/behavioral-X.json --md-out canary.md

Exit 0 pass, 1 fail, 2 no usable canary record. Stdlib only.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CASES = REPO / "benchmarks" / "canary" / "cases.txt"
GRADED = ("PASS", "FAIL")


def canary_ids(path: Path = CASES) -> list[str]:
    ids = [line.split("#", 1)[0].strip() for line in path.read_text(encoding="utf-8").splitlines()]
    return sorted(i for i in ids if i)


def newest_record(path: Path) -> Path | None:
    if path.is_file():
        return path
    files = sorted(path.glob("behavioral-*.json"), key=lambda p: p.stat().st_mtime)
    return files[-1] if files else None


def evaluate(record: dict, ids: list[str], min_graded: int, min_pass: float) -> dict:
    cases = record.get("cases") or []
    got = sorted(f"{c.get('skill')}:{c.get('eval_id')}" for c in cases)
    outcomes = {f"{c.get('skill')}:{c.get('eval_id')}": (c.get("skilled") or {}).get("outcome")
                for c in cases}
    graded = [k for k, o in outcomes.items() if o in GRADED]
    passed = [k for k in graded if outcomes[k] == "PASS"]
    reasons = []
    if got != ids:
        reasons.append(f"not a canary run: {len(got)} case(s) recorded, expected the {len(ids)} "
                       "in benchmarks/canary/cases.txt")
    if record.get("status") == "blocked":
        reasons.append("the run was blocked: " + "; ".join(record.get("status_reasons") or []))
    if len(graded) < min_graded:
        reasons.append(f"only {len(graded)} of {len(ids)} cases got a verdict (need {min_graded})")
    rate = len(passed) / len(graded) if graded else 0.0
    if graded and rate < min_pass:
        reasons.append(f"{len(passed)} of {len(graded)} graded cases passed ({rate:.0%}; "
                       f"need {min_pass:.0%})")
    return {"ok": not reasons, "reasons": reasons, "graded": len(graded), "passed": len(passed),
            "total": len(ids), "outcomes": outcomes, "model": record.get("model"),
            "cli_version": record.get("claude_cli_version"), "cost_usd": (record.get("usage") or {}).get("cost_usd")}


def render(result: dict, source: str) -> str:
    verdict = "PASS" if result["ok"] else "FAIL"
    lines = [f"**Live canary: {verdict}**: {result['passed']} of {result['graded']} graded cases "
             f"passed ({result['total']} in the set, one run each; model {result['model'] or '?'}).",
             ""]
    lines += [f"- {r}" for r in result["reasons"]]
    lines += ["", "| Case | Skilled arm |", "|---|---|"]
    lines += [f"| `{k}` | {v or 'missing'} |" for k, v in sorted(result["outcomes"].items())]
    lines += ["", f"Record: `{source}`."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", type=Path, help="a behavioral-*.json record, or a directory of them")
    ap.add_argument("--min-graded", type=int, default=10)
    ap.add_argument("--min-pass", type=float, default=0.75)
    ap.add_argument("--md-out", type=Path, help="also write the Markdown summary here")
    args = ap.parse_args(argv)

    rec_path = newest_record(args.path)
    if rec_path is None:
        print(f"no behavioral-*.json record under {args.path}", file=sys.stderr)
        return 2
    try:
        record = json.loads(rec_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot read {rec_path}: {exc}", file=sys.stderr)
        return 2
    result = evaluate(record, canary_ids(), args.min_graded, args.min_pass)
    text = render(result, rec_path.name)
    sys.stdout.write(text)
    if args.md_out:
        args.md_out.write_text(text, encoding="utf-8")
    if any(r.startswith("not a canary run") for r in result["reasons"]):
        return 2
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
