# Rehearse

Rehearse a decision before you commit to it. You plan it in words, write down
what you expect to happen before you act, and later score each call as held,
missed or waiting. Most planning help stops at the plan. This one keeps score.

It is for decisions such as what a new web page should do, or how to shape a
business model. It works from what you tell it, and from your own numbers when
you have them. It is a skill for Claude, with one small script that does the
arithmetic exactly.

It comes from [Rehearsal](https://rehearsal-ai.studio), a one-person studio for
AI simulation. This is the open, light version of its method. The full framework
stays with Rehearsal.

## The six steps

1. The decision and the hypothesis: one sentence that could turn out false.
2. Measures: up to 3 numbers you count every week or month, with their usual level.
3. Versions: 2 or 3 versions of the plan, rehearsed in words.
4. Calls, written before you act, then frozen.
5. The plan, with the signs to watch.
6. Judging later: each call becomes held, missed or waiting.

## Install

**Claude Code**

```
/plugin marketplace add dsalazar-dev/rehearse
/plugin install rehearse@rehearse-marketplace
```

**Claude.ai**

Open Customize, then Plugins, and either:

- choose Add, then Add marketplace, and give it a Git URL or `owner/repo` (this
  repository); or
- choose Add, then Upload plugin, and upload a `.zip` that holds the plugin folder
  or its contents, with one `.claude-plugin/plugin.json`.

To use only the skill, open Customize, then Skills, and upload a `.zip` whose root
is the `skills/rehearse` folder.

Turn code execution on: the numbers need it. Without it the plugin still guides you
through the steps, but it cannot compute anything, and every verdict is by your
account.

The script needs Python 3.10 or later (`python3`, or `python` on Windows).

## Use it

Say "let's rehearse a decision" and answer the questions. Keep `rehearsal.md`,
the record it gives you. Come back after the window has passed, bring the record
(and new numbers if you have them), and ask it to judge your calls.

In Claude.ai the conversation does not remember the record, so upload it again, or
keep it as a Project file, and download the updated one at the end.

## What the verdicts mean

- **held**: over the window, the measure's mean is on the side you called of its usual level.
- **missed**: it is not. Equal to the usual level counts as missed.
- **waiting**: fewer periods than the window so far.

A verdict is marked **against an estimate** when your usual level was a guess, and
**by your account** when there are no numbers. Only measured verdicts count in the
scorecard. The others are shown apart.

## Privacy

Nothing leaves your conversation. The script uses only the Python standard
library, makes no network call, and writes no file except the record you name.

## Limits

Frozen calls carry a hash, so an accidental or quiet edit is caught. This is a
guard for an honest user: it cannot stop someone set on changing their own record.
Nothing here runs by itself, fetches data or calls an API. Your numbers are your
own, and the plugin cannot check them.

## Licence

MIT. See `LICENSE`. Source: https://github.com/dsalazar-dev/rehearse
