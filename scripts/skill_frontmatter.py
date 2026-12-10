#!/usr/bin/env python3
"""skill_frontmatter.py: the one reader of SKILL.md / agent frontmatter for every repository script.

Until 4.1.x the repository had seven hand-written frontmatter readers. They disagreed with each
other and with YAML: a double-quoted value kept its ``\\"`` escapes (seven skills shipped
``\\">=3.12\\"`` in ``skills.json``), a single-quoted description kept its quotes, and
``gen_catalog.py`` picked up keys nested two levels deep as if they were ``metadata.*`` keys.

This module is the single replacement. It is stdlib-only, so the generators keep running under a
bare ``python3``, and it reads the YAML subset the suite's frontmatter uses with YAML's own
semantics:

* block mappings and block sequences, nested to any depth, two-space or deeper indentation;
* plain, single-quoted (``''`` escape) and double-quoted scalars (every YAML 1.1 escape that
  PyYAML accepts, including ``\\xXX``, ``\\uXXXX`` and ``\\UXXXXXXXX``);
* ``#`` comment lines and trailing ``#`` comments after a plain or quoted scalar.

Anything else (block scalars ``|`` / ``>``, flow collections ``[...]`` / ``{...}``, anchors,
aliases, tags, multi-line scalars, tab indentation, duplicate keys, an unquoted ``': '``) raises
:class:`FrontmatterError` instead of being read some other way. ``tests/test_skill_frontmatter.py``
checks this reader against PyYAML on every SKILL.md and agent file in the repository, so the two
cannot drift apart again.

Scalars are returned as strings, never coerced (``version: 1.10`` stays ``"1.10"``); an empty
value is ``None``.

    data, body = load(text)            # nested: str | None | dict | list
    flat, body = load_flat(text)       # {"name": ..., "metadata": "", "metadata.version": ...}
"""

from __future__ import annotations

import re
from typing import Any

__all__ = ["FrontmatterError", "split", "load", "flatten", "load_flat", "value"]


class FrontmatterError(ValueError):
    """The frontmatter is not valid YAML, or uses YAML this reader deliberately does not accept."""


FENCE = "---"
_KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_.-]*)[ \t]*:(?:[ \t]+(.*))?$")
# YAML 1.1 escapes, as PyYAML's scanner accepts them.
_ESCAPES = {
    "0": "\0", "a": "\x07", "b": "\x08", "t": "\t", "\t": "\t", "n": "\n", "v": "\x0b",
    "f": "\x0c", "r": "\r", "e": "\x1b", " ": " ", '"': '"', "\\": "\\", "/": "/",
    "N": "\x85", "_": "\xa0", "L": " ", "P": " ",
}
_HEX_ESCAPES = {"x": 2, "u": 4, "U": 8}
# A plain scalar may not start with these (YAML 1.1 c-indicator), except '-', '?', ':' followed
# by a non-space character.
_PLAIN_FORBIDDEN_START = set("[]{},#&*!|>'\"%@`")


def split(text: str) -> tuple[list[str] | None, str]:
    """``(frontmatter lines, body)``; ``(None, text)`` when there is no closed ``---`` block."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != FENCE:
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == FENCE:
            return lines[1:i], "\n".join(lines[i + 1:])
    return None, text


class _Line:
    __slots__ = ("no", "indent", "text")

    def __init__(self, no: int, indent: int, text: str) -> None:
        self.no, self.indent, self.text = no, indent, text


def _lines(raw: list[str]) -> list[_Line]:
    out: list[_Line] = []
    for no, line in enumerate(raw, start=2):  # line 1 is the opening fence
        if not line.strip():
            continue
        stripped = line.lstrip(" ")
        if stripped.startswith("\t") or "\t" in line[: len(line) - len(stripped)]:
            raise FrontmatterError(f"line {no}: tab in indentation")
        if stripped.startswith("#"):
            continue
        out.append(_Line(no, len(line) - len(stripped), stripped.rstrip()))
    return out


def _strip_comment(rest: str, no: int) -> None:
    """After a quoted scalar only whitespace or a ``#`` comment may follow."""
    tail = rest.strip()
    if tail and not tail.startswith("#"):
        raise FrontmatterError(f"line {no}: text after the closing quote: {tail!r}")


def _double_quoted(s: str, no: int) -> str:
    out: list[str] = []
    i = 1
    while i < len(s):
        c = s[i]
        if c == '"':
            _strip_comment(s[i + 1:], no)
            return "".join(out)
        if c == "\\":
            i += 1
            if i >= len(s):
                break
            e = s[i]
            if e in _ESCAPES:
                out.append(_ESCAPES[e])
            elif e in _HEX_ESCAPES:
                width = _HEX_ESCAPES[e]
                digits = s[i + 1: i + 1 + width]
                if len(digits) != width or not re.fullmatch(r"[0-9A-Fa-f]+", digits):
                    raise FrontmatterError(f"line {no}: bad \\{e} escape")
                out.append(chr(int(digits, 16)))
                i += width
            else:
                raise FrontmatterError(f"line {no}: unknown escape \\{e}")
        else:
            out.append(c)
        i += 1
    raise FrontmatterError(f"line {no}: double-quoted scalar is not closed on its line "
                           "(multi-line scalars are not accepted)")


def _single_quoted(s: str, no: int) -> str:
    out: list[str] = []
    i = 1
    while i < len(s):
        if s[i] == "'":
            if s[i + 1: i + 2] == "'":
                out.append("'")
                i += 2
                continue
            _strip_comment(s[i + 1:], no)
            return "".join(out)
        out.append(s[i])
        i += 1
    raise FrontmatterError(f"line {no}: single-quoted scalar is not closed on its line "
                           "(multi-line scalars are not accepted)")


