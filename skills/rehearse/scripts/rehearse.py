#!/usr/bin/env python3
"""Rehearse: usual levels, runs and verdicts for your own numbers.

It also guards the calls you wrote down before acting.

Python 3 standard library only. No network. The only file this script ever
writes is the record named on the command line (`freeze` and `judge`).

Commands
--------
usual NUMBERS MEASURE [--before DATE]
    The usual level (mean) and spread (mean absolute deviation) of a measure.
    Needs at least MIN_PERIODS periods; with --before only periods strictly
    before DATE count.
run NUMBERS MEASURE [--level X]
    Is the latest stretch of periods all on one side of the usual level? For a
    run of k periods the level is the usual level of the periods before the run
    (values[:-k], at least MIN_PERIODS of them), or X when given.
freeze RECORD [NUMBERS]
    For every call the record marks ready: store its usual level, spread and
    source, the day it was frozen (frozen_on), mark it frozen and store a
    SHA-256 of its own canonical JSON. When the measure's source is numbers the
    level is computed here from NUMBERS, from the periods before the later of
    the call's written date and today, never taken from the record.
judge RECORD [NUMBERS]
    A verdict for every frozen call that has numbers or an estimate (held,
    missed or waiting), always recomputed and written to the record, plus a
    scorecard that counts measured verdicts only. NUMBERS is needed only when
    such a call exists. Verdicts by your account are kept as written.
check RECORD
    The record is valid and no frozen call has been changed since it froze.

Every command prints plain lines; --json prints one JSON object instead.
Exit codes: 0 good, 1 a refusal (one plain line on stderr), 2 bad usage.

Rules
-----
* Usual level: the mean of the earlier periods, at least MIN_PERIODS of them.
* A run: the last k periods all strictly above (or all strictly below) the
  level, k from MIN_RUN upward, stopping at the first size that fails.
* A verdict needs exactly `window` periods on or after the call's written
  date and the day it was frozen, whichever is later (the first `window` of
  them). If the mean of those periods is strictly
  on the called side of the stored level the call is `held`; otherwise
  (a mean equal to the level included) it is `missed`; with fewer periods it
  is `waiting`.
* The usual level is stored in the call when it is frozen and never
  recomputed, so a later number cannot move the bar.
* "Today" is the system date. The environment variable REHEARSE_TODAY (a date
  like 2026-03-02) replaces it; it exists for worked examples and tests only,
  and is covered by the honest-user limit below.

Numbers file (CSV)
------------------
A header `period,<measure>,<measure>...` then one row per period. `period` is
the first day of the period as an ISO date (2026-02-02). Rows may be in any
order; duplicate periods, empty cells and non-numbers are refused. Gaps
between periods are reported, never filled.

Record file (rehearsal.md)
--------------------------
Plain Markdown with exactly one fenced block tagged `json`. This script
rewrites only that block. Its fields:

    version      1
    decision     text, what you are about to do
    hypothesis   text, what you believe will happen
    period       "week" or "month"
    measures     list of {name, usual, spread, source}
                   source is "numbers" (computed from your numbers),
                   "estimate" (your own guess) or "none" (no numbers; judged
                   by your account). usual and spread are numbers or null.
    versions     list of free-form objects, the versions you rehearsed
    calls        list of calls, see below
    verdicts     list of {call, verdict, label, ...} written by `judge`
    log          list of free-form notes about changes

A call: {id, measure, direction ("above" or "below"), window (periods,
default WINDOW), written (ISO date), ready (true when you confirm it),
frozen (false until `freeze`)}. Freezing adds {usual, spread, source,
frozen_on, hash}: for a measure with source numbers the level and spread are
computed from the numbers, otherwise copied from the measure. `hash` is the
SHA-256 (hex) of the call's JSON with the `hash` field removed, sorted keys,
separators "," and ":", UTF-8.

A verdict entry: {call, verdict, label, mean, periods, last_period, note}.
label is "measured" (source numbers), "against an estimate" (source estimate)
or "by your account" (source none, or a call not frozen). Only "measured"
verdicts count in the scorecard; the others are shown apart. For a call
without numbers you write the entry yourself (verdict held, missed or waiting,
label "by your account"); `judge` keeps it as it is. A held or missed verdict
that is not by your account needs at least `window` periods.

The hash is a guard for an honest user: it catches an accidental or quiet edit
of a frozen call. It cannot stop someone set on changing their own record.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import sys
import tempfile
from collections.abc import Sequence
from datetime import date
from pathlib import Path
from typing import Any, NoReturn

MIN_PERIODS = 4
WINDOW = 3
MIN_RUN = 2

DIRECTIONS = ("above", "below")
SOURCES = ("numbers", "estimate", "none")
VERDICTS = ("held", "missed", "waiting")
LABEL_MEASURED = "measured"
LABEL_ESTIMATE = "against an estimate"
LABEL_ACCOUNT = "by your account"
LABELS = (LABEL_MEASURED, LABEL_ESTIMATE, LABEL_ACCOUNT)


class Refusal(Exception):
    """A plain, one-line reason the script will not go on."""


# ---------------------------------------------------------------------------
# The rules
# ---------------------------------------------------------------------------


def today() -> date:
    """The system date, or REHEARSE_TODAY (worked examples and tests only)."""
    text = os.environ.get("REHEARSE_TODAY")
    if not text:
        return date.today()
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise Refusal("REHEARSE_TODAY must be a date like 2026-03-02") from None


def _mean(values: Sequence[float]) -> float:
    return math.fsum(values) / len(values)


def usual(values: Sequence[float]) -> tuple[float, float] | None:
    """Mean and mean absolute deviation of the values, or None if too few.

    "Too few" means fewer than MIN_PERIODS.
    """
    if len(values) < MIN_PERIODS:
        return None
    level = _mean(values)
    spread = _mean([abs(v - level) for v in values])
    return level, spread


def run_of(values: Sequence[float], level: float) -> tuple[str, int] | None:
    """Direction and length of the run at the end of values, or None.

    A run of size k is the last k values all strictly above, or all strictly
    below, the level. Sizes start at MIN_RUN and grow while they hold.
    """
    best: tuple[str, int] | None = None
    for size in range(MIN_RUN, len(values) + 1):
        tail = values[-size:]
        if all(v > level for v in tail):
            best = ("above", size)
        elif all(v < level for v in tail):
            best = ("below", size)
        else:
            break
    return best


def verdict(level: float, direction: str, later: Sequence[float], window: int) -> str:
    """held, missed or waiting for one call, from the periods after it was written."""
    if len(later) < window:
        return "waiting"
    mean = _mean(later[:window])
    if direction == "above":
        return "held" if mean > level else "missed"
    return "held" if mean < level else "missed"


def call_hash(call: dict[str, Any]) -> str:
    """SHA-256 (hex) of the call's canonical JSON, without its own `hash` field."""
    body = {k: v for k, v in call.items() if k != "hash"}
    text = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Numbers
