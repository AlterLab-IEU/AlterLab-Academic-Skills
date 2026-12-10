"""The live canary: its case set resolves and its gate decides correctly (audit #2, 2026-12)."""

from __future__ import annotations

import json
from pathlib import Path

import canary_gate as cg
import run_evals

IDS = cg.canary_ids()


def _record(outcomes: dict[str, str], status: str = "passed") -> dict:
    return {"status": status, "model": "m", "cases": [
        {"skill": k.split(":")[0], "eval_id": k.split(":")[1], "skilled": {"outcome": v}}
        for k, v in outcomes.items()]}


def test_every_canary_case_exists_and_is_keyless() -> None:
    cases, _ = run_evals._behavioral_cases(None, None, None)
    selected, missing = run_evals.select_cases(cases, IDS)
    assert not missing and len(selected) == len(IDS) == 12
    assert len({c["skill_dir"].parent.name for c in selected}) == 12  # one domain each
    for c in selected:
        assert not c["eval"].get("requires"), c["eval"]["id"]


def test_qualified_and_plain_ids() -> None:
    cases = [{"skill": "alterlab-a", "eval": {"id": "1"}}, {"skill": "alterlab-b", "eval": {"id": "1"}}]
    sel, missing = run_evals.select_cases(cases, ["alterlab-b:1", "nope"])
    assert [c["skill"] for c in sel] == ["alterlab-b"] and missing == ["nope"]
    sel, _ = run_evals.select_cases(cases, ["1"])
    assert len(sel) == 2


def test_case_file_reads_ids_and_skips_comments(tmp_path: Path) -> None:
    f = tmp_path / "c.txt"
    f.write_text("# header\nalterlab-a:1  # why\n\nalterlab-b:2\n", encoding="utf-8")
    assert run_evals.read_case_file(f) == ["alterlab-a:1", "alterlab-b:2"]


def test_gate_passes_with_one_fail_and_fails_with_four() -> None:
    ok = {k: "PASS" for k in IDS}
    ok[IDS[0]] = "FAIL"
    assert cg.evaluate(_record(ok), IDS, 10, 0.75)["ok"]
    bad = dict(ok)
    for k in IDS[1:4]:
        bad[k] = "FAIL"
    result = cg.evaluate(_record(bad), IDS, 10, 0.75)
    assert not result["ok"] and "8 of 12 graded cases passed" in result["reasons"][0]


def test_gate_fails_when_too_few_cases_get_a_verdict() -> None:
    out = {k: "PASS" for k in IDS}
    for k in IDS[:3]:
        out[k] = "INFRA_ERROR"
    result = cg.evaluate(_record(out), IDS, 10, 0.75)
    assert not result["ok"] and "only 9 of 12" in result["reasons"][0]


def test_gate_refuses_a_record_that_is_not_the_canary(tmp_path: Path) -> None:
    rec = tmp_path / "behavioral-x.json"
    rec.write_text(json.dumps(_record({"alterlab-a:1": "PASS"})), encoding="utf-8")
    assert cg.main([str(rec)]) == 2


def test_gate_end_to_end_writes_markdown(tmp_path: Path) -> None:
    rec = tmp_path / "behavioral-x.json"
    rec.write_text(json.dumps(_record({k: "PASS" for k in IDS})), encoding="utf-8")
    md = tmp_path / "canary.md"
    assert cg.main([str(tmp_path), "--md-out", str(md)]) == 0
    assert md.read_text(encoding="utf-8").startswith("**Live canary: PASS**: 12 of 12")


def test_ci_runs_the_canary_and_the_release_gates_on_it() -> None:
    repo = Path(__file__).resolve().parent.parent
    tests_yml = (repo / ".github/workflows/pytest.yml").read_text(encoding="utf-8")
    release_yml = (repo / ".github/workflows/release.yml").read_text(encoding="utf-8")
    for text in (tests_yml, release_yml):
        assert "--case-file benchmarks/canary/cases.txt" in text
        assert "scripts/canary_gate.py canary-results" in text
    assert "cat canary.md" in release_yml  # the release notes say whether the canary ran
