#!/usr/bin/env python3
"""loader_activation.py: install skills into Claude Code for real and record what its loader does.

``activation_eval.py`` asks a model to pick a skill from ``name: description`` lines: a proxy
for the selection step, not Claude Code's own loader (audit #9, 2026-12). This harness uses the
real host. For each installed profile of ``benchmarks/activation/cases.json`` it renders the
profile's skills with ``build_bundles.install()`` into a throwaway plugin, starts the ``claude``
CLI on it with ``--plugin-dir`` (user settings, user skills and installed plugins kept out),
and reads the CLI's own event stream:

``--discover``
    Installation and discovery. The CLI's ``init`` event lists every skill it registered,
    before any model call; discovery passes a model id the API does not know, so the one
    request it makes fails and nothing is spent, signed in or not. A skill whose frontmatter
    the loader rejects, a duplicate name, or a missing folder shows up as missing. CI runs it.

``--activate``
    Activation. Each case's request goes to the model with the profile installed and only the
    ``Skill`` tool allowed; the skill the model loads through the real ``Skill`` tool (or none)
    is classified with ``activation_eval.classify``. Needs a signed-in CLI and spends one call
    (at most two turns) per case and run.

    uv run --frozen python scripts/loader_activation.py --discover
    uv run --frozen python scripts/loader_activation.py --activate --runs 3

Results go to ``eval-results/loader-*.json``. Exit 0 when every check passed, 1 when a skill
was not registered or a case was not correct/acceptable, 2 when nothing could run (no CLI, or
not signed in for ``--activate``).
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import activation_eval as ae  # noqa: E402
import build_bundles as bb  # noqa: E402
import run_evals as rv  # noqa: E402

PLUGIN = "alterlab-loadtest"
DISCOVER_PROMPT = "Reply with the single word OK."
# Discovery runs the CLI with a model id the API does not know: the init event (the registered
# skills) is printed before the first request, and the request then fails as an unknown model,
# so a signed-in CLI spends nothing either.
DISCOVER_MODEL = "alterlab-discovery-only"
AUTH_MARKERS = ("not signed in", "Authentication error", "Invalid API key", "Please run /login")
OK_OUTCOMES = {ae.CORRECT, ae.ACCEPTABLE, ae.CORRECT_UNAVAILABLE}


def build_plugin(workspace: Path, skills: list[str]) -> Path:
    """A plugin folder holding ``skills`` rendered exactly as ``install.sh`` renders them."""
    plugin = workspace / "plugin"
    (plugin / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text(json.dumps(
        {"name": PLUGIN, "version": "0.0.0", "description": "AlterLab loader test (temporary)"}),
        encoding="utf-8")
    index = bb.skill_index()
    bb.install([index[s] for s in skills], plugin / "skills", with_dependencies=False,
               log=lambda *_: None)
    return plugin


def cli_command(plugin: Path, prompt: str, model: str, workspace: str) -> list[str]:
    cmd = ["claude", "--model", model, "--setting-sources", "project", "--strict-mcp-config",
           "--no-session-persistence", "--plugin-dir", str(plugin), "--output-format",
           "stream-json", "--verbose", "--max-turns", "2", "--allowedTools", "Skill", "-p", prompt]
    conf = rv._confinement()
    if conf["mode"] == "namespace":
        cmd = [*rv._namespace_prefix(conf["hidden"], workspace), *cmd]
    return cmd


def parse_events(stdout: str) -> dict:
    """Registered skills (from ``init``), skills loaded through the Skill tool, auth state."""
    registered: list[str] | None = None
    invoked: list[str] = []
    texts: list[str] = []
    version = None
    for line in stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            registered = list(ev.get("skills") or [])
            version = ev.get("claude_code_version")
        elif ev.get("type") == "assistant":
            for c in (ev.get("message") or {}).get("content") or []:
                if c.get("type") == "tool_use" and c.get("name") == "Skill":
                    inp = c.get("input") or {}
                    name = inp.get("skill") or inp.get("command") or inp.get("name")
                    if isinstance(name, str):
                        invoked.append(name.lstrip("/"))
                elif c.get("type") == "text":
                    texts.append(c.get("text") or "")
        elif ev.get("type") == "result":
            texts.append(str(ev.get("result") or ""))
    joined = " ".join(texts)
    return {"registered": registered, "invoked": invoked, "cli_version": version,
            "auth_error": any(m in joined for m in AUTH_MARKERS)}


def ours(names: list[str]) -> list[str]:
    """Our skills among registered or invoked names (``alterlab-loadtest:alterlab-x`` -> ``alterlab-x``)."""
    prefix = f"{PLUGIN}:"
    return [n[len(prefix):] if n.startswith(prefix) else n for n in names
            if n.startswith(prefix) or n.startswith("alterlab-")]


def run_cli(skills: list[str], prompt: str, model: str, timeout: int) -> dict:
    with tempfile.TemporaryDirectory(prefix="alterlab-loader-") as tmp:
        ws = Path(tmp)
        plugin = build_plugin(ws, skills)
        rv._CASE_ENV["allow"] = frozenset()  # no credential reaches the CLI's tools
        try:
            proc = rv._run_contained(cli_command(plugin, prompt, model, str(ws)), str(ws), timeout)
        except Exception as exc:  # noqa: BLE001 — a failed call is a recorded outcome
            return {"error": f"{type(exc).__name__}: {exc}", "registered": None, "invoked": [],
                    "auth_error": False, "cli_version": None}
        finally:
            rv._CASE_ENV["allow"] = None
    out = parse_events(proc.stdout)
    out["exit_code"] = proc.returncode
    if out["registered"] is None:
        out["error"] = rv._redact((proc.stderr or proc.stdout or "no output").strip())[:300]
    return out


def discover(profiles: dict[str, dict], names: list[str], model: str, timeout: int) -> list[dict]:
    results = []
    for pname in names:
        expected = profiles[pname]["skills"]
        call = run_cli(expected, DISCOVER_PROMPT, DISCOVER_MODEL, timeout)
        got = sorted(set(ours(call["registered"] or [])))
        missing, extra = sorted(set(expected) - set(got)), sorted(set(got) - set(expected))
        ok = call["registered"] is not None and not missing and not extra
        results.append({"profile": pname, "expected": len(expected), "registered": len(got),
                        "missing": missing, "extra": extra, "ok": ok,
                        "cli_version": call.get("cli_version"), "error": call.get("error")})
        print(f"{'ok  ' if ok else 'FAIL'} {pname}: {len(got)}/{len(expected)} registered"
              + (f"; missing {missing[:5]}" if missing else "") + (f"; extra {extra[:5]}" if extra else "")
              + (f"; {call['error']}" if call.get("error") else ""))
    return results


def activate(data: dict, profiles: dict[str, dict], model: str, timeout: int, runs: int,
             ids: list[str] | None) -> tuple[list[dict], bool]:
    results, auth_failed = [], False
    for case in data["cases"]:
        if ids and case["id"] not in ids:
            continue
        skills = profiles[case["installed_profile"]]["skills"]
        votes: list[str | None] = []
        calls = []
        for _ in range(runs):
            call = run_cli(skills, case["prompt"], model, timeout)
            calls.append({k: call.get(k) for k in ("invoked", "exit_code", "error", "auth_error")})
            if call.get("auth_error"):
                auth_failed = True
                votes.append(None)
                continue
            picked = ours(call["invoked"])
            votes.append(picked[0] if picked else (ae.NONE if call["registered"] is not None else None))
        choice, tie, counts = ae.majority(case, votes)
        outcome = ae.classify(case, choice)
        results.append({"case_id": case["id"], "kind": case["kind"], "language": case["language"],
                        "profile": case["installed_profile"], "expected": case["expected"],
                        "choice": choice, "tie": tie, "votes": counts, "outcome": outcome,
                        "calls": calls})
        print(f"{outcome:30} {case['id']} -> {choice}")
        if auth_failed:
            break
    return results, auth_failed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--discover", action="store_true", help="installation + discovery (no login needed)")
    mode.add_argument("--activate", action="store_true", help="activation through the real Skill tool")
    ap.add_argument("--profile", action="append", help="(discover) only these installed profiles")
    ap.add_argument("--case", action="append", help="(activate) only these case ids")
    ap.add_argument("--runs", type=int, default=1, help="(activate) votes per case; use an odd number")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--isolation", choices=["auto", "namespace", "none"], default="auto")
    ap.add_argument("--results-dir", default=str(rv.REPO / "eval-results"))
    args = ap.parse_args(argv)

    if not ae._cli_available():
        print("BLOCKED: the `claude` CLI is not on PATH.", file=sys.stderr)
        return 2
    rv.configure_confinement(args.isolation)
    data, profiles = ae.load_and_validate()
    model = rv.alterlab_model()
    meta = {"kind": "loader-discover" if args.discover else "loader-activate", "model": model,
            "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "repo_commit": rv._quiet(["git", "rev-parse", "HEAD"], rv.REPO),
            "isolation": rv._confinement()["mode"]}
    if args.discover:
        names = args.profile or sorted(profiles)
        results = discover(profiles, names, model, args.timeout)
        status = 0 if all(r["ok"] for r in results) else 1
        if all(r.get("error") and not r["registered"] for r in results):
            status = 2
        payload = {**meta, "results": results}
    else:
        results, auth_failed = activate(data, profiles, model, args.timeout, max(1, args.runs), args.case)
        if auth_failed:
            print("BLOCKED: the claude CLI is not signed in; activation needs a login.", file=sys.stderr)
            status = 2
        else:
            status = 0 if all(r["outcome"] in OK_OUTCOMES for r in results) else 1
        payload = {**meta, "runs": args.runs, "summary": dict(Counter(r["outcome"] for r in results)),
                   "results": results}
    if args.results_dir:
        out_dir = Path(args.results_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        path = out_dir / f"{meta['kind']}-{stamp}.json"
        path.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"results: {path}")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