# ---------------------------------------------------------------------------


def read_numbers(path: str | Path) -> dict[str, list[tuple[date, float]]]:
    """Read a numbers CSV into {measure: [(period, value), ...]}, sorted by period."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.reader(handle))
    except OSError:
        raise Refusal(f"cannot read the numbers file {path}") from None
    except (UnicodeDecodeError, csv.Error):
        raise Refusal(f"the numbers file {path} is not readable text") from None
    rows = [r for r in rows if any(cell.strip() for cell in r)]
    if not rows:
        raise Refusal(f"the numbers file {path} is empty")
    header = [h.strip() for h in rows[0]]
    if not header or header[0] != "period":
        raise Refusal("the first column of the numbers file must be named period")
    names = header[1:]
    if not names or any(not n for n in names) or len(set(names)) != len(names):
        raise Refusal("the numbers file needs one distinctly named column per measure")
    out: dict[str, dict[date, float]] = {n: {} for n in names}
    for number, row in enumerate(rows[1:], start=2):
        if len(row) != len(header):
            raise Refusal(f"row {number} has {len(row)} cells, expected {len(header)}")
        text = row[0].strip()
        try:
            period = date.fromisoformat(text)
        except ValueError:
            raise Refusal(
                f"row {number}: {text!r} is not a date like 2026-02-02"
            ) from None
        for name, cell in zip(names, row[1:], strict=True):
            cell = cell.strip()
            if not cell:
                raise Refusal(f"row {number}: the cell for {name} is empty")
            try:
                value = float(cell)
            except ValueError:
                raise Refusal(
                    f"row {number}: {cell!r} for {name} is not a number"
                ) from None
            if not math.isfinite(value):
                raise Refusal(f"row {number}: {cell!r} for {name} is not a number")
            if period in out[name]:
                raise Refusal(f"row {number}: the period {period} appears twice")
            out[name][period] = value
    return {n: sorted(d.items()) for n, d in out.items()}


def _series(
    numbers: dict[str, list[tuple[date, float]]], measure: str
) -> list[tuple[date, float]]:
    if measure not in numbers:
        known = ", ".join(sorted(numbers))
        raise Refusal(f"the numbers file has no column {measure} (it has: {known})")
    return numbers[measure]


def find_gaps(
    periods: Sequence[date], reference: Sequence[date] | None = None
) -> list[tuple[date, date]]:
    """Pairs of neighbouring periods much further apart than the series' usual step.

    The usual step is the smallest distance between neighbours in `reference`
    (all of the series by default). Nothing is filled in.
    """
    ref = list(reference if reference is not None else periods)
    steps = [(b - a).days for a, b in zip(ref, ref[1:], strict=False)]
    if not steps:
        return []
    limit = 1.5 * min(steps)
    return [
        (a, b)
        for a, b in zip(periods, periods[1:], strict=False)
        if (b - a).days > limit
    ]


def _gap_lines(gaps: Sequence[tuple[date, date]]) -> list[str]:
    return [
        f"gap: no period between {a} and {b} (nothing was filled in)" for a, b in gaps
    ]


# ---------------------------------------------------------------------------
# The record
# ---------------------------------------------------------------------------

_FENCE_OPEN = re.compile(r"^```json[ \t]*$")
_FENCE_ANY = re.compile(r"^```")


def _split_record(path: str | Path) -> tuple[list[str], int, int, dict[str, Any]]:
    """Return (lines, first, last, data): the block's content is lines[first:last]."""
    try:
        with open(path, encoding="utf-8", newline="") as handle:
            text = handle.read()
    except OSError:
        raise Refusal(f"cannot read the record {path}") from None
    except UnicodeDecodeError:
        raise Refusal(f"the record {path} is not readable text") from None
    lines = text.splitlines(keepends=True)
    blocks: list[tuple[int, int]] = []
    i = 0
    while i < len(lines):
        if _FENCE_OPEN.match(lines[i].rstrip("\r\n")):
            j = i + 1
            while j < len(lines) and not _FENCE_ANY.match(lines[j]):
                j += 1
            if j >= len(lines):
                raise Refusal("the json block in the record is never closed")
            blocks.append((i + 1, j))
            i = j + 1
        else:
            i += 1
    if len(blocks) != 1:
        raise Refusal(
            f"the record must hold exactly one json block, found {len(blocks)}"
        )
    first, last = blocks[0]
    try:
        data = json.loads("".join(lines[first:last]))
    except json.JSONDecodeError as err:
        raise Refusal(
            f"the json block in the record is not valid JSON ({err.msg})"
        ) from None
    if not isinstance(data, dict):
        raise Refusal("the json block in the record must be an object")
    return lines, first, last, data


