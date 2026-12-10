"""Published eval records recompute their own summary (audit #1, 2026-12).

Uses the synthetic example records in docs/examples/eval-records/, with the synthetic flag
removed so the publisher accepts them. No model or network is involved.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import pytest

import publish_eval_records as per

REPO = Path(__file__).resolve().parents[1]
EXAMPLE = REPO / "docs/examples/eval-records/round-3/behavioral-20261003T090000Z.json"


@pytest.fixture()
def records(tmp_path: Path) -> Path:
    data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    data.pop("synthetic_example", None)
    data["note"] = "ran in /home/alice/work and /Users/bob/x; contact alice@university.edu"
    src = tmp_path / "in" / "behavioral-20261003T090000Z.json"
    src.parent.mkdir()
    src.write_text(json.dumps(data), encoding="utf-8")
    return src.parent


def test_dry_run_writes_nothing(records: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    assert per.publish("run-a", [str(records)], ["--selection", "latest-clean"], False, out) == 3
    assert not out.exists()


def test_publish_then_verify(records: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    assert per.publish("run-a", [str(records)], ["--selection", "latest-clean"], True, out) == 0
    run = out / "run-a"
    manifest = json.loads((run / "MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["files"][0]["schema_version"] == 2 and manifest["sanitizing"]["home_paths"] == 2
    published = json.loads(gzip.decompress((run / manifest["files"][0]["path"]).read_bytes()))
    assert "/home/alice" not in published["note"] and "alice@university.edu" not in published["note"]
    assert (run / "summary.md").read_text(encoding="utf-8").strip()
    assert per.verify(run) == []


def test_tampering_is_caught(records: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    per.publish("run-a", [str(records)], ["--selection", "latest-clean"], True, out)
    run = out / "run-a"
    summary = run / "summary.json"
    summary.write_text(summary.read_text(encoding="utf-8").replace("PASS", "FAIL", 1), encoding="utf-8")
    assert any("summary.json" in p for p in per.verify(run))


def test_a_published_run_is_never_overwritten(records: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    per.publish("run-a", [str(records)], ["--selection", "latest-clean"], True, out)
    with pytest.raises(SystemExit, match="never overwritten"):
        per.publish("run-a", [str(records)], ["--selection", "latest-clean"], True, out)


def test_synthetic_examples_are_refused() -> None:
    with pytest.raises(SystemExit, match="synthetic"):
        per.publish("run-x", [str(EXAMPLE)], ["--selection", "latest-clean"], False)


def test_every_committed_run_verifies() -> None:
    runs = sorted(p for p in per.OUT.glob("*") if (p / "MANIFEST.json").is_file())
    assert [m for r in runs for m in per.verify(r)] == []
