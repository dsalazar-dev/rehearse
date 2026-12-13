---
name: rehearse
description: Use when about to make a product, business or personal decision or plan, or to test a prediction. Write your calls down first, then judge them later as held, missed or waiting.
license: MIT
---

# Rehearse

Rehearse a decision before you act on it. Plan it in words, write your calls down
before anything happens, then come back and score them. Most planning help stops
at the plan. This keeps score.

It is for decisions like what a new web page should do, or how to shape a
business model. It works from what the person tells you, and from their own
numbers when they have them.

## Rules that never bend

1. **Calls are written before acting and frozen.** Never edit a frozen call. If
   the person changes their mind, write a new call and add a note to the log.
2. **Never move the bar after seeing numbers.** The usual level is stored in the
   call when it freezes. A later number does not change it.
3. **Do not compute numbers yourself.** Run the script and show its output.
   Usual levels, runs, verdicts and the scorecard all come from the script.
   Never write `hash`, `frozen`, `frozen_on`, `usual` or `spread` into a call
   yourself: only the `freeze` command does. When a measure's source is `numbers`,
   never write its `usual` or `spread` into the record either: `freeze` computes them
   from the numbers file. Never set `REHEARSE_TODAY`: it exists for the worked examples
   and tests, not for real records. A call you freeze by hand is worth nothing.
4. **Be honest about where a verdict comes from.** Measured against numbers,
   against an estimate, or by the person's account. Never present the last two as
   measured. See `references/method.md` for the words.
5. **Nothing leaves the conversation.** The script has no network. Do not send the
   person's data anywhere.
6. **The guard is for an honest user.** A frozen call has a fingerprint of the call
   (a hash) that catches an accidental or quiet edit. It cannot stop someone set on changing their own
   record. Say so if asked.

## The record

The person keeps one plain file, `rehearsal.md`, with one fenced `json` block.
Start from `assets/rehearsal-template.md`. The field names and the rules for
editing them are in `references/record.md`. Two finished examples are in
`references/example-web-page.md` and `references/example-business-model.md`.

At the start of any conversation, ask whether the person already has a record.
If they do, ask for it and read it first: it may hold calls that are ready to judge.

## Where the script lives

Run it by the path of this skill's folder, from the person's own folder, and give
the record and the numbers by their own paths:

```
python3 "${CLAUDE_SKILL_DIR}/scripts/rehearse.py" <command> rehearsal.md numbers.csv
```

Use `python3`, or `python` on Windows. In Claude Code, `${CLAUDE_SKILL_DIR}` is the
skill's folder. If it is not set, use the path of the folder this SKILL.md is in. In
Claude.ai the whole skill folder is copied into the code execution sandbox: use the
path of that folder there, followed by `/scripts/rehearse.py`, and the paths of the
uploaded record and numbers. The script needs Python 3.10 or later and only its
standard library. Commands:

| Command | What it does |
|---|---|
| `usual NUMBERS MEASURE [--before DATE]` | The usual level and the spread of a measure. Needs at least 4 earlier periods. |
| `run NUMBERS MEASURE [--level X]` | Whether the latest 2 or more periods are all above, or all below, the usual level of the periods before them. With `--level` the level you give is used for every length. |
| `freeze RECORD [NUMBERS]` | Freezes every call marked `ready`: stores the usual level, spread, source, the day it was frozen (`frozen_on`) and a fingerprint (hash) of the call. For a measure whose source is `numbers` it needs the numbers file and computes the level itself from the periods before the later of the call's written date and today. A call dated after today is refused. |
| `judge RECORD [NUMBERS]` | Gives each frozen call with numbers or an estimate held, missed or waiting, with its label, always recomputed, and a scorecard. Verdicts by your account are kept as written. The numbers file is needed only when such a call exists. |
| `check RECORD` | Confirms the record is valid and no frozen call was changed. |

Add `--json` to any command for JSON. Exit code 0 is good, 1 is a plain refusal
with one line on stderr (show it as it is), 2 is bad usage. The numbers file is
a CSV: a header `period,<measure>,...`, then one row per period, where `period` is
the first day of the period as a date like 2026-02-02. The script refuses
duplicates, empty cells and text in a number column, and reports gaps without
filling them.

## The six steps, in order

Take them one at a time, in a conversation. Keep questions short. Do not skip a
step, and do not let the person skip writing the calls.

### 1. The decision and the hypothesis