def _write_record(
    path: str | Path, lines: list[str], first: int, last: int, data: dict[str, Any]
) -> None:
    newline = "\r\n" if lines[first - 1].endswith("\r\n") else "\n"
    body = (
        json.dumps(data, indent=2, ensure_ascii=False).replace("\n", newline) + newline
    )
    text = "".join(lines[:first]) + body + "".join(lines[last:])
    folder = os.path.dirname(os.path.abspath(path))
    temp = ""
    try:
        # Write beside the record, then swap it in, so a failure keeps the original.
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", newline="", dir=folder, delete=False
        ) as handle:
            temp = handle.name
            handle.write(text)
        os.replace(temp, path)
    except OSError:
        if temp:
            try:
                os.unlink(temp)
            except OSError:
                pass
        raise Refusal(f"cannot write the record {path}") from None


def _label(source: str) -> str:
    return {"numbers": LABEL_MEASURED, "estimate": LABEL_ESTIMATE}.get(
        source, LABEL_ACCOUNT
    )


def _is_number(value: object) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def _check_date(value: object, where: str) -> None:
    if not isinstance(value, str):
        raise Refusal(f"{where} needs a date like 2026-02-02")
    try:
        date.fromisoformat(value)
    except ValueError:
        raise Refusal(f"{where} needs a date like 2026-02-02") from None


