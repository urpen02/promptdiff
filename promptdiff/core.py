from __future__ import annotations

import difflib
from dataclasses import dataclass


def normalize_line(text: str) -> str:
    line = text.strip()
    if line[:1] in {'-', '*', '+'}:
        line = line[1:].strip()
    elif line[:1].isdigit():
        head, sep, tail = line.partition(' ')
        if sep and head.rstrip('.)').isdigit():
            line = tail.strip()
    line = ' '.join(line.split())
    return line.casefold()


@dataclass(frozen=True)
class DiffEntry:
    kind: str
    old_line: int | None
    new_line: int | None
    text: str


def diff_lines(old_text: str, new_text: str) -> list[DiffEntry]:
    old = old_text.splitlines()
    new = new_text.splitlines()
    old_norm = [normalize_line(line) for line in old]
    new_norm = [normalize_line(line) for line in new]
    matcher = difflib.SequenceMatcher(a=old_norm, b=new_norm, autojunk=False)
    entries: list[DiffEntry] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            continue
        if tag in {'delete', 'replace'}:
            for idx in range(i1, i2):
                entries.append(DiffEntry('remove', idx + 1, None, old[idx]))
        if tag in {'insert', 'replace'}:
            for idx in range(j1, j2):
                entries.append(DiffEntry('add', None, idx + 1, new[idx]))
    return entries
