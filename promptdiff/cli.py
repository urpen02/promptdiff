from __future__ import annotations

import argparse
import json
from pathlib import Path

from .core import DiffEntry, diff_lines, removed_constraints, summarize


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='promptdiff',
        description='Diff prompt revisions and flag removed constraints.',
    )
    parser.add_argument('old', type=Path, help='baseline prompt file')
    parser.add_argument('new', type=Path, help='revised prompt file')
    parser.add_argument('--json', action='store_true', help='emit machine-readable JSON')
    parser.add_argument(
        '--fail-on-removed',
        action='store_true',
        help='exit 1 when a constraint line disappears',
    )
    parser.add_argument('--quiet', action='store_true', help='print only the summary')
    return parser


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding='utf-8')
    except OSError as exc:
        raise SystemExit(f'promptdiff: cannot read {path}: {exc}') from exc


def _payload(entry: DiffEntry) -> dict[str, object]:
    return {
        'kind': entry.kind,
        'old_line': entry.old_line,
        'new_line': entry.new_line,
        'text': entry.text,
        'constraint': entry.constraint,
    }


def render_text(entries: list[DiffEntry], quiet: bool = False) -> str:
    lines: list[str] = []
    if not quiet:
        for entry in entries:
            prefix = '+' if entry.kind == 'add' else '-'
            where = f'new:{entry.new_line}' if entry.kind == 'add' else f'old:{entry.old_line}'
            marker = ' !constraint' if entry.constraint else ''
            lines.append(f'{prefix} {where}{marker} {entry.text}')
    summary = summarize(entries)
    added = summary['added']
    removed_count = summary['removed']
    constraints = summary['removed_constraints']
    lines.append(f'summary: +{added} -{removed_count} !{constraints}')
    return '\n'.join(lines)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    entries = diff_lines(_read(args.old), _read(args.new))
    removed = removed_constraints(entries)
    if args.json:
        payload = {
            'summary': summarize(entries),
            'changes': [_payload(entry) for entry in entries],
            'removed_constraints': [_payload(entry) for entry in removed],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(render_text(entries, quiet=args.quiet))
    if args.fail_on_removed and removed:
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