def _validate(data: dict[str, Any]) -> None:
    """Refuse a record whose shape the script cannot rely on (one plain line)."""
    measures = data.get("measures", [])
    if not isinstance(measures, list):
        raise Refusal("the record's measures must be a list")
    names: set[str] = set()
    for m in measures:
        if not isinstance(m, dict) or not isinstance(m.get("name"), str):
            raise Refusal("every measure in the record needs a name")
        name = m["name"]
        if name in names:
            raise Refusal(f"the measure {name} appears twice in the record")
        names.add(name)
        if m.get("source") not in SOURCES:
            raise Refusal(
                f"the measure {name} needs a source of numbers, estimate or none"
            )
        for key in ("usual", "spread"):
            if m.get(key) is not None and not _is_number(m[key]):
                raise Refusal(f"the measure {name} has a {key} that is not a number")
    calls = data.get("calls", [])
    if not isinstance(calls, list):
        raise Refusal("the record's calls must be a list")
    ids: set[str] = set()
    for call in calls:
        if (
            not isinstance(call, dict)
            or not isinstance(call.get("id"), str)
            or not call["id"]
        ):
            raise Refusal("every call in the record needs an id")
        cid = call["id"]
        if cid in ids:
            raise Refusal(f"the call {cid} appears twice in the record")
        ids.add(cid)
        if not isinstance(call.get("measure"), str):
            raise Refusal(f"the call {cid} needs a measure")
        if call.get("direction") not in DIRECTIONS:
            raise Refusal(f"the call {cid} needs a direction of above or below")
        window = call.get("window", WINDOW)
        if not isinstance(window, int) or isinstance(window, bool) or window < 1:
            raise Refusal(f"the call {cid} needs a window of 1 or more periods")
        _check_date(call.get("written"), f"the call {cid}'s written date")
        if call.get("frozen") is True:
            if "window" not in call:
                raise Refusal(f"the frozen call {cid} lacks a window")
            if call.get("source") not in SOURCES:
                raise Refusal(f"the frozen call {cid} lacks a source")
            _check_date(
                call.get("frozen_on"), f"the frozen call {cid}'s frozen_on date"
            )
            for key in ("usual", "spread"):
                if call.get(key) is not None and not _is_number(call[key]):
                    raise Refusal(
                        f"the frozen call {cid} has a {key} that is not a number"
                    )
            if call["source"] != "none" and not _is_number(call.get("usual")):
                raise Refusal(f"the frozen call {cid} lacks a usual level")
    verdicts = data.get("verdicts", [])
    if not isinstance(verdicts, list):
        raise Refusal("the record's verdicts must be a list")
    by_id = {c["id"]: c for c in calls}
    judged: set[str] = set()
    for v in verdicts:
        if (
            not isinstance(v, dict)
            or not isinstance(v.get("call"), str)
            or v["call"] not in ids
        ):
            raise Refusal("every verdict in the record must name a call that exists")
        cid = v["call"]
        if cid in judged:
            raise Refusal(f"the record has two verdicts for the call {cid}")
        judged.add(cid)
        if v.get("verdict") not in VERDICTS or v.get("label") not in LABELS:
            raise Refusal(f"the verdict for call {cid} has an unknown word or label")
        call = by_id[cid]
        source = call.get("source") if call.get("frozen") is True else "none"
        if v["label"] != _label(str(source)):
            raise Refusal(
                f"the verdict for call {cid} must be labelled {_label(str(source))}"
                ", the label that fits where its level came from"
            )
        if v["label"] != LABEL_ACCOUNT and v["verdict"] != "waiting":
            periods = v.get("periods")
            window = call.get("window", WINDOW)
            if (
                not isinstance(periods, int)
                or isinstance(periods, bool)
                or periods < window
            ):
                raise Refusal(
                    f"the verdict for call {cid} says {v['verdict']} but has fewer "
                    f"than {window} periods, so it can only be waiting"
                )


def _check_frozen(data: dict[str, Any]) -> int:
    """Refuse if any frozen call was changed; return how many calls are frozen."""
    frozen = 0
    for call in data.get("calls", []):
        cid = call["id"]
        if call.get("frozen") is True:
            frozen += 1
            if not isinstance(call.get("hash"), str):
                raise Refusal(f"the call {cid} is marked frozen but has no hash")
            if call_hash(call) != call["hash"]:
                raise Refusal(f"the call {cid} was changed after it was frozen")
        elif "hash" in call:
            raise Refusal(f"the call {cid} has a hash but is not marked frozen")
    return frozen


def _load_checked(path: str | Path) -> tuple[list[str], int, int, dict[str, Any], int]:
    lines, first, last, data = _split_record(path)
    _validate(data)
    return lines, first, last, data, _check_frozen(data)


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------


