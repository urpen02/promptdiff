# promptdiff

Semantic line diff for prompt revisions. It normalizes bullets, numbering, case, and whitespace before comparing lines, then flags constraint lines that disappeared.

## Quick start

```sh
python -m promptdiff v1.md v2.md
```

No install step is needed beyond Python 3.10+. To work from a checkout:

```sh
git clone https://github.com/urpen02/promptdiff
cd promptdiff
python -m unittest discover -s tests -v
```

## Flags

| Flag | Meaning |
| --- | --- |
| `--json` | Emit changes and summary as JSON. |
| `--fail-on-removed` | Exit 1 if a removed line looks like a constraint. |
| `--quiet` | Print only the summary. |

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | No removed constraint, or the check was not requested. |
| `1` | `--fail-on-removed` found at least one removed constraint. |
| `2` | File or usage error. |

## Sample input

`v1.md`:

```
- You must answer in English.
- Keep replies under 120 words.
```

`v2.md`:

```
- Answer in English.
- Keep replies short.
```

Run:

```sh
python -m promptdiff v1.md v2.md
```

Output:

```
- old:1 !constraint - You must answer in English.
- old:2 - Keep replies under 120 words.
+ new:1 - Answer in English.
+ new:2 - Keep replies short.
summary: +2 -2 !1
```

## Tests

```sh
python -m unittest discover -s tests -v
```
