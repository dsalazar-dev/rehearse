# Worked example: should a one person consultancy sell a monthly retainer?

All numbers here are invented. This is a finished record, as it looks a quarter
after the calls were written and judged. It shows the other two verdict labels:
a call judged against an estimate, and a call judged by the person's own account.

## The conversation, in short

- **Decision.** Move from one off projects to a monthly retainer for the three
  best clients.
- **Hypothesis.** Offering a retainer will bring in more enquiries from past
  clients, and the work will feel steadier.
- **Measures.** Monthly enquiries, with no tracked history: the person's honest
  estimate is 6 a month, marked as an estimate. Repeat clients per month, estimated
  at 2. How steady the work feels has no numbers at all, so any verdict on it is
  by the person's own account and never counted with the measured ones.
- **Versions rehearsed in words.** Retainer for hours, retainer for a fixed
  outcome, and a loyalty discount on projects. The first was chosen for its
  simplicity; the main risk is one client taking all the hours.
- **Calls, written on 2026-06-01.** Enquiries above 6 a month for 3 months. Repeat
  clients above 2 a month for 4 months. The work will feel steadier within 3 months.

## The numbers

```csv
period,enquiries,repeat_clients
2026-06-01,8,3
2026-07-01,9,2
2026-08-01,7,3
```

## What the judging said

- `c1` (enquiries above, 3 months): held, against an estimate. The mean is 8,
  above the estimated 6. Because the bar was a guess, this verdict is shown apart
  from measured ones.
- `c2` (repeat clients above, 4 months): waiting, against an estimate. Only 3
  months have passed.
- `c3` (feels steadier): held, by your account. The person says it did. It is a
  report, not a measurement, and it is labelled that way.

The scorecard counts measured verdicts only, so here it has nothing decided yet.
That is honest: no measured numbers existed before the change.

## The record

```json
{
  "version": 1,
  "decision": "Move from one off projects to a monthly retainer for the three best clients.",
  "hypothesis": "A retainer will bring more enquiries from past clients, and the work will feel steadier.",
  "period": "month",
  "measures": [
    {
      "name": "enquiries",
      "usual": 6,
      "spread": null,
      "source": "estimate"
    },
    {
      "name": "repeat_clients",
      "usual": 2,
      "spread": null,
      "source": "estimate"
    },
    {
      "name": "steadiness",
      "usual": null,
      "spread": null,
      "source": "none"
    }
  ],
  "versions": [
    {
      "name": "Retainer for hours",
      "note": "Simple. Risk: one client takes all the hours."
    },
    {
      "name": "Retainer for a fixed outcome",
      "note": "Clearer value, harder to scope."
    },
    {
      "name": "Loyalty discount on projects",
      "note": "Smallest change, least steadiness."
    }
  ],
  "calls": [
    {
      "id": "c1",
      "text": "Enquiries will be above 6 a month over the next 3 months.",
      "measure": "enquiries",
      "direction": "above",
      "window": 3,
      "written": "2026-06-01",
      "ready": true,
      "frozen": true,
      "usual": 6,
      "spread": null,
      "source": "estimate",
      "frozen_on": "2026-06-01",
      "hash": "58552de06b7e70ad9f85f037aff6b0fdfffdaaa2e2a896854ab106e691cf0c75"
    },
    {
      "id": "c2",
      "text": "Repeat clients will be above 2 a month over the next 4 months.",
      "measure": "repeat_clients",
      "direction": "above",
      "window": 4,
      "written": "2026-06-01",
      "ready": true,
      "frozen": true,
      "usual": 2,
      "spread": null,
      "source": "estimate",
      "frozen_on": "2026-06-01",
      "hash": "32bcb465df83a1d986d1d04007a0637a77e8b2738a9856c75bd492dcb62b1a34"
    },
    {
      "id": "c3",
      "text": "The work will feel steadier within 3 months (my own account, no numbers).",
      "measure": "steadiness",
      "direction": "above",
      "window": 3,
      "written": "2026-06-01",
      "ready": true,
      "frozen": true,
      "usual": null,
      "spread": null,
      "source": "none",
      "frozen_on": "2026-06-01",
      "hash": "dc9d6d5c7604658d3851184ac41f1c37f56d98de0f9924608a6f4d676bf0f5e8"
    }
  ],
  "verdicts": [
    {
      "call": "c1",
      "verdict": "held",
      "label": "against an estimate",
      "mean": 8.0,
      "periods": 3,
      "last_period": "2026-08-01"
    },
    {
      "call": "c2",
      "verdict": "waiting",
      "label": "against an estimate",
      "mean": 2.6666666666666665,
      "periods": 3,
      "last_period": "2026-08-01"
    },
    {
      "call": "c3",
      "verdict": "held",
      "label": "by your account",
      "mean": null,
      "periods": 0,
      "last_period": null,
      "note": "Felt steadier by August, in my own words."
    }
  ],
  "log": [
    "2026-06-01: three calls written and frozen before the first retainer was offered."
  ]
}
```
