"""RUNTIME_DEPENDENCIES.md: the packages skills install at run time (audit #12, 2026-12)."""

from __future__ import annotations

from pathlib import Path

import gen_runtime_deps as grd


def _tree(tmp_path: Path, files: dict[str, str]) -> Path:
    root = tmp_path / "skills"
    for rel, body in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
    return root


def test_extraction_reads_every_install_form(tmp_path: Path) -> None:
    root = _tree(tmp_path, {
        "d/alterlab-a/SKILL.md": (
            'compatibility: "Runs under `uv run --python \\">=3.12\\" --with \\"scvi-tools[cuda]>=1.5\\"`"\n'
            "```bash\npip install -U scanpy anndata -r requirements.txt git+https://x/y.git\n"
            "uv run --with Pillow script.py  # comment\n"
            "# Run with: uv run --with ogb python x.py\n"
            "# Drop a --with flag only where needed\n"
            "pip install torch_scatter -f https://data.pyg.org/whl/torch.html\n```\n"
            "GlycoSHIELD is **not on PyPI** (verified: `pip install glycoshield` fails).\n"
            "There is no\n`pip install qiime2` for the full distribution.\n"
            "Install with `pip install pingouin`.\n"),
        "d/alterlab-b/scripts/run.py": '# /// script\n# dependencies = ["requests>=2.31", "numpy"]\n# ///\n',
        "d/alterlab-b/evals/fixtures/user.md": "```bash\npip install should-not-count\n```\n",
    })
    deps = grd.extract(root)
    assert set(deps) == {"scvi-tools", "scanpy", "anndata", "pillow", "ogb", "torch-scatter",
                         "pingouin", "requests", "numpy"}
    assert deps["scvi-tools"]["bounds"] == {">=1.5"}
    assert deps["requests"]["via"] == {"PEP 723"} and deps["requests"]["skills"] == {"alterlab-b"}
    assert deps["torch-scatter"]["via"] == {"custom index"}


def test_repository_manifest_is_current_and_complete() -> None:
    deps = grd.extract()
    versions = grd.load_versions()
    assert grd.OUT.read_text(encoding="utf-8") == grd.render(deps, versions)
    assert not set(deps) - set(versions["packages"]), "run gen_runtime_deps.py --resolve"


def test_no_skill_installs_a_name_pypi_does_not_have() -> None:
    assert grd.not_on_pypi_problems(grd.extract(), grd.load_versions()) == []


def test_unknown_name_is_reported_unless_from_a_custom_index() -> None:
    deps = {"typo-pkg": {"skills": {"alterlab-x"}, "bounds": set(), "via": {"pip install"}},
            "pyg-lib": {"skills": {"alterlab-y"}, "bounds": set(), "via": {"custom index"}}}
    versions = {"packages": {"typo-pkg": "", "pyg-lib": ""}}
    problems = grd.not_on_pypi_problems(deps, versions)
    assert len(problems) == 1 and "typo-pkg" in problems[0]
    table = grd.render(deps, versions)
    assert "**not on PyPI**" in table and "custom index only" in table


def test_release_attaches_resolved_versions() -> None:
    text = (grd.REPO / ".github/workflows/release.yml").read_text(encoding="utf-8")
    assert "gen_runtime_deps.py --resolve --json-out dist/runtime-dependencies.json" in text
    assert "dist/runtime-dependencies.json" in text.split("files: |", 1)[1]
