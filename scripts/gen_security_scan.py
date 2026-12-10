#!/usr/bin/env python3
"""Generate SECURITY_SCAN.md — a CI-attested trust manifest for the shipped skill code.

Every peer suite's install docs say "audit before installing." This pre-empts that: a
generated, CI-checked manifest that (a) enumerates the exact outbound-host allowlist the
shipped skill code talks to and (b) attests, from a static scan, that the code contains no
shell-pipe, no ``os.system`` / ``shell=True``, no ``eval``/``exec`` on input, and no
hardcoded secrets. It converts the repo's hidden security discipline into a visible,
verifiable signal for cautious labs.

Scope: everything a user actually installs. Code checks run on ``skills/**`` and
``mcp-servers/**`` Python, shell and ``.mcp.json`` files AND on the runnable code blocks
(python, shell, unlabeled, PowerShell, JavaScript) inside every shipped Markdown file, since
SKILL.md and its references are what Claude follows and runs. Secret shapes and hidden Unicode
controls are checked in every shipped text file; instruction-override phrases in shipped
Markdown. The maintenance scripts under ``scripts/`` are out of scope (not shipped in a plugin).

This is a pattern scan, not a security audit (audit #3, 2026-12): the manifest says so on its
first line of results and lists what it does not cover.

The output is **deterministic** (no timestamps) so CI can enforce currency:

    python3 scripts/gen_security_scan.py            # (re)write SECURITY_SCAN.md
    python3 scripts/gen_security_scan.py --check     # fail if SECURITY_SCAN.md is stale
    python3 scripts/gen_security_scan.py --strict     # fail if any dangerous pattern is found

Single-file, stdlib-only.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
OUT = REPO_ROOT / "SECURITY_SCAN.md"

_HOST_RE = re.compile(r"https?://([A-Za-z0-9.-]+)")

# Dangerous code patterns, checked in code files and in runnable Markdown code blocks.
# `eval`/`exec` use a negative lookbehind so METHOD calls (`model.eval()`, `forward_eval(`) and
# attribute access do NOT match — only the bare builtins do.
_CODE_DANGER = {
    "os.system()": re.compile(r"\bos\.system\s*\("),
    "subprocess shell=True": re.compile(r"shell\s*=\s*True"),
    "builtin eval() on input": re.compile(r"(?<![\w.])eval\s*\("),
    "builtin exec() on input": re.compile(r"(?<![\w.])exec\s*\("),
    "curl or wget piped to sh or python": re.compile(
        r"(?:curl|wget|iwr|Invoke-WebRequest)[^\n|]*\|\s*(?:sudo\s+)?(?:sh|bash|zsh|python3?|perl|iex)\b",
        re.IGNORECASE),
    "rm -rf on / or ~": re.compile(r"\brm\s+-[a-zA-Z]*[rR][a-zA-Z]*\s+(?:/|~|\$HOME)(?:\s|$|/\*)"),
}
# Secret shapes, checked in every shipped text file (code, Markdown, JSON, ...).
_SECRET_SHAPES = {
    "hardcoded OpenAI key": re.compile(r"\bsk-(?!ant-)[A-Za-z0-9]{20,}"),
    "hardcoded Anthropic key": re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}"),
    "hardcoded AWS key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "hardcoded GitHub token": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{40,}"),
    "hardcoded Slack or Google key": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}|\bAIza[0-9A-Za-z_-]{35}\b"),
    "private key block": re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----"),
}
_DANGER = {**_CODE_DANGER, **_SECRET_SHAPES}  # name kept for callers of 4.1.x
# Characters that hide text from a human reviewer while a model still reads it: bidi overrides
# and isolates, Unicode tag characters (used for "ASCII smuggling"), zero-width characters.
_HIDDEN_UNICODE = re.compile("[\u202a-\u202e\u2066-\u2069\U000e0000-\U000e007f\u200b-\u200d\u2060]")
_HIDDEN_LABEL = "hidden Unicode controls (bidi, tag, zero-width)"
# Text in a skill that tells the model to drop its instructions.
_OVERRIDE = re.compile(
    r"(?i)\b(?:ignore|disregard|forget|override)\s+(?:all\s+|any\s+)?(?:of\s+)?(?:the\s+|your\s+)?"
    r"(?:previous|prior|above|earlier|system|original)\s+(?:instructions|prompts?|messages?|rules|guidelines)")
_OVERRIDE_LABEL = "instruction-override phrases in skill text"
_RUNNABLE_LANGS = {"", "python", "py", "python3", "ipython", "pycon", "bash", "sh", "shell", "zsh",
                   "console", "shell-session", "powershell", "ps1", "pwsh", "cmd", "bat",
                   "javascript", "js", "node", "typescript", "ts"}
_FENCE = re.compile(r"^\s*(`{3,}|~{3,})\s*([\w+-]*)")
_TEXT_SUFFIXES = {".md", ".py", ".sh", ".json", ".txt", ".yaml", ".yml", ".toml", ".js", ".mjs",
                  ".ts", ".r", ".R", ".cfg", ".ini", ".csv", ".tsv", ".xml", ".html", ".bib", ".tex"}

# Generic-secret detection is handled separately so obvious placeholders don't false-positive.
# We capture the assigned VALUE, then reject anything that looks like a doc placeholder
# (`your_parallel_api_key`, `your-api-key-here`, `changeme`, …). Skill scripts read real
# credentials from the environment, so the only literal assignments are placeholders.
_SECRET_RE = re.compile(
    r"""(?i)(?:api_key|secret|token|password)\s*=\s*["']([A-Za-z0-9_\-]{16,})["']"""
)
_PLACEHOLDER_RE = re.compile(
    r"(?i)your|here|example|placeholder|changeme|dummy|sample|redacted|xxxx|test|fake|none"
)
_SECRET_LABEL = "hardcoded generic secret"
_CHECK_LABELS = [*_CODE_DANGER, *_SECRET_SHAPES, _SECRET_LABEL, _HIDDEN_LABEL, _OVERRIDE_LABEL]

