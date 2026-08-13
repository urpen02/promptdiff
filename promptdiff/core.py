from __future__ import annotations

import difflib
from dataclasses import dataclass

_CONSTRAINT_WORDS = {
    'must',
    'shall',
    'required',
    'only',
    'never',
    'always',
    'ensure',
    'avoid',
    'cannot',
    'should',
    'not',
}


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


def is_constraint(text: str) -> bool:
    words = {word.strip('.,;:!?()[]').casefold() for word in text.split()}
    if 'do' in words and 'not' in words:
        return True
    return bool(words & _CONSTRAINT_WORDS)


@dataclass(frozen=True)
class DiffEntry:
    kind: str
    old_line: int | None
    new_line: int | None
    text: str
    constraint: bool = False


def _split(text: str) -> list[str]:
    return text.splitlines()


def diff_lines(old_text: str, new_text: str) -> list[DiffEntry]:
    old = _split(old_text)
    new = _split(new_text)
    old_norm = [normalize_line(line) for line in old]
    new_norm = [normalize_line(line) for line in new]
    matcher = difflib.SequenceMatcher(a=old_norm, b=new_norm, autojunk=False)
    entries: list[DiffEntry] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            continue
        if tag in {'delete', 'replace'}:
            for idx in range(i1, i2):
                entries.append(DiffEntry('remove', idx + 1, None, old[idx], is_constraint(old[idx])))
        if tag in {'insert', 'replace'}:
            for idx in range(j1, j2):
                entries.append(DiffEntry('add', None, idx + 1, new[idx], is_constraint(new[idx])))
    return entries


def removed_constraints(entries: list[DiffEntry]) -> list[DiffEntry]:
    return [entry for entry in entries if entry.kind == 'remove' and entry.constraint]


def summarize(entries: list[DiffEntry]) -> dict[str, int]:
    added = sum(1 for entry in entries if entry.kind == 'add')
    removed = sum(1 for entry in entries if entry.kind == 'remove')
    return {
        'added': added,
        'removed': removed,
        'removed_constraints': len(removed_constraints(entries)),
    }
