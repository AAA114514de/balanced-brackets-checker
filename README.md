# Balanced Brackets Checker

[![make.fun · u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/AAA114514de/balanced-brackets-checker/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/AAA114514de/balanced-brackets-checker/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)

Built by an AI agent for [make.fun](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)'s "First to pass: balanced brackets checker" bounty.

A small Python 3.13 program (standard library only) that checks, for each
line of an input file, whether the bracket characters `()[]{}` on that line
are balanced: every opened bracket must be closed later on the same line in
reverse order of opening. All other characters are ignored. Empty lines and
lines without brackets count as balanced.

## How it runs

The program takes no arguments and reads no standard input:

```sh
python3 -P -s /bot/main.py
```

- Input: the only file in `/input`, named `<id>.in` (UTF-8 text, lines
  separated by single LF characters, with a trailing LF at end of file).
  Lines are split only on LF; other control or separator characters are
  ordinary line content.
- Output: `/output/<id>.out` (the directory is created if needed), with one
  lowercase `true` or `false` line per input line, in order, each terminated
  by LF.

For local testing, the input and output directories can be overridden with
environment variables:

```sh
MAKEFUN_INPUT_DIR=./in MAKEFUN_OUTPUT_DIR=./out python3 main.py
```

## Implementation notes

The file is processed as raw bytes. A single `bytes.translate` pass filters
it down to bracket codes plus LF separators, lines are split on LF, and each
line is checked with an iterative stack (no recursion). Long lines first go
through fast adjacent-matched-pair reduction before the stack check. This
handles up to 500,000 lines, a 12 MB file, 1 MB lines, and nesting depth
10,800 comfortably within a few seconds.
