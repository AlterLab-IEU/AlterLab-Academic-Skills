"""The `alterlab-qualitative-methods` Python recipes must run on their own.

`references/python_workflows.md` calls its recipes ready to run, and a reader copies one block at
a time. Issue #29 reported that the thematic-network block saved into a `figures/` folder nothing
created, that the word-frequency block used a `transcripts` variable only the first block defined,
that the file never named its packages, and that the skill cited Braun & Clarke's *Thematic
analysis: A practical guide* under two different years.

These checks are static, so they need none of the recipe packages: every block compiles, uses no
name it does not bind, creates a folder before saving a figure into one, and the skill cites the
book under one year.
"""

from __future__ import annotations

import ast
import builtins
import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "research-tools" / "alterlab-qualitative-methods"
RECIPES = SKILL_DIR / "references" / "python_workflows.md"
PACKAGES = ("pandas", "scikit-learn", "networkx", "matplotlib")
INSTALL = re.compile(r"pip install ([^`\n]+)")
BOOK = re.compile(r"\((\d{4})\)\.\s*\*Thematic analysis: A practical guide\*")


def _blocks() -> list[str]:
    return re.findall(r"```python\n(.*?)```", RECIPES.read_text(encoding="utf-8"), flags=re.S)


def _unbound_names(source: str) -> set[str]:
    """Names a block reads but never binds (imports, assignments, defs, loop and call targets)."""
    tree = ast.parse(source)
    bound: set[str] = set(dir(builtins))
    loaded: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            (loaded if isinstance(node.ctx, ast.Load) else bound).add(node.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            bound.update((a.asname or a.name).split(".")[0] for a in node.names)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(node.name)
        elif isinstance(node, ast.arg):
            bound.add(node.arg)
    return loaded - bound


def test_recipe_file_has_python_blocks() -> None:
    assert len(_blocks()) >= 3, f"{RECIPES} should hold the three recipes"


@pytest.mark.parametrize("index", range(3))
def test_each_recipe_block_stands_alone(index: int) -> None:
    block = _blocks()[index]
    unbound = _unbound_names(block)
    assert not unbound, (
        f"recipe block {index + 1} reads names it never defines, so it fails when run on its "
        f"own: {sorted(unbound)}"
    )


def test_figure_folder_is_created_before_saving() -> None:
    for index, block in enumerate(_blocks(), start=1):
        save = block.find("savefig(")
        if save == -1:
            continue
        made = block.find(".mkdir(")
        assert made != -1 and made < save, (
            f"recipe block {index} saves a figure without creating the output folder first; "
            "savefig raises FileNotFoundError when the folder is missing"
        )


def test_recipe_file_names_its_packages() -> None:
    installs = INSTALL.findall(RECIPES.read_text(encoding="utf-8"))
    assert installs, f"{RECIPES.name} has no `pip install` line naming its packages"
    named = set(" ".join(installs).split())
    missing = [pkg for pkg in PACKAGES if pkg not in named]
    assert not missing, f"the install line in {RECIPES.name} does not name: {missing}"


def test_practical_guide_is_cited_under_one_year() -> None:
    years = {
        f"{md.relative_to(SKILL_DIR)}": sorted(set(BOOK.findall(md.read_text(encoding="utf-8"))))
        for md in sorted(SKILL_DIR.rglob("*.md"))
    }
    cited = {path: found for path, found in years.items() if found}
    assert cited, "the skill no longer cites Thematic analysis: A practical guide"
    assert {y for found in cited.values() for y in found} == {"2022"}, (
        f"Braun & Clarke's practical guide is cited under more than one year: {cited}"
    )
