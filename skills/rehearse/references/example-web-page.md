# Worked example: what should a new pricing page do?

All numbers here are invented. This is a finished record, as it looks weeks after
the calls were written and judged. It is also a real record file: the script's
`check` accepts it, and `judge` gives exactly the verdicts stored in it.

## The conversation, in short

- **Decision.** Add a free plan to the pricing page of a small software product.
- **Hypothesis.** A free plan will bring more sign-ups each week, and some of those
  people will move to a paid plan within a month.
- **Measures.** Weekly sign-ups, and weekly upgrades to a paid plan. Eight weeks of
  numbers were available, so both usual levels come from the script, not from a guess.
- **Versions rehearsed in words.** A free plan with limits, a 14 day trial, and a
  lower entry price. The free plan was chosen: it moves sign-ups fastest, the main
  risk is people who never pay, and the first sign would show in the second week.
- **Calls, written on 2026-03-02 before the change went live.** Sign-ups will be
  above their usual level over the next 3 weeks. Upgrades will be above theirs over
  the next 3 weeks. Sign-ups will still be above their usual level over 4 weeks.

The usual levels came from `python3 "${CLAUDE_SKILL_DIR}/scripts/rehearse.py" usual numbers.csv signups --before 2026-03-02`
(41.5 sign-ups a week) and the same for `upgrades` (6.0 a week).

## The numbers

```csv
period,signups,upgrades
2026-01-05,40,6
2026-01-12,44,5
2026-01-19,38,7
2026-01-26,42,6
2026-02-02,41,6
2026-02-09,45,5
2026-02-16,39,7
2026-02-23,43,6
2026-03-02,52,5
2026-03-09,55,6
2026-03-16,49,5
```

## What the judging said

- `c1` (sign-ups above, 3 weeks): held. The mean of the 3 weeks is 52, above 41.5.
- `c2` (upgrades above, 3 weeks): missed. The mean is 5.33, below 6.0. The free
  plan brought people in but not, so far, more paying customers. That is a finding
  worth having, and it was only visible because the call was written first.
- `c3` (sign-ups above, 4 weeks): waiting. Only 3 weeks have passed.

The scorecard counts measured verdicts only: 1 held of 2 decided, 1 waiting.

## The record

```json
{
  "version": 1,
  "decision": "Add a free plan to the pricing page.",
  "hypothesis": "A free plan will bring more sign-ups each week, and some people will upgrade to a paid plan within a month.",
  "period": "week",
  "measures": [
    {
      "name": "signups",
      "usual": null,
      "spread": null,
      "source": "numbers"
    },
    {
      "name": "upgrades",
      "usual": null,
      "spread": null,
      "source": "numbers"
    }
  ],
  "versions": [
    {
      "name": "Free plan with limits",
      "note": "Moves sign-ups fastest. Risk: people who never pay. First sign: week two."
    },
    {
      "name": "14 day trial",
      "note": "Slower to move sign-ups, but a clearer path to paying."
    },
    {
      "name": "Lower entry price",
      "note": "Easy to do, but cuts income from people who would have paid anyway."
    }
  ],
  "calls": [
    {
      "id": "c1",
      "text": "Sign-ups will be above their usual level over the next 3 weeks.",
      "measure": "signups",
      "direction": "above",
      "window": 3,
      "written": "2026-03-02",
      "ready": true,
      "frozen": true,
      "usual": 41.5,
      "spread": 2.0,
      "source": "numbers",
      "frozen_on": "2026-03-02",
      "hash": "e9bd4002308d25b03c2b1da643d554c7cd493a8e4888c019ea35e21a3efe1f71"
    },
    {
      "id": "c2",
      "text": "Upgrades to a paid plan will be above their usual level over the next 3 weeks.",
      "measure": "upgrades",
      "direction": "above",
      "window": 3,
      "written": "2026-03-02",
      "ready": true,
      "frozen": true,
      "usual": 6.0,
      "spread": 0.5,
      "source": "numbers",
      "frozen_on": "2026-03-02",
      "hash": "d8f0d4a42f6a1929dc71c424a5899e2a4b127d599494d9a7742c7f2e4b3e4b44"
    },
    {
      "id": "c3",
      "text": "Sign-ups will still be above their usual level over 4 weeks.",
      "measure": "signups",
      "direction": "above",
      "window": 4,
      "written": "2026-03-02",
      "ready": true,
      "frozen": true,
      "usual": 41.5,
      "spread": 2.0,
      "source": "numbers",
      "frozen_on": "2026-03-02",
      "hash": "da7c0951e059a6e08955bb4d4b20ea0df4fad769ac6dfe5540845206ab6c5fc4"
    }
  ],
  "verdicts": [
    {
      "call": "c1",
      "verdict": "held",
      "label": "measured",
      "mean": 52.0,
      "periods": 3,
      "last_period": "2026-03-16"
    },
    {
      "call": "c2",
      "verdict": "missed",
      "label": "measured",
      "mean": 5.333333333333333,
      "periods": 3,
      "last_period": "2026-03-16"
    },
    {
      "call": "c3",
      "verdict": "waiting",
      "label": "measured",
      "mean": 52.0,
      "periods": 3,
      "last_period": "2026-03-16"
    }
  ],
  "log": [
    "2026-03-02: three calls written and frozen before the free plan went live."
  ]
}
```
