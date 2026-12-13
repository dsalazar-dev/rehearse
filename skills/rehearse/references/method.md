# The method in more depth

Rehearse follows six steps: the decision and the hypothesis, measures, versions,
calls written before acting, the plan with signs to watch, and judging later. The
steps are in `SKILL.md`. This page explains the ideas behind them.

## Why write calls first

A plan says what you will do. A call says what you expect to see if the plan
works, in a form that can turn out wrong. Written before acting and frozen, it
cannot be bent to fit what happened. Later you can ask honestly: was I right?

## A hypothesis that can be false

"The pricing page should do well" cannot be wrong. "A free plan will bring more
sign-ups each week" can. Keep pushing until the sentence names something a
person could count.

## Measures

A measure is a number counted every period (a week or a month) that would move if
the hypothesis is right. Up to 3, so that you do not drown in them.

- **Usual level.** The mean of the earlier periods. At least 4 of them are needed.
  With fewer, the script says there are not enough periods and gives no level.
- **Spread.** The mean absolute deviation of the same periods: how far a normal
  period wanders from the usual level. It is shown so you can see the normal
  wobble. It is not used to decide a verdict.
- **A run.** The last 2 or more periods all strictly above, or all strictly below,
  the usual level of the periods before them. The script tries each run length
  from 2 upward. For each length it takes the usual level of the periods before
  that run (at least 4 of them), checks the run against that level, and stops at
  the first length that fails. So the level can differ a little from one length to
  the next. `run --level X` uses the level X for every length instead. A run is a
  sign that something has moved, not a verdict.

## Calls

A call is a measure, a direction (`above` or `below` its usual level), a window
(the next N periods, default 3) and the date it was written. For a call written
on a date, the window is the first N periods that start on or after that date
(or after the day the call was frozen, if that is later). A period that started
before then does not count. More periods than N are
ignored for that call.

## Freezing

When you confirm a call, `freeze` stores the usual level, spread and source in the
call (computed from your numbers when the source is numbers), the day it was frozen,
and a SHA-256 hash of the call's own text. After that:

- The bar is fixed. A later number can never move it.
- `check` recomputes the hash. A frozen call that was edited is named, and the
  script refuses to judge.

The hash is a guard for an honest user. It catches an accidental or quiet edit.
It cannot stop someone set on cheating their own record.

## Verdicts

For a call with numbers, the verdict compares the mean of the window with the
stored usual level. Strict inequalities everywhere.

| Word | Meaning |
|---|---|
| held | The mean over the window is on the called side of the stored level. |
| missed | It is not. A mean equal to the level is missed. |
| waiting | Fewer periods than the window so far. |

| Label | When |
|---|---|
| measured | The stored level came from the person's numbers. |
| against an estimate | The stored level was the person's own estimate. |
| by your account | There are no numbers. The person reports what happened. |

Only measured verdicts are counted in the scorecard (held out of held plus
missed, waiting shown apart). The other two are shown apart and are never added
to it. That is how a guess is kept from passing as a measurement.

## What the light version leaves out

Nothing here runs by itself. It does not fetch data, call an API or run on a
schedule. It does not replay past weeks to test a change, and it keeps no
published record. It is the method, on your own decision, one conversation at a
time.