def _emit(
    args: argparse.Namespace, data: dict[str, Any], text_lines: Sequence[str]
) -> None:
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        for line in text_lines:
            print(line)


def _fmt(x: float) -> str:
    if not math.isfinite(x):
        return str(x)
    return f"{x:.6g}" if x != int(x) or abs(x) >= 1e15 else f"{x:.1f}"


def cmd_usual(args: argparse.Namespace) -> int:
    series = _series(read_numbers(args.numbers), args.measure)
    if args.before:
        series = [(d, v) for d, v in series if d < args.before]
    got = usual([v for _, v in series])
    if got is None:
        raise Refusal(
            f"not enough periods for {args.measure}: found {len(series)}, "
            f"need at least {MIN_PERIODS} earlier periods"
        )
    level, spread = got
    gaps = find_gaps([d for d, _ in series])
    data = {
        "measure": args.measure,
        "level": level,
        "spread": spread,
        "periods": len(series),
        "first_period": series[0][0].isoformat(),
        "last_period": series[-1][0].isoformat(),
        "gaps": [[a.isoformat(), b.isoformat()] for a, b in gaps],
    }
    lines = [
        f"usual level of {args.measure}: {_fmt(level)}",
        f"spread (mean absolute deviation): {_fmt(spread)}",
        f"periods: {len(series)} ({data['first_period']} to {data['last_period']})",
        *_gap_lines(gaps),
    ]
    _emit(args, data, lines)
    return 0


def find_run(
    values: Sequence[float], fixed_level: float | None
) -> tuple[str, int, float, float | None] | None:
    """The longest run at the end of values, with the level it is judged against.

    For each size k from MIN_RUN up, the level is the usual level of the
    periods before the run (values[:-k], at least MIN_PERIODS of them), or
    `fixed_level` when given. The run is the last k periods, all strictly on
    one side. The search stops at the first size that fails. Returns
    (direction, length, level, spread of the periods before the run).
    """
    best: tuple[str, int, float, float | None] | None = None
    for size in range(MIN_RUN, len(values) + 1):
        base = usual(values[:-size])
        if fixed_level is None:
            if base is None:
                break
            level = base[0]
        else:
            level = fixed_level
        found = run_of(values[-size:], level)
        if found is None or found[1] != size:
            break
        best = (found[0], size, level, base[1] if base else None)
    return best


def cmd_run(args: argparse.Namespace) -> int:
    series = _series(read_numbers(args.numbers), args.measure)
    values = [v for _, v in series]
    if args.level is not None and not math.isfinite(args.level):
        raise Refusal("--level needs an ordinary number, not infinity or nan")
    if args.level is None and usual(values[:-MIN_RUN]) is None:
        raise Refusal(
            f"not enough periods for {args.measure}: need at least {MIN_PERIODS} "
            f"periods before a run of {MIN_RUN}, found {max(len(values) - MIN_RUN, 0)}"
        )
    found = find_run(values, args.level)
    gaps = find_gaps([d for d, _ in series])
    data: dict[str, Any] = {
        "measure": args.measure,
        "level": args.level,
        "spread": None,
        "direction": None,
        "length": 0,
        "spreads_away": None,
        "gaps": [[a.isoformat(), b.isoformat()] for a, b in gaps],
    }
    if found is None:
        lines = [
            f"no run for {args.measure}: the latest periods are not all on one side"
        ]
        lines[0] += (
            f" of {_fmt(args.level)}"
            if args.level is not None
            else " of the usual level"
        )
    else:
        direction, length, level, spread = found
        data.update(level=level, spread=spread, direction=direction, length=length)
        which = "the level" if args.level is not None else "the usual level"
        text = (
            f"run for {args.measure}: the last {length} periods are all "
            f"{direction} {which} {_fmt(level)}"
        )
        if spread:
            away = abs(_mean(values[-length:]) - level) / spread
            data["spreads_away"] = away
            text += f", on average {away:.1f} spreads away"
        lines = [text]
    _emit(args, data, [*lines, *_gap_lines(gaps)])
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    _, _, _, data, frozen = _load_checked(args.record)
    total = len(data.get("calls", []))
    out = {"ok": True, "calls": total, "frozen": frozen}
    _emit(args, out, [f"record ok: {total} calls, {frozen} frozen"])
    return 0