Ask what the person is about to do, and what they believe will happen. Push for
one sentence that could turn out false ("a pricing page with a free plan will
bring more sign-ups"), not a wish ("it should do well"). Put both in the record.
Ask whether the period is a week or a month.

### 2. Measures

Agree up to 3 numbers, counted every period, that would move if the hypothesis is
right: sign-ups, enquiries, sales. For each, find its usual level now.

- If the person has numbers, ask for a CSV and run `usual` with `--before` set
  to the date the calls will be written. Show the output, so the person sees the
  usual level. In the record write the measure with source `numbers` and leave
  `usual` and `spread` null: do not copy them. `freeze` computes them in step 4. If
  `usual` refuses because there are fewer than 4 earlier periods, show the refusal
  as it is, then ask for the person's honest estimate, record it with source
  `estimate`, and give the "against an estimate" warning below. An estimate is the
  only usual level you may write into the record.
- If they have no numbers, ask for an honest estimate and record it with source
  `estimate`. Say plainly that a verdict against an estimate is weaker.
- If the measure cannot be counted at all (how steady the work feels), record
  source `none`. Verdicts on it will be by the person's account.

If numbers exist, also run `run` on each measure to see whether something is
already moving, and show the output. For each length of run, the script uses the
usual level of the periods before that run, so the level can differ a little from
one length to the next. Pass `--level` only if the person wants one fixed level.

### 3. Versions

Offer 2 or 3 versions of the plan. For each, rehearse it in words: what would
move, by how much, how fast, the main risk, the cost, and the earliest sign that
it is working or failing. Ask the person to choose one. Keep the others in the
record under `versions`.

### 4. Calls, written before acting

For the chosen version, write each call as a measure, a direction (`above` or
`below` its usual level), a window (the next N periods, default 3) and today's
date as `written`. Read each call back in one plain sentence and ask the person
to confirm it. When they confirm, set `ready` to true, then run `freeze` with the
record and the numbers file, for example `freeze rehearsal.md numbers.csv`. Without
numbers (estimates only, or measures with no numbers) run `freeze rehearsal.md`.
`written` must be today's date: `freeze` refuses a later one, and it stores the day
it ran (`frozen_on`), so a judged window never starts before that day. Show its
output, then `check`. Tell the person that from now on the call cannot be edited,
and that the whole point is that it cannot be.

Do not move on to step 5 until the calls are frozen. A call written after the
change has started is not a rehearsal call. Do not freeze it and do not score it.
Keep it as a note in the log, and tell the person plainly why: once you can see
some of what happened, a call is no longer a prediction.

### 5. The plan with signs to watch

Give the chosen version, the first steps, and what each sign would mean: keep
going, adjust, stop. Point to the earliest sign from step 3. Remind the person to
come back with the record, and with new numbers when they have them, once the
window has passed.

### 6. Judging later

When the person returns with the record (and new numbers), first run `check`.
If it refuses, show the refusal and stop: do not judge a record whose frozen call
changed. Then run `judge RECORD NUMBERS` and show the output (see the end of this step when no call uses numbers).

Verdict words, from `references/method.md`:

- **held**: the mean of the measure over the window is on the called side of the
  stored usual level.
- **missed**: it is not. Equal to the level counts as missed.
- **waiting**: fewer periods than the window so far.

Labels: `measured` when the level came from numbers; `against an estimate` when
the stored level was an estimate; `by your account` when there are no numbers.
Only measured verdicts count in the scorecard. The others are shown apart. The
script recomputes every measured and estimate verdict each time, and `check` refuses
a verdict whose label does not fit where its call's level came from. Never write
those verdicts yourself.

For a call with no numbers (source `none`, or a call that was never frozen), ask the
person what happened and write the verdict entry yourself, with label `by your
account` and their words in `note`. Never count it with measured verdicts. `judge`
keeps these entries exactly as written, prints them apart, and says "waiting (by your
account, not yet reported)" for a frozen call that has none yet. After writing one,
run `check` to make sure the record is still valid. When no calls use numbers or an
estimate, give no numbers file: run `judge RECORD` with the record only.

After the verdicts, help the person read them: what a missed call says about the
hypothesis, and what to do next. A new decision starts a new record.

## Keeping the record

- **Claude Code.** The record is a file in the person's folder. Edit only the
  json block, and only through the script's commands, except when adding new
  calls, measures, versions or log lines before they are frozen.
- **Claude.ai.** Ask the person to upload the record (or keep it as a Project
  file) at the start. At the end give the updated `rehearsal.md` back to download.
  Say that the file is theirs and that this conversation does not remember it.
- **Code execution off.** The script cannot run. Say so, and say that numbers
  cannot be computed. Write the calls down but leave them unfrozen (`frozen` stays
  false, with no hash), and say they are not locked until the script can run. The
  only label you may use is `by your account`; never held or missed as if they were
  measured. Suggest turning code execution on for numbers.

## Tone

Plain English, short sentences, no jargon. Say what the script said. If a call
was missed, say so without softening it: that is the useful part.