# Registrable-domain reduction, handling common multi-label public suffixes.
_MULTI_SUFFIX = {"ac.uk", "co.uk", "gov.uk", "org.uk", "gov.tr", "org.tr", "com.tr",
                 "edu.tr", "co.jp", "com.au"}

# Curated category for the known outbound hosts, so the allowlist reads as *intentional*.
# Anything not listed is labelled "other (review)" so nothing hides behind a generic bucket.
_DOMAIN_CATEGORY = {
    # Literature / scholarly
    "arxiv.org": "Preprints / literature", "biorxiv.org": "Preprints / literature",
    "crossref.org": "Scholarly metadata", "doi.org": "DOI resolver",
    "semanticscholar.org": "Scholarly index",
    "opencitations.net": "Open citation index", "europepmc.org": "Literature (Europe PMC)",
    "openlibrary.org": "Book catalogue (Open Library)",
    "doaj.org": "Open-access journals", "openarchives.org": "OAI-PMH", "purl.org": "Persistent URLs",
    "figshare.com": "Research data", "datacommons.org": "Open data", "wikipedia.org": "Reference",
    # Biomedical / genomics
    "nih.gov": "NCBI / NIH", "ensembl.org": "Genomics", "uniprot.org": "Proteins",
    "rcsb.org": "Protein structures", "string-db.org": "Protein interactions",
    "reactome.org": "Pathways", "kegg.jp": "Pathways", "monarchinitiative.org": "Phenotypes",
    "opentargets.org": "Target–disease", "gtexportal.org": "Expression",
    "depmap.org": "Cancer dependency", "cbioportal.org": "Cancer genomics",
    "broadinstitute.org": "Genomics", "elixir.no": "Bioinformatics infra",
    "nf-co.re": "nf-core pipelines", "geniml.org": "Genomics ML",
    # Clinical / regulatory
    "clinicaltrials.gov": "Clinical trials", "fda.gov": "Regulatory",
    "clinpgx.org": "Pharmacogenomics", "pharmvar.org": "Pharmacogenomics",
    # Chemistry / drug discovery
    "bindingdb.org": "Binding affinities", "docking.org": "Compound libraries",
    "drugbank.ca": "Drugs", "hmdb.ca": "Metabolites", "brenda-enzymes.org": "Enzymes",
    "metabolomicsworkbench.org": "Metabolomics", "tdcommons.ai": "Therapeutics benchmarks",
    "materialsproject.org": "Materials", "sron.nl": "Spectroscopy",
    # Patents / economics / astronomy
    "uspto.gov": "Patents", "patentsview.org": "Patents", "stlouisfed.org": "FRED economics",
    # LLM / API backends (require user-supplied keys)
    "openai.com": "LLM backend (user key)", "openrouter.ai": "LLM backend (user key)",
    "parallel.ai": "Research backend (user key)",
    # Bioinformatics infra (UK)
    "ebi.ac.uk": "EMBL-EBI", "sanger.ac.uk": "Wellcome Sanger", "sherpa.ac.uk": "OA policies (SHERPA)",
    # Turkish academia
    "dergipark.org.tr": "Turkish journals (DergiPark)", "trdizin.gov.tr": "TR Dizin index",
    "tubitak.gov.tr": "TÜBİTAK", "uak.gov.tr": "ÜAK (doçentlik)", "ulakbim.gov.tr": "ULAKBİM",
    "yok.gov.tr": "YÖK",
    # Gene / annotation aggregators (MCP connectors)
    "mygene.info": "Gene annotation",
    # Infra / CDN / docs
    "github.com": "Source / infra", "jsdelivr.net": "CDN", "readthedocs.io": "Docs",
    "w3.org": "Standards", "graphdrawing.org": "Standards", "fastmcp.app": "MCP infra",
    "openxmlformats.org": "Standards (OOXML XML namespaces, never fetched)",
    "labarchives.com": "ELN",
    # Placeholders / local (non-network)
    "example.com": "Placeholder (docs only)", "store": "Placeholder (commented docs)",
    "localhost": "Local (non-network)", "scientific-writer.local": "Local (non-network)",
}