def cmd_freeze(args: argparse.Namespace) -> int:
    lines, first, last, data, _ = _load_checked(args.record)
    measures = {m["name"]: m for m in data.get("measures", [])}
    now = today()
    numbers: dict[str, list[tuple[date, float]]] | None = None
    done: list[str] = []
    for call in data.get("calls", []):
        if call.get("frozen") is True or call.get("ready") is not True:
            continue
        cid = call["id"]
        written = date.fromisoformat(call["written"])
        if written > now:
            raise Refusal(
                f"the call {cid} is dated {written}, which is after today ({now}); "
                "a call cannot be written in the future"
            )
        measure = measures.get(call["measure"])
        if measure is None:
            raise Refusal(
                f"the call {cid} names the measure {call['measure']}, "
                "which the record lacks"
            )
        source = measure["source"]
        level: float | None
        spread: float | None
        if source == "numbers":
            if args.numbers is None:
                raise Refusal(
                    f"the call {cid} needs your numbers file to freeze: its usual "
                    f"level for {call['measure']} is computed from numbers"
                )
            if numbers is None:
                numbers = read_numbers(args.numbers)
            if call["measure"] not in numbers:
                raise Refusal(
                    f"the numbers file has no column {call['measure']} "
                    f"for the call {cid}"
                )
            cutoff = max(written, now)
            earlier = [v for d, v in numbers[call["measure"]] if d < cutoff]
            got = usual(earlier)
            if got is None:
                raise Refusal(
                    f"the call {cid} cannot freeze: {call['measure']} has "
                    f"{len(earlier)} periods before {cutoff} and a usual level "
                    f"needs at least {MIN_PERIODS}; record an estimate instead"
                )
            level, spread = got
        elif source == "estimate":
            if not _is_number(measure.get("usual")):
                raise Refusal(
                    f"the measure {call['measure']} has no usual level yet, "
                    f"so the call {cid} cannot freeze"
                )
            level, spread = measure["usual"], measure.get("spread")
        else:
            level, spread = measure.get("usual"), measure.get("spread")
        call["window"] = call.get("window", WINDOW)
        call["usual"] = level
        call["spread"] = spread
        call["source"] = source
        call["frozen_on"] = now.isoformat()
        call["frozen"] = True
        call["hash"] = call_hash(call)
        done.append(cid)
    if done:
        _write_record(args.record, lines, first, last, data)
    _emit(
        args,
        {"frozen": done},
        [f"frozen: {', '.join(done)}" if done else "nothing to freeze"],
    )
    return 0


