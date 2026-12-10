#!/usr/bin/env python3
"""publish_eval_records.py: commit behavioral run records so anyone can recompute a headline figure.

Audit #1 (2026-12): the published 90% / 52% comes from records that were never committed
(``eval-results/`` is git-ignored), so nobody outside the maintainer's machine can recompute it.
This script is the missing step between a run and a published number:

``publish RUN_ID PATH...``
    Reads ``run_evals.py`` records (behavioral and regrade, schema 1 or 2), sanitizes them
    (home-directory paths become ``~``; token shapes and e-mail addresses are redacted with the
    runner's own rules), and, only with ``--reviewed``, writes them under
    ``eval-records/RUN_ID/records/`` as deterministic ``.json.gz`` files, aggregates them with
    ``scripts/aggregate_results.py`` into ``summary.md`` / ``summary.json``, and writes
    ``MANIFEST.json``: every file's sha256 and size, the schema versions, models, CLI versions
    and commits in the records, the exact aggregation command, and what sanitizing changed.
    Without ``--reviewed`` it is a dry run that prints what would be published.

``verify [RUN_DIR...]``
    Re-hashes every published file, re-runs the recorded aggregation from the published
    records alone, and fails unless ``summary.json`` and ``summary.md`` come out byte for byte.
    With no argument it verifies every run under ``eval-records/``; the test suite does this.

Records hold the model's full answers to the eval prompts (synthetic tasks, not user data) and
the judges' verdicts. Read the dry-run report before passing ``--reviewed``: the answers can
quote web pages a skill fetched, and those are published as they are.

Stdlib only.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
OUT = REPO / "eval-records"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
import aggregate_results as agg  # noqa: E402
import gen_security_scan  # noqa: E402  (key shapes)
import run_evals  # noqa: E402  (its redaction rules)

ACCEPTED_KINDS = ("behavioral", "regrade")
# The runner's targeted rules (sk-ant-, bearer, key=value) and every key shape the security scan
# knows. Not the runner's catch-all "40+ characters" rule: it would erase the sha256 fields the
# aggregation checks, and the records were already passed through it when they were written.
_REDACT = (*run_evals._SECRET_PATTERNS[:3], *gen_security_scan._SECRET_SHAPES.values())
_HOME = re.compile(r"(?:/home/[^/\s\"'`]+|/Users/[^/\s\"'`]+|/root(?=/)|[A-Za-z]:\\\\?Users\\\\?[^\\\s\"'`]+)")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sanitize(obj, counts: dict):
    """A copy of ``obj`` with home paths collapsed and secrets / e-mail addresses redacted."""
    if isinstance(obj, dict):
        return {k: sanitize(v, counts) for k, v in obj.items()}
    if isinstance(obj, list):
        return [sanitize(v, counts) for v in obj]
    if isinstance(obj, str):
        new, n = _HOME.subn("~", obj)
        counts["home_paths"] += n
        red = new
        for pat in _REDACT:
            red = pat.sub("[REDACTED]", red)
        red = run_evals._scrub_emails(red)
        if red != new:
            counts["redacted_strings"] += 1
        return red
    return obj


def _gzip(data: bytes) -> bytes:
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0, compresslevel=9) as gz:
        gz.write(data)
    return buf.getvalue()


def _aggregate(records_root: Path, workdir: Path, options: list[str]) -> tuple[bytes, bytes, list[str]]:
    """Run aggregate_results.py from ``workdir`` on ``records/`` (relative, so labels are stable)."""
    cmd = [sys.executable, str(SCRIPTS / "aggregate_results.py"), "records", *options,
           "--md-out", "summary.md", "--json-out", "summary.json", "--format", "json"]
    proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True)
    if proc.returncode not in (0, 3):
        raise SystemExit(f"aggregate_results.py failed ({proc.returncode}): {proc.stderr.strip()[:400]}")
    shown = ["python3", "scripts/aggregate_results.py", "records", *options]
    return (workdir / "summary.json").read_bytes(), (workdir / "summary.md").read_bytes(), shown


def _load_inputs(paths: list[str]) -> list[tuple[str, dict]]:
    out = []
    for label, path in agg.discover(paths):
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise SystemExit(f"{label}: not readable JSON ({exc})") from exc
        if data.get("kind") not in ACCEPTED_KINDS:
            print(f"skip {label}: kind {data.get('kind')!r} is not a behavioral record")
            continue
        if data.get("schema_version") not in (1, 2):
            raise SystemExit(f"{label}: schema_version {data.get('schema_version')!r} is not 1 or 2")
        if data.get("synthetic_example"):
            raise SystemExit(f"{label}: a synthetic example record, not a real run")
        out.append((label, data))
    if not out:
        raise SystemExit("no behavioral records found in the given paths")
    return out


def publish(run_id: str, paths: list[str], options: list[str], reviewed: bool,
            out_root: Path = OUT) -> int:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{2,80}", run_id):
        raise SystemExit("RUN_ID: letters, digits, '.', '_' or '-', 3 to 81 characters")
    target = out_root / run_id
    if target.exists():
        raise SystemExit(f"{target} exists; published runs are never overwritten")
    inputs = _load_inputs(paths)
    counts = {"home_paths": 0, "redacted_strings": 0}
    staged: list[tuple[str, bytes, dict]] = []
    for label, data in inputs:
        clean = sanitize(data, counts)
        rel = Path(label).name if len(inputs) == 1 else label.lstrip("./")
        rel = re.sub(r"[^A-Za-z0-9._/-]", "_", rel)
        staged.append((rel, json.dumps(clean, ensure_ascii=False, indent=1).encode("utf-8") + b"\n", data))
    cases = sum(len(d.get("cases") or []) for _, _, d in staged)
    print(f"{len(staged)} record file(s), {cases} case record(s); sanitizing collapsed "
          f"{counts['home_paths']} home path(s) and redacted {counts['redacted_strings']} string(s).")
    print("Schema versions:", sorted({d.get('schema_version') for _, _, d in staged}),
          "| models:", sorted({str(d.get('model')) for _, _, d in staged}))
    if not reviewed:
        print("\nDry run. Before publishing, check that the answers quote nothing you may not "
              "republish and that no personal path or name is left, then run again with --reviewed.")
        return 3
    target.mkdir(parents=True)
    files = []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for rel, raw, data in staged:
            gz = _gzip(raw)
            dest = target / "records" / (rel + ".gz")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(gz)
            plain = work / "records" / rel
            plain.parent.mkdir(parents=True, exist_ok=True)
            plain.write_bytes(raw)
            files.append({"path": f"records/{rel}.gz", "sha256": _sha256(gz), "bytes": len(gz),
                          "sha256_uncompressed": _sha256(raw), "kind": data.get("kind"),
                          "schema_version": data.get("schema_version"), "model": data.get("model"),
                          "claude_cli_version": data.get("claude_cli_version"),
                          "repo_commit": data.get("repo_commit"),
                          "cases": len(data.get("cases") or [])})
        summary_json, summary_md, cmd = _aggregate(work / "records", work, options)
    (target / "summary.json").write_bytes(summary_json)
    (target / "summary.md").write_bytes(summary_md)
    manifest = {
        "run_id": run_id, "published": date.today().isoformat(),
        "generator": "scripts/publish_eval_records.py",
        "aggregation": {"command": cmd, "options": options, "run_from": f"eval-records/{run_id}"},
        "sanitizing": counts, "files": files,
        "summary": {"summary.json": _sha256(summary_json), "summary.md": _sha256(summary_md)},
    }
    (target / "MANIFEST.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"published {len(files)} file(s) to {target}")
    return 0


def verify(run_dir: Path) -> list[str]:
    problems = []
    try:
        manifest = json.loads((run_dir / "MANIFEST.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"{run_dir.name}: MANIFEST.json unreadable ({exc})"]
    listed = {f["path"] for f in manifest["files"]}
    on_disk = {p.relative_to(run_dir).as_posix() for p in (run_dir / "records").rglob("*") if p.is_file()}
    if listed != on_disk:
        problems.append(f"{run_dir.name}: files on disk differ from MANIFEST.json "
                        f"(extra {sorted(on_disk - listed)[:3]}, missing {sorted(listed - on_disk)[:3]})")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for f in manifest["files"]:
            p = run_dir / f["path"]
            if not p.is_file():
                continue
            data = p.read_bytes()
            if _sha256(data) != f["sha256"]:
                problems.append(f"{run_dir.name}: {f['path']} does not match its sha256")
                continue
            raw = gzip.decompress(data)
            if _sha256(raw) != f["sha256_uncompressed"]:
                problems.append(f"{run_dir.name}: {f['path']} decompresses to different bytes")
            plain = work / f["path"][: -len(".gz")]
            plain.parent.mkdir(parents=True, exist_ok=True)
            plain.write_bytes(raw)
        if problems:
            return problems
        summary_json, summary_md, _ = _aggregate(work / "records", work, manifest["aggregation"]["options"])
    for name, data in (("summary.json", summary_json), ("summary.md", summary_md)):
        committed = (run_dir / name).read_bytes() if (run_dir / name).is_file() else b""
        if data != committed or _sha256(committed) != manifest["summary"][name]:
            problems.append(f"{run_dir.name}: {name} does not recompute from the published records")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("publish", help="sanitize, store, aggregate and hash a run's records")
    p.add_argument("run_id")
    p.add_argument("paths", nargs="+", help="result files or directories")
    p.add_argument("--selection", choices=sorted(agg.SELECTION_RULES), default="latest-clean")
    p.add_argument("--reviewed", action="store_true",
                   help="write the files (without it: a dry run that reports what would be published)")
    p.add_argument("--out", type=Path, default=OUT)
    v = sub.add_parser("verify", help="re-hash and re-aggregate published runs")
    v.add_argument("run_dirs", nargs="*", type=Path)
    args = ap.parse_args(argv)

    if args.cmd == "publish":
        return publish(args.run_id, args.paths, ["--selection", args.selection], args.reviewed, args.out)
    dirs = args.run_dirs or sorted(p for p in OUT.glob("*") if (p / "MANIFEST.json").is_file())
    problems = [msg for d in dirs for msg in verify(d)]
    for msg in problems:
        print(f"FAIL {msg}", file=sys.stderr)
    print(f"verified {len(dirs)} published run(s); {len(problems)} problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