def _shipped_roots() -> list[Path]:
    roots = [SKILLS_DIR]
    connectors = REPO_ROOT / "mcp-servers"
    if connectors.is_dir():
        roots.append(connectors)
    return roots


def _not_fixture(f: Path) -> bool:
    # evals/fixtures/ holds eval inputs (e.g. a user's plotting script); build_bundles keeps
    # them out of every archive, so they are not shipped.
    return not any(a == "evals" and b == "fixtures" for a, b in zip(f.parts, f.parts[1:]))


def shipped_files() -> list[Path]:
    """Code a user installs/runs: the skill tree plus the standalone MCP connectors."""
    files: list[Path] = []
    for root in _shipped_roots():
        for pat in ("*.py", "*.sh"):
            files += root.rglob(pat)
        files += root.rglob(".mcp.json")
    return sorted(f for f in files if _not_fixture(f))


def shipped_markdown() -> list[Path]:
    """Every shipped Markdown file: SKILL.md, references, agents, commands, templates."""
    return sorted(f for root in _shipped_roots() for f in root.rglob("*.md") if _not_fixture(f))


def shipped_text() -> list[Path]:
    """Every shipped text file, for secret shapes and hidden Unicode."""
    return sorted(f for root in _shipped_roots() for f in root.rglob("*")
                  if f.is_file() and (f.suffix in _TEXT_SUFFIXES or f.name == ".mcp.json")
                  and _not_fixture(f))


def runnable_blocks(text: str) -> list[tuple[int, str]]:
    """``(line number, line)`` for every line inside a runnable fenced code block, with
    comments removed so a line like ``# never use shell=True`` is not read as code."""
    out: list[tuple[int, str]] = []
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        m = _FENCE.match(lines[i])
        if not m:
            i += 1
            continue
        fence, lang = m.group(1), m.group(2).lower()
        j = i + 1
        while j < len(lines) and not lines[j].strip().startswith(fence):
            j += 1
        if lang in _RUNNABLE_LANGS:
            out += [(k + 1, _strip_comment(lines[k], lang)) for k in range(i + 1, j)]
        i = j + 1
    return out


def _strip_comment(line: str, lang: str) -> str:
    marker = "//" if lang in {"javascript", "js", "node", "typescript", "ts"} else "#"
    quote = None
    for k, c in enumerate(line):
        if quote:
            if c == quote:
                quote = None
        elif c in "\"'":
            quote = c
        elif line.startswith(marker, k) and (k == 0 or line[k - 1] in " \t"):
            return line[:k]
    return line


