"""loader_activation.py: what Claude Code's real loader registers and loads (audit #9, 2026-12).

The event-stream parsing is tested everywhere; the real-loader checks run where the `claude`
CLI is installed (CI installs it in the loader-discovery job). They need no login and spend
nothing: the CLI's init event lists the registered skills before its first request, and that
request names a model id the API rejects.
"""

from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

import pytest

import loader_activation as la
import run_evals as rv


def _stream(*events: dict) -> str:
    return "\n".join(json.dumps(e) for e in events) + "\n"


def test_parse_events_reads_registration_and_skill_loads() -> None:
    out = la.parse_events(_stream(
        {"type": "system", "subtype": "init", "skills": [f"{la.PLUGIN}:alterlab-a", "debug"],
         "claude_code_version": "9.9.9"},
        {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Skill", "input": {"skill": f"{la.PLUGIN}:alterlab-a"}},
            {"type": "tool_use", "name": "Read", "input": {"file_path": "x"}}]}},
        {"type": "result", "result": "done"}))
    assert out["registered"] == [f"{la.PLUGIN}:alterlab-a", "debug"]
    assert la.ours(out["invoked"]) == ["alterlab-a"] and not out["auth_error"]
    assert out["cli_version"] == "9.9.9"


def test_parse_events_flags_a_missing_login() -> None:
    out = la.parse_events(_stream({"type": "result", "result": "Authentication error · not signed in"}))
    assert out["auth_error"] and out["registered"] is None


def test_other_plugins_skills_are_not_ours() -> None:
    assert la.ours(["debug", "other:thing", f"{la.PLUGIN}:alterlab-x"]) == ["alterlab-x"]


needs_cli = pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not installed")


@needs_cli
def test_real_loader_registers_a_profile() -> None:
    import activation_eval as ae

    rv.configure_confinement("auto")
    _, profiles = ae.load_and_validate()
    (result,) = la.discover(profiles, ["core-only"], rv.alterlab_model(), 180)
    assert result["ok"], result


@needs_cli
def test_real_loader_drops_a_broken_and_a_missing_skill() -> None:
    rv.configure_confinement("auto")
    skills = ["alterlab-deep-research", "alterlab-paper-writer", "alterlab-link-health"]
    with tempfile.TemporaryDirectory(prefix="alterlab-loader-") as tmp:
        ws = Path(tmp)
        plugin = la.build_plugin(ws, skills)
        md = plugin / "skills" / "alterlab-link-health" / "SKILL.md"
        md.write_text(md.read_text(encoding="utf-8").replace(
            "---\nname: alterlab-link-health", '---\nname: "alterlab-link-health\nbroken: [', 1),
            encoding="utf-8")
        (plugin / "skills" / "alterlab-paper-writer" / "SKILL.md").unlink()
        proc = rv._run_contained(la.cli_command(plugin, la.DISCOVER_PROMPT, la.DISCOVER_MODEL, str(ws)),
                                 str(ws), 180)
    assert sorted(la.ours(la.parse_events(proc.stdout)["registered"] or [])) == ["alterlab-deep-research"]