def cmd_judge(args: argparse.Namespace) -> int:
    lines, first, last, data, _ = _load_checked(args.record)
    calls = data.get("calls", [])
    needs = [
        c
        for c in calls
        if c.get("frozen") is True and c["source"] in ("numbers", "estimate")
    ]
    numbers: dict[str, list[tuple[date, float]]] = {}
    if args.numbers is not None:
        numbers = read_numbers(args.numbers)
    elif needs:
        raise Refusal(
            f"the call {needs[0]['id']} needs your numbers file to be judged; "
            "give judge the numbers file after the record"
        )
    old = {v["call"]: v for v in data.get("verdicts", [])}
    entries: list[dict[str, Any]] = []
    account: list[str] = []
    waiting_account: list[str] = []
    notes: list[str] = []
    for call in calls:
        cid = call["id"]
        if call.get("frozen") is not True or call["source"] == "none":
            # By your account: written by the person, kept exactly as written.
            if cid in old:
                entries.append(old[cid])
                state = "" if call.get("frozen") is True else ", call not frozen"
                account.append(
                    f"{cid}: {old[cid]['verdict']} (by your account{state}, "
                    "kept as written)"
                )
            elif call.get("frozen") is True:
                waiting_account.append(cid)
            continue
        if call["measure"] not in numbers:
            raise Refusal(
                f"the numbers file has no column {call['measure']} for the call {cid}"
            )
        series = numbers[call["measure"]]
        start = max(
            date.fromisoformat(call["written"]), date.fromisoformat(call["frozen_on"])
        )
        window = [(d, v) for d, v in series if d >= start][: call["window"]]
        later = [v for _, v in window]
        word = verdict(call["usual"], call["direction"], later, call["window"])
        entry: dict[str, Any] = {
            "call": cid,
            "verdict": word,
            "label": _label(call["source"]),
            "mean": _mean(later[: call["window"]]) if later else None,
            "periods": len(later),
            "last_period": window[-1][0].isoformat() if window else None,
        }
        entries.append(entry)
        win_dates = [d for d, _ in window]
        for a, b in find_gaps(win_dates, [d for d, _ in series]):
            notes.append(
                f"{cid}: gap between {a} and {b} inside the window "
                "(nothing was filled in)"
            )
    data["verdicts"] = entries
    _write_record(args.record, lines, first, last, data)

    card: dict[str, dict[str, int]] = {
        "measured": {"held": 0, "missed": 0, "waiting": 0},
        "estimate": {"held": 0, "missed": 0, "waiting": 0},
        "account": {"held": 0, "missed": 0, "waiting": 0},
    }
    group = {
        LABEL_MEASURED: "measured",
        LABEL_ESTIMATE: "estimate",
        LABEL_ACCOUNT: "account",
    }
    for e in entries:
        card[group[e["label"]]][e["verdict"]] += 1
    m = card["measured"]
    decided = m["held"] + m["missed"]
    share = m["held"] / decided if decided else None
    out = {
        "verdicts": entries,
        "scorecard": card,
        "share_held": share,
        "waiting_by_account": waiting_account,
        "notes": notes,
    }
    text = [
        f"{e['call']}: {e['verdict']} ({e['label']})"
        for e in entries
        if e["label"] != LABEL_ACCOUNT
    ]
    if not entries and not waiting_account:
        text.append("no frozen calls to judge")
    if share is None:
        text.append(
            f"scorecard (measured only): nothing decided yet, {m['waiting']} waiting"
        )
    else:
        text.append(
            f"scorecard (measured only): {m['held']} held of {decided} decided "
            f"({share:.0%}), {m['waiting']} waiting"
        )
    for key, name in (("estimate", LABEL_ESTIMATE), ("account", LABEL_ACCOUNT)):
        c = card[key]
        if sum(c.values()):
            text.append(
                f"apart, {name} (not in the scorecard): "
                f"{c['held']} held, {c['missed']} missed, {c['waiting']} waiting"
            )
    text.extend(account)
    text.extend(
        f"{cid}: waiting (by your account, not yet reported)" for cid in waiting_account
    )
    text.extend(notes)
    _emit(args, out, text)
    return 0


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        print(f"usage error: {message} (try --help)", file=sys.stderr)
        raise SystemExit(2)


def _iso_date(text: str) -> date:
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"{text!r} is not a date like 2026-02-02"
        ) from None


def _parser() -> argparse.ArgumentParser:
    parser = _Parser(
        prog="rehearse.py",
        description="Usual levels, runs and verdicts for your own numbers.",
    )
    sub = parser.add_subparsers(dest="command", required=True, parser_class=_Parser)

    def add(name: str, help_: str) -> argparse.ArgumentParser:
        p = sub.add_parser(name, help=help_)
        p.add_argument(
            "--json", action="store_true", help="print JSON instead of plain lines"
        )
        return p

    p = add("usual", "usual level and spread of a measure")
    p.add_argument("numbers")
    p.add_argument("measure")
    p.add_argument(
        "--before",
        type=_iso_date,
        help="only periods strictly before this date (like 2026-02-02)",
    )
    p.set_defaults(func=cmd_usual)

    p = add("run", "is there a run above or below the usual level now")
    p.add_argument("numbers")
    p.add_argument("measure")
    p.add_argument(
        "--level", type=float, help="use this level instead of computing one"
    )
    p.set_defaults(func=cmd_run)

    p = add("freeze", "freeze the calls the record marks ready")
    p.add_argument("record")
    p.add_argument(
        "numbers",
        nargs="?",
        help="your numbers, needed for a measure whose source is numbers",
    )
    p.set_defaults(func=cmd_freeze)

    p = add("judge", "judge every frozen call against new numbers")
    p.add_argument("record")
    p.add_argument(
        "numbers",
        nargs="?",
        help="your numbers, needed when a frozen call uses numbers or an estimate",
    )
    p.set_defaults(func=cmd_judge)

    p = add("check", "check the record and its frozen calls")
    p.add_argument("record")
    p.set_defaults(func=cmd_check)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    try:
        args = _parser().parse_args(argv)
    except SystemExit as stop:
        # argparse exits 0 for --help; anything else is bad usage
        return 0 if stop.code in (0, None) else 2
    try:
        code: int = args.func(args)
        return code
    except Refusal as why:
        print(str(why), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
