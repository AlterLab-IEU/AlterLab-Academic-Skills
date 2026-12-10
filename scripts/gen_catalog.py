#!/usr/bin/env python3
"""Generate the repo-root ``skills.json`` catalog from the ``skills/`` tree.

Walks every ``skills/<domain>/<skill>/SKILL.md``, parses its YAML frontmatter,
and emits a flat, machine-readable inventory of the suite: one record per skill
plus a ``summary`` block. The catalog is the single structured source other
tooling (and humans) can query for "how many skills, in which domains, with what
eval coverage" without re-walking the tree or re-parsing 180+ markdown files.

## What a skill record contains

For each skill (a directory that contains a ``SKILL.md``):

* ``name``           - frontmatter ``name`` (== leaf dir name by convention)
* ``domain``         - the ``skills/<domain>/`` folder it lives under
* ``description``    - frontmatter ``description`` (the trigger text)
* ``license``        - frontmatter ``license``
* ``version``        - frontmatter ``metadata.version`` (nested; AlterLab convention)
* ``compatibility``  - frontmatter top-level ``compatibility`` (null if absent)
* ``allowed_tools``  - frontmatter ``allowed-tools``, split into a list of tokens
* ``has_scripts``    - whether a non-empty ``scripts/`` dir ships with the skill
* ``has_evals``      - whether ``evals/evals.json`` exists (the eval marker)
* ``body_lines``     - line count of the SKILL.md body (after frontmatter)
* ``references``     - sorted list of files under the skill's ``references/`` dir
                       (relative to that dir), e.g. ``["api.md", "workflow.md"]``

## The summary block

* ``version``        - the suite version, read from ``pyproject.toml`` ``[project].version``
                       (the release tag is ``v<version>``; the catalog site builds
                       per-skill install links from it)
* ``generated_at``   - ISO date (not time) the catalog file was last written
* ``total``          - number of skills discovered (load-bearing: README counts)
* ``per_domain``     - {domain: count} map
* ``eval_coverage``  - {with_evals, without_evals, total, fraction} for evals.json

## --check mode (CI gate)

Regenerates the catalog to memory and:
  1. diffs it against the committed ``skills.json`` (fails on drift) — with the
     committed ``summary.generated_at`` carried over, so the date stamp alone can
     never fail the gate (it only refreshes when the file is actually rewritten), AND
  2. tolerantly extracts the skill count printed in ``README.md`` and
     ``README.tr-TR.md`` and verifies it equals ``summary.total``.

The headline check reads only whole-suite statements (the badge, the hero and footer lines,
"Total: N skills", the Turkish forms, the domain count) in the READMEs, CLAUDE.md, pyproject.toml,
package.json, marketplace.json and CITATION.cff, and requires EVERY one to equal the catalog.
Per-section counts ("Core Pipeline — 7 Skills") are not headlines and are ignored.

Regenerate after adding/removing/moving skills:  uv run python scripts/gen_catalog.py
Verify it is up to date + headlines agree (CI):   uv run python scripts/gen_catalog.py --check
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import sys
import tomllib
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path:  # sibling module, also when imported
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from skill_frontmatter import load_flat  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
OUT = REPO / "skills.json"
README = REPO / "README.md"
README_TR = REPO / "README.tr-TR.md"
PYPROJECT = REPO / "pyproject.toml"


def read_version() -> str | None:
    """``[project].version`` from pyproject.toml — the single source of truth
    (release.yml and gen_marketplace.py read the same field). None if absent."""
    if not PYPROJECT.is_file():
        return None
    try:
        return tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]["version"]
    except (tomllib.TOMLDecodeError, KeyError, TypeError):
        return None


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Flat frontmatter and body, read as YAML by ``skill_frontmatter`` (shared with
    ``audit_skills.py``, so the catalog and the auditor read every field the same way).
    Nested keys are flattened as ``block.key`` (e.g. ``metadata.version``). Raises
    ``FrontmatterError`` on invalid YAML: a catalog is never built from a misread field."""
    return load_flat(text)


def _clean(value: str | None) -> str | None:
    """Strip surrounding quotes/whitespace; return None for empty/missing."""
    if value is None:
        return None
    v = value.strip().strip('"').strip("'").strip()
    return v or None


def _list_references(skill_dir: Path) -> list[str]:
    """Sorted relative paths of files under the skill's ``references/`` dir.

    Returns names relative to ``references/`` (e.g. ``api_reference.md``). Empty
    if the skill ships no references directory. Nested files keep their subpath.
    """
    ref_dir = skill_dir / "references"
    if not ref_dir.is_dir():
        return []
    return sorted(
        str(p.relative_to(ref_dir)) for p in ref_dir.rglob("*") if p.is_file()
    )