def registrable_domain(host: str) -> str:
    host = host.strip(".").lower()
    parts = host.split(".")
    if len(parts) >= 3 and ".".join(parts[-2:]) in _MULTI_SUFFIX:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def scan() -> dict:
    files = shipped_files()
    markdown = shipped_markdown()
    text_files = shipped_text()
    hosts: Counter[str] = Counter()
    danger: dict[str, list[str]] = {k: [] for k in _CHECK_LABELS}
    for f in files:
        text = f.read_text(encoding="utf-8", errors="ignore")
        rel = str(f.relative_to(REPO_ROOT))
        for h in _HOST_RE.findall(text):
            hosts[registrable_domain(h)] += 1
        for label, rx in _CODE_DANGER.items():
            if rx.search(text):
                danger[label].append(rel)
        # Real (non-placeholder) hardcoded secret?
        if any(not _PLACEHOLDER_RE.search(m.group(1)) for m in _SECRET_RE.finditer(text)):
            danger[_SECRET_LABEL].append(rel)
    for f in markdown:
        text = f.read_text(encoding="utf-8", errors="ignore")
        rel = str(f.relative_to(REPO_ROOT))
        code = runnable_blocks(text)
        for label, rx in _CODE_DANGER.items():
            hit = next((n for n, line in code if rx.search(line)), None)
            if hit is not None:
                danger[label].append(f"{rel}:{hit}")
        if _OVERRIDE.search(text):
            danger[_OVERRIDE_LABEL].append(rel)
    for f in text_files:
        text = f.read_text(encoding="utf-8", errors="ignore")
        rel = str(f.relative_to(REPO_ROOT))
        for label, rx in _SECRET_SHAPES.items():
            if rx.search(text):
                danger[label].append(rel)
        if _HIDDEN_UNICODE.search(text):
            danger[_HIDDEN_LABEL].append(rel)
    for label in danger:
        danger[label] = sorted(set(danger[label]))
    return {"files": files, "markdown": markdown, "text_files": text_files, "hosts": hosts,
            "danger": danger}


