"""The shared frontmatter reader (scripts/skill_frontmatter.py) agrees with a real YAML parser.

Audit finding #7 (2026-12): seven hand-written readers disagreed with YAML and with each other,
and ``skills.json`` shipped seven ``compatibility`` values with literal ``\\"`` escapes. Every
script now reads frontmatter through ``skill_frontmatter``; these tests pin that reader to
PyYAML on every frontmatter file in the repository, and pin its refusals.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

import skill_frontmatter as sf

REPO = Path(__file__).resolve().parent.parent


def _frontmatter_files() -> list[Path]:
    files = set(REPO.glob("skills/*/alterlab-*/SKILL.md"))
    files |= set(REPO.glob("skills/**/agents/*.md"))
    files |= set(REPO.glob("plugins/**/agents/*.md"))
    files |= set(REPO.glob("benchmarks/**/SKILL.md"))
    files |= set(REPO.glob("template/**/SKILL.md"))
    return sorted(f for f in files if f.read_text(encoding="utf-8").startswith("---"))


FILES = _frontmatter_files()


def _norm(x):
    if x is None:
        return ""
    if isinstance(x, dict):
        return {k: _norm(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_norm(v) for v in x]
    return x


def test_corpus_is_found() -> None:
    assert len(FILES) >= 270


@pytest.mark.parametrize("path", FILES, ids=lambda p: str(p.relative_to(REPO)))
def test_reader_matches_pyyaml(path: Path) -> None:
    """Same values as PyYAML's BaseLoader (every scalar a string, no type coercion)."""
    text = path.read_text(encoding="utf-8")
    raw, _ = sf.split(text)
    assert raw is not None
    reference = yaml.load("\n".join(raw), Loader=yaml.BaseLoader) or {}  # noqa: S506 (BaseLoader builds no objects)
    mine, _ = sf.load(text)
    assert _norm(mine) == _norm(reference)


@pytest.mark.parametrize("path", FILES, ids=lambda p: str(p.relative_to(REPO)))
def test_frontmatter_is_strict_yaml(path: Path) -> None:
    """Claude Code and the skills-ref validator parse frontmatter with a real YAML parser."""
    raw, _ = sf.split(path.read_text(encoding="utf-8"))
    assert isinstance(yaml.safe_load("\n".join(raw)), dict)


def test_catalog_has_no_yaml_escapes_left() -> None:
    """The seven skills whose compatibility used \\" now ship the decoded text."""
    catalog = json.loads((REPO / "skills.json").read_text(encoding="utf-8"))
    leaked = [s["name"] for s in catalog["skills"]
              for v in s.values() if isinstance(v, str) and '\\"' in v]
    assert not leaked


def test_double_quoted_escapes() -> None:
    text = '---\na: "x \\"q\\" \\\\ \\u00e7 \\x41 \\t|"\n---\nbody'
    data, body = sf.load(text)
    assert data == {"a": 'x "q" \\ ç A \t|'}
    assert body == "body"


def test_single_quoted_and_comments() -> None:
    data, _ = sf.load("---\n# c\na: 'it''s'  # trailing\nb: plain value # note\nc:\n---\n")
    assert data == {"a": "it's", "b": "plain value", "c": None}


def test_nested_mapping_and_list_of_mappings() -> None:
    text = ("---\nname: x\nmetadata:\n  version: \"1.10\"\n  people:\n    - name: A\n      org: B\n"
            "    - C\n  tags:\n  - one\n---\n")
    data, _ = sf.load(text)
    assert data == {"name": "x", "metadata": {"version": "1.10",
                                              "people": [{"name": "A", "org": "B"}, "C"],
                                              "tags": ["one"]}}
    flat = sf.flatten(data)
    assert flat["metadata.version"] == "1.10"  # never coerced to a float
    assert flat["metadata.people"] == ""
    assert "metadata.org" not in flat and "metadata.name" not in flat  # deeper keys stay nested


def test_no_frontmatter_and_unclosed() -> None:
    assert sf.load("no fence\n") == ({}, "no fence\n")
    assert sf.load("---\na: b\n") == ({}, "---\na: b\n")


@pytest.mark.parametrize("block, reason", [
    ("a: b: c", "': '"),
    ("a: ends with:", "':'"),
    ("a: |\n  text", "block scalar"),
    ("a: >-\n  text", "block scalar"),
    ("a: [x, y]", "flow collection"),
    ("a: {x: 1}", "flow collection"),
    ("a: &anchor x", "anchor"),
    ("a: *alias", "anchor"),
    ("a: !tag x", "anchor"),
    ("a: first line\n  second line", "continuation"),
    ('a: "open', "not closed"),
    ("a: 'open", "not closed"),
    ('a: "x" y', "after the closing quote"),
    ('a: "\\q"', "unknown escape"),
    ("a: x\na: y", "duplicate key"),
    ("a:\n\tb: c", "tab"),
    ("a: x\n   b: y", "continuation"),
    ("a:\n  b: c\n d: e", "indentation"),
    ("just text", "expected 'key: value'"),
])
def test_refuses_unsupported_or_invalid(block: str, reason: str) -> None:
    with pytest.raises(sf.FrontmatterError, match=reason):
        sf.load(f"---\n{block}\n---\n")


@pytest.mark.parametrize("block", ["a: b: c", 'a: "x" y', "a: x\n   b: y"])
def test_refusals_are_also_yaml_errors(block: str) -> None:
    """Where the reader refuses valid-looking text, a real YAML parser refuses it too."""
    with pytest.raises(yaml.YAMLError):
        yaml.safe_load(block)


def test_audit_reports_invalid_frontmatter(tmp_path: Path) -> None:
    import audit_skills

    skill = tmp_path / "skills" / "core" / "alterlab-x" / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("---\nname: alterlab-x\ndescription: |\n  folded\n---\nbody\n", encoding="utf-8")
    old = audit_skills.REPO_ROOT
    audit_skills.REPO_ROOT = tmp_path
    try:
        report = audit_skills.audit_skill(skill)
    finally:
        audit_skills.REPO_ROOT = old
    assert [f.code for f in report.findings] == ["frontmatter-invalid"]