def _has_nonempty_dir(skill_dir: Path, sub: str) -> bool:
    d = skill_dir / sub
    return d.is_dir() and any(p.is_file() for p in d.rglob("*"))


def build_record(skill_md: Path) -> dict:
    """Build one catalog record from a SKILL.md path."""
    skill_dir = skill_md.parent
    domain = skill_dir.parent.name
    text = skill_md.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)

    name = _clean(fm.get("name")) or skill_dir.name
    allowed_raw = _clean(fm.get("allowed-tools"))
    # one token per rule; a rule's parentheses may hold spaces (``Bash(uv run:*)``)
    allowed_tools = re.findall(r"[^\s,(]+(?:\([^)]*\))?", allowed_raw) if allowed_raw else []

    return {
        "name": name,
        "domain": domain,
        "description": _clean(fm.get("description")),
        "license": _clean(fm.get("license")),
        # AlterLab convention stores version nested under metadata.
        "version": _clean(fm.get("metadata.version")),
        # compatibility is a top-level field (1 skill in the corpus lacks it).
        "compatibility": _clean(fm.get("compatibility")),
        "allowed_tools": allowed_tools,
        "has_scripts": _has_nonempty_dir(skill_dir, "scripts"),
        # The eval marker is an evals/evals.json file, not merely an evals/ dir.
        "has_evals": (skill_dir / "evals" / "evals.json").is_file(),
        # Body line count after the frontmatter (matches audit_skills.py semantics).
        "body_lines": body.count("\n") + 1 if body else 0,
        "references": _list_references(skill_dir),
    }


def iter_skill_files() -> list[Path]:
    """Every SKILL.md under skills/, sorted. A directory IS a skill iff it has one
    — this naturally skips non-skill dirs like skills/core/{shared,scripts,hooks}."""
    return sorted(SKILLS.rglob("SKILL.md"))


def build_catalog() -> dict:
    skills = [build_record(p) for p in iter_skill_files()]
    skills.sort(key=lambda s: (s["domain"], s["name"]))

    per_domain: dict[str, int] = {}
    for s in skills:
        per_domain[s["domain"]] = per_domain.get(s["domain"], 0) + 1

    with_evals = sum(1 for s in skills if s["has_evals"])
    total = len(skills)
    summary = {
        "version": read_version(),
        "generated_at": _dt.date.today().isoformat(),
        "total": total,
        "per_domain": dict(sorted(per_domain.items())),
        "eval_coverage": {
            "with_evals": with_evals,
            "without_evals": total - with_evals,
            "total": total,
            "fraction": round(with_evals / total, 4) if total else 0.0,
        },
    }
    return {"summary": summary, "skills": skills}


# --- Headline counts (strict) ----------------------------------------------
#
# The READMEs sprinkle many numbers next to the word "skill"/"beceri": section headers
# ("Core Pipeline — 7 Skills"), feature rows ("39 Database ... Skills"). Those are per-section,
# not the suite total. Only HEADLINE statements are read, each pinned by a whole-suite form:
#
#   * the shield badge                     ``Skills-241`` / ``Beceri-241``
#   * "241 purpose-built ...", "241 ... Claude AI/Agent skills", "All 241 skills",
#     "241 skills ·", "Total: 241 skills", and the Turkish forms ("Toplam: 241 beceri",
#     "241 Claude Agent Skills becerisi", "241 becerinin tamamı", "241 beceri ·")
#   * the suite's domain count: "18 domains", "18 domain categories", "18 research domains",
#     "across 18 categories", "18 alan"
#
# Until 4.1.x the check passed when the total was merely AMONG the numbers found, so a stale
# "180 skills" next to a fresh "241" went through (audit #8). Now every headline number in every
# file below must equal the catalog's own count.
_SKILL_HEADLINE_RES = [
    re.compile(r"\b(?:Skills|Beceri)-(\d{2,4})\b", re.IGNORECASE),          # badge
    re.compile(r"\b(\d{2,4})\s+purpose-built\b", re.IGNORECASE),
    re.compile(r"\b(\d{2,4})\s+(?:[\w-]+\s+){0,3}Claude\s+(?:AI|Agent)\s+skills?\b", re.IGNORECASE),
    re.compile(r"\b(\d{2,4})\s+(?:[\w-]+\s+){0,2}Claude\s+skills?\b", re.IGNORECASE),
    re.compile(r"\bAll\s+(\d{2,4})\s+skills\b", re.IGNORECASE),
    re.compile(r"\b(\d{2,4})\s+skills?\s*[·•|]", re.IGNORECASE),
    re.compile(r"\bTotal[:\s*]+(\d{2,4})\s+skills\b", re.IGNORECASE),
    re.compile(r"\b(?:suite|library)\s+of\s+(\d{2,4})\s+(?:Agent\s+)?skills\b", re.IGNORECASE),
    re.compile(r"\bToplam[:\s]+(\d{2,4})\s+(?:adet\s+)?beceri\b", re.IGNORECASE),
    re.compile(r"\b(\d{2,4})\s+(?:adet\s+)?(?:[\w-]+\s+){0,3}Claude\s+(?:AI|Agent)\s+(?:Skills\s+)?beceri",
               re.IGNORECASE),
    re.compile(r"\b(\d{2,4})\s+becerinin\s+tamam", re.IGNORECASE),
    re.compile(r"\b(\d{2,4})\s+beceri\s*[·•|]", re.IGNORECASE),
]
_DOMAIN_HEADLINE_RES = [
    re.compile(r"\b(\d{1,3})\s+(?:research\s+)?domains\b", re.IGNORECASE),
    re.compile(r"\b(\d{1,3})\s+domain\s+categories\b", re.IGNORECASE),
    re.compile(r"\bacross\s+(\d{1,3})\s+categories\b", re.IGNORECASE),
    re.compile(r"\b(\d{1,3})\s+alan\b", re.IGNORECASE),
]
# Files whose headline numbers must agree with the catalog. The READMEs must state the total.
HEADLINE_FILES: list[tuple[str, bool]] = [
    ("README.md", True),
    ("README.tr-TR.md", True),
    ("CLAUDE.md", False),
    ("pyproject.toml", False),
    ("package.json", False),
    (".claude-plugin/marketplace.json", False),
    ("CITATION.cff", False),
]