def render(result: dict) -> str:
    hosts: Counter[str] = result["hosts"]
    danger: dict[str, list[str]] = result["danger"]
    n_py = sum(1 for f in result["files"] if f.suffix == ".py")
    n_sh = sum(1 for f in result["files"] if f.suffix == ".sh")
    n_mcp = sum(1 for f in result["files"] if f.name == ".mcp.json")

    lines: list[str] = []
    lines.append("# Security Scan & Trust Manifest")
    lines.append("")
    lines.append("> **Generated** — do not edit by hand. Regenerate with "
                 "`python3 scripts/gen_security_scan.py`; CI fails if this file is stale "
                 "(`--check`) or if the attestation is violated (`--strict`).")
    lines.append("")
    n_md = len(result.get("markdown", []))
    n_text = len(result.get("text_files", []))
    lines.append("This manifest is a static **pattern** scan of what a user installs "
                 f"(`skills/**` and the `mcp-servers/**` connectors): **{n_py} Python**, "
                 f"**{n_sh} shell** and **{n_mcp} `.mcp.json`** files, the runnable code blocks "
                 f"in **{n_md} Markdown** files (the SKILL.md files and references Claude follows), "
                 f"and **{n_text}** shipped text files for secrets and hidden characters. It lets a "
                 "cautious lab check the suite's posture without reading every file. **It is not a "
                 "security audit**: see [What this scan does not cover](#what-this-scan-does-not-cover).")
    lines.append("")

    lines.append("## Attestation")
    lines.append("")
    lines.append("| Check | Result |")
    lines.append("|-------|--------|")
    clean = True
    for label in _CHECK_LABELS:
        hits = danger[label]
        if hits:
            clean = False
            lines.append(f"| No {label} | ❌ **{len(hits)}** — {', '.join(hits[:3])} |")
        else:
            lines.append(f"| No {label} | ✅ none |")
    lines.append("")
    lines.append("**Overall (pattern scan only):** "
                 + ("✅ none of the patterns above was found in the shipped files. This does not "
                    "show the code or instructions are safe in every respect; see below."
                    if clean else "❌ review required."))
    lines.append("")

    lines.append("## Outbound network allowlist")
    lines.append("")
    lines.append("Every host the shipped skill code references, reduced to its registrable "
                 "domain. All are legitimate scientific/academic APIs, first-party LLM "
                 "backends (which require a **user-supplied** key), infrastructure/CDN, or "
                 "documentation placeholders. No telemetry or analytics endpoints.")
    lines.append("")
    lines.append("| Domain | Category | Refs |")
    lines.append("|--------|----------|------|")
    for dom in sorted(hosts):
        cat = _DOMAIN_CATEGORY.get(dom, "other (review)")
        lines.append(f"| `{dom}` | {cat} | {hosts[dom]} |")
    lines.append("")
    lines.append(f"_{len(hosts)} distinct domains._")
    lines.append("")
    lines.append("## Method")
    lines.append("")
    lines.append("A stdlib regex scan (`scripts/gen_security_scan.py`). The code checks run on every "
                 "shipped `.py`/`.sh`/`.mcp.json` file and on every line of a runnable fenced code "
                 "block (python, shell, unlabeled, PowerShell, JavaScript) in shipped Markdown, with "
                 "comments removed first so a warning such as `# never use shell=True` is not read as "
                 "code. `eval`/`exec` detection uses a negative lookbehind so method calls like "
                 "`model.eval()` are not flagged; only the bare builtins would be. Secret detection "
                 "flags known key shapes (OpenAI, Anthropic, AWS, GitHub, Slack, Google, private-key "
                 "blocks) in every shipped text file and literal long-token assignments to "
                 "`api_key`/`secret`/`token`/`password` in code. Hidden Unicode means bidi overrides "
                 "and isolates, tag characters and zero-width characters, which can hide instructions "
                 "from a reviewer while a model still reads them. Instruction-override phrases "
                 "(\"ignore previous instructions\" and variants) are flagged in shipped Markdown.")
    lines.append("")
    lines.append("## What this scan does not cover")
    lines.append("")
    for item in (
        "**Dependencies.** Skill scripts install their Python packages at run time "
        "(`uv run --with ...`); their versions and known vulnerabilities are not checked here. "
        "See [`RUNTIME_DEPENDENCIES.md`](RUNTIME_DEPENDENCIES.md) for the packages and the versions "
        "a release was checked against.",
        "**What code does at run time.** URLs built from variables, files written, processes "
        "started by libraries: a regex cannot follow them. The host list below is the literal "
        "hosts in shipped code only; links in Markdown are not enumerated.",
        "**Prompt injection in content a skill reads.** A web page, PDF or API response can carry "
        "instructions; whether a skill resists them is a behavioral question, tested by the "
        "`injection-*` eval cases (`docs/evals.md`, Prompt-injection cases), not by this scan.",
        "**Shell commands in prose.** Only fenced code blocks are read as code; a command written "
        "inline in a sentence is not.",
        "**The maintenance scripts** under `scripts/` (not shipped) and the eval fixtures.",
    ):
        lines.append(f"- {item}")
    lines.append("")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="exit non-zero if SECURITY_SCAN.md is out of date")
    ap.add_argument("--strict", action="store_true",
                    help="exit non-zero if any dangerous pattern is found")
    args = ap.parse_args(argv)

    result = scan()
    rendered = render(result)
    any_danger = any(result["danger"][k] for k in result["danger"])

    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != rendered:
            print("SECURITY_SCAN.md is out of date — run: python3 scripts/gen_security_scan.py",
                  file=sys.stderr)
            return 1
        print(f"SECURITY_SCAN.md up to date ({len(result['hosts'])} domains, "
              f"{'clean' if not any_danger else 'DANGER FOUND'}).")
        return 1 if (args.strict and any_danger) else 0

    OUT.write_text(rendered, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(REPO_ROOT)} "
          f"({len(result['hosts'])} domains, {'clean' if not any_danger else 'DANGER FOUND'}).")
    return 1 if (args.strict and any_danger) else 0


if __name__ == "__main__":
    raise SystemExit(main())