def _plain(s: str, no: int) -> str:
    first = s[0]
    if first in _PLAIN_FORBIDDEN_START or (first in "-?:" and (len(s) == 1 or s[1] in " \t")):
        kind = ("block scalar" if first in "|>" else "flow collection" if first in "[{"
                else "anchor/alias/tag" if first in "&*!" else "reserved indicator")
        raise FrontmatterError(f"line {no}: {kind} {first!r} is not accepted in frontmatter")
    m = re.search(r"[ \t]#", s)
    if m:
        s = s[: m.start()]
    s = s.rstrip()
    if ": " in s or s.endswith(":"):
        raise FrontmatterError(f"line {no}: unquoted ': ' or trailing ':' in a plain scalar; "
                               "quote the value")
    return s


def _scalar(s: str, no: int) -> str:
    if s.startswith('"'):
        return _double_quoted(s, no)
    if s.startswith("'"):
        return _single_quoted(s, no)
    return _plain(s, no)


def _is_item(line: _Line) -> bool:
    return line.text == "-" or line.text.startswith("- ")


def _node(lines: list[_Line], i: int, indent: int) -> tuple[Any, int]:
    if _is_item(lines[i]):
        return _sequence(lines, i, indent)
    return _mapping(lines, i, indent)


def _value_after_key(lines: list[_Line], i: int, indent: int, rest: str | None,
                     no: int) -> tuple[Any, int]:
    """Value of a ``key:`` on line ``i - 1``; ``i`` is the next line to read."""
    if rest:
        val = _scalar(rest, no)
        if i < len(lines) and lines[i].indent > indent:
            raise FrontmatterError(f"line {lines[i].no}: continuation line after a scalar "
                                   "(multi-line scalars are not accepted)")
        return val, i
    if i < len(lines) and lines[i].indent > indent:
        return _node(lines, i, lines[i].indent)
    if i < len(lines) and lines[i].indent == indent and _is_item(lines[i]):
        return _sequence(lines, i, indent)  # YAML allows "key:\n- item" at the key's indent
    return None, i


def _mapping(lines: list[_Line], i: int, indent: int) -> tuple[dict, int]:
    out: dict[str, Any] = {}
    while i < len(lines):
        line = lines[i]
        if line.indent < indent:
            break
        if line.indent > indent:
            raise FrontmatterError(f"line {line.no}: unexpected indentation")
        if _is_item(line):
            break
        m = _KEY_RE.match(line.text)
        if not m:
            raise FrontmatterError(f"line {line.no}: expected 'key: value', got {line.text!r}")
        key = m.group(1)
        if key in out:
            raise FrontmatterError(f"line {line.no}: duplicate key {key!r}")
        out[key], i = _value_after_key(lines, i + 1, indent, m.group(2), line.no)
    return out, i


def _sequence(lines: list[_Line], i: int, indent: int) -> tuple[list, int]:
    out: list[Any] = []
    while i < len(lines):
        line = lines[i]
        if line.indent != indent or not _is_item(line):
            if line.indent > indent:
                raise FrontmatterError(f"line {line.no}: unexpected indentation")
            break
        content = line.text[1:].lstrip(" ")
        if not content:
            if i + 1 < len(lines) and lines[i + 1].indent > indent:
                item, i = _node(lines, i + 1, lines[i + 1].indent)
            else:
                item, i = None, i + 1
            out.append(item)
            continue
        inner = indent + (len(line.text) - len(content))
        if _KEY_RE.match(content) or content == "-" or content.startswith("- "):
            # "- key: value" opens a mapping (or a nested sequence) at the item's content column.
            lines[i] = _Line(line.no, inner, content)
            item, i = _node(lines, i, inner)
        else:
            item = _scalar(content, line.no)
            i += 1
            if i < len(lines) and lines[i].indent > indent:
                raise FrontmatterError(f"line {lines[i].no}: continuation line after a scalar "
                                       "(multi-line scalars are not accepted)")
        out.append(item)
    return out, i


def load(text: str) -> tuple[dict[str, Any], str]:
    """``(frontmatter, body)``. ``({}, text)`` when there is no closed frontmatter block.

    Raises :class:`FrontmatterError` when the block is not valid YAML of the accepted subset."""
    raw, body = split(text)
    if raw is None:
        return {}, text
    lines = _lines(raw)
    if not lines:
        return {}, body
    if lines[0].indent != 0:
        raise FrontmatterError(f"line {lines[0].no}: the first key must start at column 0")
    data, i = _mapping(lines, 0, 0)
    if i != len(lines):
        raise FrontmatterError(f"line {lines[i].no}: unexpected content {lines[i].text!r}")
    return data, body


def flatten(data: dict[str, Any]) -> dict[str, str]:
    """The flat view the repository's checks use.

    A top-level scalar maps to its string; an empty value, a mapping or a list maps to ``""``.
    The direct scalar children of a top-level mapping appear as ``"parent.child"``; anything
    deeper (``metadata.skill-contributors[0].org``) is not flattened."""
    out: dict[str, str] = {}
    for key, val in data.items():
        out[key] = val if isinstance(val, str) else ""
        if isinstance(val, dict):
            for child, cval in val.items():
                out[f"{key}.{child}"] = cval if isinstance(cval, str) else ""
    return out


def load_flat(text: str) -> tuple[dict[str, str], str]:
    data, body = load(text)
    return flatten(data), body


def value(text: str, key: str) -> str | None:
    """One flat value (``"name"``, ``"metadata.version"``) or ``None`` if absent or empty."""
    flat, _ = load_flat(text)
    return flat.get(key) or None
