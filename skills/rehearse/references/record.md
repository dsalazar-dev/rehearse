# The record file

`rehearsal.md` is plain Markdown the person can read. It holds exactly one fenced
block tagged `json`. The script reads and rewrites only that block, and leaves
everything else in the file as it was. Start from `assets/rehearsal-template.md`.

## Fields

| Field | Type | Meaning |
|---|---|---|
| `version` | number | Always 1. |
| `decision` | text | What the person is about to do. |
| `hypothesis` | text | What they believe will happen. |
| `period` | `"week"` or `"month"` | The size of one period. |
| `measures` | list | One entry per measure, see below. |
| `versions` | list | Free-form notes on the versions rehearsed. |
| `calls` | list | The calls, see below. |
| `verdicts` | list | Filled in by `judge` for numbers and estimates; written by hand, only by your account, for the rest. See below. |
| `log` | list | Free-form lines about changes, each with a date. |

### A measure

`{name, usual, spread, source}`

- `name` matches a column in the numbers file. Each name appears once.
- `source` is `numbers` (computed from the person's numbers), `estimate` (their
  own guess) or `none` (no numbers: judged by their account).
- `usual` and `spread` are numbers, or null.

### A call

`{id, text, measure, direction, window, written, ready, frozen}`

- `id` is unique, for example `c1`.
- `text` is the call in one plain sentence (the script ignores it, but it is part
  of the hash).
- `direction` is `above` or `below`.
- `window` is the number of periods, 1 or more. The default is 3.
- `written` is the date written, an ISO date like 2026-03-02.
- `ready` is true when the person confirms the call.
- `frozen` is false until `freeze` runs.

When `freeze` runs it adds `usual`, `spread`, `source`, `frozen_on` (the day it ran)
and `hash`. For a measure whose source is `numbers`, `usual` and `spread` are computed
by `freeze` from the numbers file, using only periods before the later of the call's
`written` date and today (at least 4); the measure's own `usual` and `spread` stay null and are ignored.
For an `estimate` they are copied from the measure. `hash` is the SHA-256 in hex of
the call's JSON with the `hash` field removed, keys sorted, separators `,` and `:`.
After that nothing in the call may change. A new idea is a new call, with a line in
`log`. Reformatting the JSON can trip `check`: a number written as 6 and as 6.0 hashes
differently, so keep the numbers exactly as the script wrote them.

`freeze` refuses a `written` date after today. Judging starts at the later of
`written` and `frozen_on`, so a call written in the past does not count periods that
had already happened. Today is the system date. The environment variable
`REHEARSE_TODAY` (a date like 2026-03-02) replaces it, for worked examples and tests
only: like the hash, the date is a guard for an honest user and cannot stop someone
set on changing their own record.

### A verdict

`{call, verdict, label, mean, periods, last_period, note}`

- `verdict` is `held`, `missed` or `waiting`.
- `label` is `measured`, `against an estimate` or `by your account`.
- `mean` is the mean over the window so far, `periods` how many periods were
  counted, `last_period` the date of the last one counted. For a call with no
  numbers these are null or 0.
- `note` is optional text. For `by your account`, the person's own words.

`judge` recomputes the verdict of every frozen call whose source is `numbers` or
`estimate` each time, from its stored level and the numbers file, and refuses if the
file lacks the measure. Such a verdict is never written by hand. A `by your account`
entry (for a call whose source is `none`, or one not frozen yet) is written by hand and
kept unchanged by `judge`, which prints it apart. `check` refuses a verdict whose label
does not fit its call (numbers: `measured`, estimate: `against an estimate`, none or
not frozen: `by your account`), and a held or missed verdict that is not by your
account with fewer periods than the window.

## What the commands refuse

One plain line on stderr, exit code 1, no traceback, for example: a record with
no json block or more than one; a call that was edited after it froze; a measure
with fewer than 4 earlier periods; a call dated after today; a numbers file with a duplicate period, an
empty cell or text in a number column.

## The numbers file

A CSV with a header `period,<measure>,...` and one row per period. `period` is the
first day of the period as an ISO date. Rows may come in any order. The worked
examples contain one, in a `csv` block.
