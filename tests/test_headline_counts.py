"""Every headline skill and domain count agrees with the catalog (audit #8, 2026-12).

Until 4.1.x ``gen_catalog.py --check`` passed when the catalog total was merely AMONG the
headline numbers it found, so a stale "180 purpose-built Claude AI skills" next to a fresh
badge went through. These tests copy the headline files into a scratch root, plant one stale
number, and expect the check to name it.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

import gen_catalog

REPO = Path(__file__).resolve().parent.parent
CATALOG = json.loads((REPO / "skills.json").read_text(encoding="utf-8"))
TOTAL = CATALOG["summary"]["total"]
DOMAINS = len(CATALOG["summary"]["per_domain"])


@pytest.fixture()
def scratch(tmp_path: Path) -> Path:
    for rel, _ in gen_catalog.HEADLINE_FILES:
        src = REPO / rel
        if src.is_file():
            dst = tmp_path / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
    return tmp_path


def test_repository_headlines_agree() -> None:
    assert gen_catalog.headline_problems(TOTAL, DOMAINS) == []


def test_every_headline_file_states_the_total() -> None:
    for rel, _ in gen_catalog.HEADLINE_FILES:
        assert gen_catalog.headline_counts(REPO / rel), f"{rel} states no skill total"


@pytest.mark.parametrize("rel, stale", [
    ("README.md", "\n180 purpose-built Claude AI skills\n"),
    ("README.md", "\nAll 180 skills tested\n"),
    ("README.md", "\n180 skills · 13 domains\n"),
    ("README.tr-TR.md", "\nToplam: 180 beceri\n"),
    ("CLAUDE.md", "\n**Total: 180 skills across 13 categories**\n"),
    ("CITATION.cff", "\n# a suite of 180 Agent Skills\n"),
])
def test_one_stale_headline_fails(scratch: Path, rel: str, stale: str) -> None:
    path = scratch / rel
    path.write_text(path.read_text(encoding="utf-8") + stale, encoding="utf-8")
    problems = gen_catalog.headline_problems(TOTAL, DOMAINS, root=scratch)
    assert any(rel in p and "180" in p for p in problems), problems


def test_stale_domain_count_fails(scratch: Path) -> None:
    path = scratch / "README.md"
    path.write_text(path.read_text(encoding="utf-8") + "\nacross 13 domains\n", encoding="utf-8")
    problems = gen_catalog.headline_problems(TOTAL, DOMAINS, root=scratch)
    assert any("13 domains" in p for p in problems), problems


def test_per_section_counts_are_not_headlines() -> None:
    text = "## Core Pipeline — 7 Skills\n| 39 Database Skills |\n(25 skills)\n"
    found = [n for rx in gen_catalog._SKILL_HEADLINE_RES for n in rx.findall(text)]
    assert found == []


def test_missing_total_in_a_readme_fails(scratch: Path) -> None:
    (scratch / "README.md").write_text("# no numbers here\n", encoding="utf-8")
    problems = gen_catalog.headline_problems(TOTAL, DOMAINS, root=scratch)
    assert any(p.startswith("README.md: no headline skill count") for p in problems)
