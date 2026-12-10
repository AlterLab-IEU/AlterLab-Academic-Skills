#!/usr/bin/env python3
"""Generate RUNTIME_DEPENDENCIES.md: the Python packages the shipped skills install at run time.

Skills do not ship a lockfile. Their instructions install packages when they run, with
``uv run --with PKG``, ``pip install PKG`` / ``uv pip install PKG`` in a code block, or a PEP 723
``# /// script`` block in a bundled script, and almost none of those name a version. So a user
installing a skill today can get a newer library than the one the skill was last evaluated
with (audit #12, 2026-12). This manifest makes that visible:

* every package, the skills that install it, and the version bound the skill writes (if any);
* the version a fresh install resolved to on a recorded date (``runtime-versions.json``,
  refreshed with ``--resolve``; the release workflow attaches a fresh copy to every release).

Skill text is not changed here: adding bounds to the 100+ skills that use ``--with`` would
change those skills' content and needs their evals re-run, so it is listed as follow-up work.

    python3 scripts/gen_runtime_deps.py              # (re)write RUNTIME_DEPENDENCIES.md
    python3 scripts/gen_runtime_deps.py --check      # fail if stale or a package has no record
    python3 scripts/gen_runtime_deps.py --resolve    # look up current PyPI versions (network),
                                                     # update runtime-versions.json, rewrite
    python3 scripts/gen_runtime_deps.py --resolve --json-out dist/runtime-dependencies.json

Stdlib only. ``--resolve`` reads https://pypi.org/pypi/<name>/json.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
OUT = REPO / "RUNTIME_DEPENDENCIES.md"
VERSIONS = REPO / "runtime-versions.json"

_WITH = re.compile(r"--with\s+(?:\"([^\"]+)\"|'([^']+)'|([^\s`\"']+))")
_PIP = re.compile(r"^\s*(?:\$\s*)?(?:!|%)?(?:uv\s+)?pip3?\s+install\s+(.+)$")
_PEP723 = re.compile(r"^# /// script\s*$(.*?)^# ///\s*$", re.M | re.S)
_DEPS = re.compile(r"dependencies\s*=\s*\[(.*?)\]", re.S)
_REQ = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)(\[[^\]]*\])?\s*(.*)$")
_NEG_BEFORE = re.compile(r"(?i)(?:\b(?:no|not|never|instead of)\s+(?:a\s+)?(?:standalone\s+)?(?:\*\*)?"
                         r"|not on PyPI\W*(?:\([^)]*)?|there is no\s*)$")
_NEG_AFTER = re.compile(r"(?i)^\W*(?:fails|is not|isn't|does not exist|won't work)")
_CUSTOM_INDEX = re.compile(r"(?:--find-links|--index-url|--extra-index-url|\s-f\s|\s-i\s)")
_PIP_FLAGS_WITH_ARG = {"-r", "--requirement", "-c", "--constraint", "-e", "--editable", "-i",
                       "--index-url", "--extra-index-url", "-f", "--find-links", "--python",
                       "-t", "--target", "--prefix", "--platform"}


def normalize(name: str) -> str:
    """PEP 503 normalized project name."""
    return re.sub(r"[-_.]+", "-", name).lower()


def _requirement(token: str) -> tuple[str, str] | None:
    """``("scvi-tools", ">=1.5")`` from ``"scvi-tools[cuda]>=1.5"``; None if not a PyPI name."""
    token = token.strip().strip(",").strip()
    if not token or "/" in token or "://" in token or token.endswith((".txt", ".whl", ".gz")):
        return None
    token = token.split(";")[0].strip()  # environment markers
    m = _REQ.match(token)
    if not m:
        return None
    spec = m.group(3).replace(" ", "")
    if spec and not re.fullmatch(r"(?:[<>=!~]=?|===)[^,]+(?:,(?:[<>=!~]=?|===)[^,]+)*", spec):
        return None
    return normalize(m.group(1)), spec


def _pip_tokens(rest: str) -> list[str]:
    rest = re.split(r"\s#|&&|;|\|", rest)[0]
    out, skip = [], False
    for tok in rest.split():
        if skip:
            skip = False
            continue
        if tok in _PIP_FLAGS_WITH_ARG:
            skip = True
            continue
        if tok.startswith("-"):
            continue
        out.append(tok.strip("\"'"))
    return out


def _uncomment(line: str) -> str:
    """Code without its comment, unless the comment is itself an install instruction
    ("# Run with: uv run --with ogb ...", "# add --with h5py for HDF5")."""
    parts = re.split(r"(?:^|\s)#", line, maxsplit=1)
    if len(parts) == 2 and re.search(r"uv run|\badd\b[^#]*--with\s", parts[1]):
        return line
    return parts[0]


def _code_lines(text: str) -> tuple[list[str], list[str]]:
    """``(lines inside fenced code blocks, inline-code install spans)``, comments removed.

    Prose often names a package to say it does NOT exist ("there is no `pip install soluprot`",
    "not on PyPI — `pip install glycoshield` fails"), so an inline span right after a negation,
    or followed by "fails", is skipped. Prose is read as one string, so a negation at the end
    of the previous line still counts."""
    block, prose, inside, fence = [], [], False, ""
    for line in text.split("\n"):
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if m:
            if not inside:
                inside, fence = True, m.group(1)[0] * 3
            elif line.strip().startswith(fence):
                inside = False
            continue
        (block.append(_uncomment(line)) if inside else prose.append(line))
    flat = " ".join(prose)
    inline = []
    for m in re.finditer(r"`([^`]+)`", flat):
        span = m.group(1)
        if not re.match(r"\s*(?:uv run|--with|(?:uv )?pip3? install)\b", span):
            continue
        before, after = flat[max(0, m.start() - 60):m.start()], flat[m.end():m.end() + 30]
        if _NEG_BEFORE.search(before) or _NEG_AFTER.search(after):
            continue
        inline.append(span)
    return block, inline


def _shipped(root: Path, pattern: str) -> list[Path]:
    return sorted(p for p in root.rglob(pattern)
                  if not any(a == "evals" and b == "fixtures" for a, b in zip(p.parts, p.parts[1:])))


def _skill_of(root: Path, path: Path) -> str:
    rel = path.relative_to(root).parts
    return rel[1] if len(rel) > 1 else rel[0]


def extract(root: Path | None = None) -> dict[str, dict]:
    """package -> {"skills": set, "bounds": set of version specs as written, "via": set}."""
    root = SKILLS if root is None else root
    deps: dict[str, dict] = defaultdict(lambda: {"skills": set(), "bounds": set(), "via": set()})

    def add(req: tuple[str, str] | None, skill: str, via: str) -> None:
        if req is None:
            return
        name, spec = req
        d = deps[name]
        d["skills"].add(skill)
        d["via"].add(via)
        if spec:
            d["bounds"].add(spec)

    for md in _shipped(root, "*.md"):
        skill = _skill_of(root, md)
        # \" appears in double-quoted frontmatter (compatibility: "... --with \"pkg>=1\" ...").
        text = md.read_text(encoding="utf-8", errors="replace").replace('\\"', '"')
        block, inline = _code_lines(text)
        for line in block + inline:
            index = "custom index" if _CUSTOM_INDEX.search(line) else None
            for m in _WITH.finditer(line):
                add(_requirement(next(g for g in m.groups() if g)), skill, index or "uv --with")
        for line in block + inline:
            index = "custom index" if _CUSTOM_INDEX.search(line) else None
            m = _PIP.match(line)
            if m:
                for tok in _pip_tokens(m.group(1)):
                    add(_requirement(tok), skill, index or "pip install")
    for py in _shipped(root, "*.py"):
        text = py.read_text(encoding="utf-8", errors="replace")
        for block in _PEP723.findall(text):
            body = "\n".join(line.lstrip("#").strip() for line in block.splitlines())
            m = _DEPS.search(body)
            if m:
                for item in re.findall(r"[\"']([^\"']+)[\"']", m.group(1)):
                    add(_requirement(item), _skill_of(root, py), "PEP 723")
    return dict(deps)


def load_versions(path: Path = VERSIONS) -> dict:
    if not path.is_file():
        return {"recorded": None, "source": None, "packages": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def render(deps: dict[str, dict], versions: dict) -> str:
    recorded = versions.get("packages", {})
    n_unbounded = sum(1 for d in deps.values() if not d["bounds"])
    lines = [
        "# Runtime dependencies",
        "",
        "> **Generated** — do not edit by hand. Regenerate with "
        "`python3 scripts/gen_runtime_deps.py`; refresh the recorded versions with `--resolve`. "
        "CI fails if this file is stale (`--check`).",
        "",
        "Skills install Python packages when they run (`uv run --with`, `pip install` in a code "
        "block, or a PEP 723 block in a bundled script). Nothing pins them, so a fresh install gets "
        "the newest release that matches the bound a skill writes, and most skills write none. "
        "This page lists every such package, the skills that install it, the bound as written, and "
        "the newest release on PyPI on the recorded date (what an install with no bound got that "
        "day). A recorded version is not a claim that a skill was evaluated with it: the behavioral "
        "runs did not record library versions. From the next release on, every GitHub release "
        "carries `runtime-dependencies.json`, resolved on release day. CI fails when a skill tells "
        "users to install a name PyPI does not have (a later registration of that name would run "
        "someone else's code); `custom index only` marks packages installed with `--find-links`.",
        "",
        f"**{len(deps)} packages**, **{n_unbounded}** with no version bound in any skill. "
        f"Versions recorded: {versions.get('recorded') or 'never'} "
        f"({versions.get('source') or 'n/a'}).",
        "",
        "| Package | Bound as written | Recorded version | Installed by | Skills |",
        "|---|---|---|---|---:|",
    ]
    for name in sorted(deps):
        d = deps[name]
        bound = ", ".join(f"`{b}`" for b in sorted(d["bounds"])) or "none"
        rec = recorded.get(name)
        version = (f"`{rec}`" if rec else "custom index only" if rec == "" and "custom index" in d["via"]
                   else "**not on PyPI**" if rec == "" else "—")
        skills = sorted(d["skills"])
        shown = ", ".join(f"`{s}`" for s in skills[:4]) + (f" +{len(skills) - 4}" if len(skills) > 4 else "")
        lines.append(f"| `{name}` | {bound} | {version} | {', '.join(sorted(d['via']))} | "
                     f"{len(skills)}: {shown} |")
    lines.append("")
    return "\n".join(lines)


def not_on_pypi_problems(deps: dict[str, dict], versions: dict) -> list[str]:
    """A skill that tells users to ``pip install`` a name PyPI does not have fails for them, and
    anyone who registers that name later gets their code run (dependency confusion). Names
    installed only from a custom index (``--find-links``) are reported in the table instead."""
    recorded = versions.get("packages", {})
    return [f"skills tell users to install {name!r}, which is not on PyPI "
            f"({', '.join(sorted(d['skills'])[:3])}); fix the name or mark its custom index"
            for name, d in sorted(deps.items())
            if recorded.get(name) == "" and "custom index" not in d["via"]]


def resolve(names: list[str], timeout: float = 20.0) -> dict[str, str]:
    """Newest non-yanked release of each package on PyPI ("" when the project is unknown)."""
    out: dict[str, str] = {}
    for name in names:
        url = f"https://pypi.org/pypi/{name}/json"
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:  # noqa: S310 (fixed https host)
                data = json.load(resp)
            out[name] = data["info"]["version"]
        except urllib.error.HTTPError as exc:
            if exc.code != 404:
                raise
            out[name] = ""
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="fail if stale or a package is unrecorded")
    ap.add_argument("--resolve", action="store_true", help="look up current PyPI versions (network)")
    ap.add_argument("--json-out", type=Path, help="also write the resolved manifest as JSON here")
    args = ap.parse_args(argv)

    deps = extract()
    versions = load_versions()
    if args.resolve:
        versions = {"recorded": date.today().isoformat(), "source": "newest release on pypi.org",
                    "packages": resolve(sorted(deps))}
        VERSIONS.write_text(json.dumps(versions, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        payload = {**versions, "dependencies": {
            n: {"skills": sorted(d["skills"]), "bounds": sorted(d["bounds"]),
                "via": sorted(d["via"]), "version": versions["packages"].get(n)}
            for n, d in sorted(deps.items())}}
        args.json_out.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    rendered = render(deps, versions)
    if args.check:
        problems = []
        if (OUT.read_text(encoding="utf-8") if OUT.exists() else "") != rendered:
            problems.append("RUNTIME_DEPENDENCIES.md is stale — run: python3 scripts/gen_runtime_deps.py")
        missing = sorted(set(deps) - set(versions.get("packages", {})))
        if missing:
            problems.append(f"{len(missing)} package(s) have no recorded version "
                            f"({', '.join(missing[:8])}) — run: python3 scripts/gen_runtime_deps.py --resolve")
        problems += not_on_pypi_problems(deps, versions)
        for p in problems:
            print(p, file=sys.stderr)
        if not problems:
            print(f"RUNTIME_DEPENDENCIES.md up to date ({len(deps)} packages).")
        return 1 if problems else 0
    OUT.write_text(rendered, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(REPO)} ({len(deps)} packages).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