def headline_counts(path: Path, patterns: list[re.Pattern] | None = None) -> list[tuple[int, str]]:
    """Every headline number in ``path`` as ``(number, matched text)``; [] if the file is absent."""
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    found: list[tuple[int, str]] = []
    seen: set[tuple[int, int]] = set()
    for rx in patterns if patterns is not None else _SKILL_HEADLINE_RES:
        for m in rx.finditer(text):
            key = (m.start(1), m.end(1))
            if key not in seen:
                seen.add(key)
                found.append((int(m.group(1)), " ".join(m.group(0).split())))
    return found


def extract_readme_counts(path: Path) -> set[int]:
    """The distinct headline skill totals stated in ``path`` (kept for callers of 4.1.x)."""
    return {n for n, _ in headline_counts(path)}


def headline_problems(total: int, domains: int, root: Path = REPO) -> list[str]:
    """Every headline skill or domain count that disagrees with the catalog."""
    problems: list[str] = []
    for rel, required in HEADLINE_FILES:
        path = root / rel
        skills = headline_counts(path)
        if required and not skills:
            problems.append(f"{rel}: no headline skill count found to verify against total={total}")
        for n, snippet in skills:
            if n != total:
                problems.append(f"{rel}: headline says {n} skills ({snippet!r}); the catalog has {total}")
        for n, snippet in headline_counts(path, _DOMAIN_HEADLINE_RES):
            if n != domains:
                problems.append(f"{rel}: headline says {n} domains ({snippet!r}); the catalog has {domains}")
    return problems


def render(catalog: dict) -> str:
    return json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"


def run_check(catalog: dict, rendered: str) -> int:
    problems: list[str] = []

    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    # Carry the committed date stamp over so --check is deterministic across days.
    try:
        committed_stamp = json.loads(current)["summary"].get("generated_at")
    except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
        committed_stamp = None
    if isinstance(committed_stamp, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", committed_stamp):
        catalog["summary"]["generated_at"] = committed_stamp
        rendered = render(catalog)
    if current != rendered:
        problems.append(
            "skills.json is stale — run: uv run python scripts/gen_catalog.py"
        )

    total = catalog["summary"]["total"]
    domains = len(catalog["summary"]["per_domain"])
    problems += headline_problems(total, domains)

    if problems:
        print("gen_catalog --check FAILED:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1

    cov = catalog["summary"]["eval_coverage"]
    print(
        f"gen_catalog --check OK: {total} skills, "
        f"{cov['with_evals']}/{cov['total']} with evals, "
        f"every headline agrees on {total} skills and {domains} domains."
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument(
        "--check",
        action="store_true",
        help="verify skills.json is current AND README skill counts match (CI gate)",
    )
    args = ap.parse_args()

    catalog = build_catalog()
    rendered = render(catalog)

    if args.check:
        return run_check(catalog, rendered)

    OUT.write_text(rendered, encoding="utf-8")
    s = catalog["summary"]
    cov = s["eval_coverage"]
    print(
        f"Wrote {OUT.relative_to(REPO)}: {s['total']} skills across "
        f"{len(s['per_domain'])} domains, {cov['with_evals']}/{cov['total']} with evals."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
