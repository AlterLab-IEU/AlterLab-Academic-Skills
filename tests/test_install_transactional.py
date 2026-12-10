"""Reinstalling a skill never leaves the user with less than they had (audit #5, 2026-12).

Until 4.1.x ``build_bundles.install()`` deleted the installed skill folder before it rendered
the new one, so a skill that failed to render (its own LICENSE, non-UTF-8 markdown) left the
user with nothing, and files the user had added inside the folder were lost. Now every skill is
rendered first, written to staging, checked, and swapped in with renames; the old copy is put
back if the swap fails, and files the user added or changed are copied to a backup.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import build_bundles as bb

A, B = "alterlab-pubmed", "alterlab-arxiv"


def _dirs(names: list[str]) -> list[Path]:
    index = bb.skill_index()
    return [index[n] for n in names]


def _tree(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


@pytest.fixture()
def installed(tmp_path: Path) -> Path:
    dest = tmp_path / "skills"
    bb.install(_dirs([A, B]), dest, with_dependencies=False, log=lambda *_: None)
    return dest


def test_install_leaves_only_skill_folders(installed: Path) -> None:
    assert sorted(p.name for p in installed.iterdir()) == sorted([A, B])


def test_manifest_lists_every_written_file(installed: Path) -> None:
    manifest = json.loads((installed / A / bb.INSTALL_MANIFEST).read_text(encoding="utf-8"))
    on_disk = _tree(installed / A)
    on_disk.pop(bb.INSTALL_MANIFEST)
    assert manifest["skill"] == A and manifest["files"] == on_disk


def test_render_failure_changes_nothing(installed: Path, monkeypatch) -> None:
    before = _tree(installed)
    real = bb.skill_members

    def members(skill_dir, *args, **kwargs):
        if skill_dir.name == B:
            raise SystemExit(f"error: {B} ships its own LICENSE")
        return real(skill_dir, *args, **kwargs)

    monkeypatch.setattr(bb, "skill_members", members)
    with pytest.raises(SystemExit):
        bb.install(_dirs([A, B]), installed, with_dependencies=False, log=lambda *_: None)
    assert _tree(installed) == before  # A was not touched either: rendering happens first
    assert sorted(p.name for p in installed.iterdir()) == sorted([A, B])


def test_swap_failure_puts_the_old_copy_back(installed: Path, monkeypatch) -> None:
    (installed / A / "SKILL.md").write_text("old copy\n", encoding="utf-8")  # a recognisable old copy
    before = _tree(installed / A)
    real = bb.os.replace

    def replace(src, dst):
        if Path(src).name == A and Path(dst) == installed / A:
            raise OSError("disk full")
        return real(src, dst)

    monkeypatch.setattr(bb.os, "replace", replace)
    with pytest.raises(OSError, match="disk full"):
        bb.install(_dirs([A]), installed, with_dependencies=False, log=lambda *_: None)
    assert _tree(installed / A) == before
    assert not (installed / bb.INSTALL_WORK).exists()


def test_user_files_are_backed_up_and_the_skill_is_clean(installed: Path) -> None:
    fresh = _tree(installed / A)
    (installed / A / "my-notes.md").write_text("mine", encoding="utf-8")
    (installed / A / "SKILL.md").write_text("edited by me\n", encoding="utf-8")
    logs: list[str] = []
    bb.install(_dirs([A]), installed, with_dependencies=False, log=logs.append)
    assert _tree(installed / A) == fresh
    backups = list((installed / bb.INSTALL_BACKUP).glob(f"{A}-*"))
    assert len(backups) == 1
    assert (backups[0] / "my-notes.md").read_text(encoding="utf-8") == "mine"
    assert (backups[0] / "SKILL.md").read_text(encoding="utf-8") == "edited by me\n"
    assert any("2 file(s) you added or changed" in line for line in logs)


def test_untouched_reinstall_makes_no_backup(installed: Path) -> None:
    bb.install(_dirs([A, B]), installed, with_dependencies=False, log=lambda *_: None)
    assert not (installed / bb.INSTALL_BACKUP).exists()


def test_pre_manifest_install_keeps_files_the_new_version_does_not_ship(installed: Path) -> None:
    (installed / A / bb.INSTALL_MANIFEST).unlink()  # as installed by 4.1.x
    (installed / A / "extra.md").write_text("x", encoding="utf-8")
    bb.install(_dirs([A]), installed, with_dependencies=False, log=lambda *_: None)
    assert not (installed / A / "extra.md").exists()
    assert list((installed / bb.INSTALL_BACKUP).glob(f"{A}-*/extra.md"))
