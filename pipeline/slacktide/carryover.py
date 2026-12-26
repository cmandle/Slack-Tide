"""Keep a failing source's last good listings (decision 19).

Until 2026-12-26 a source that raised in a run was simply absent from it, so its series left
data/events.json and the site until a later run succeeded. That day dnrt.org answered one request
with a web page in place of its JSON and twelve published walks came down; the next run, three
minutes later, was clean.

Now a primary source that errors keeps the series the last run had for it. They are read back
from the previous data/events.json, trimmed to the dates a fetch would still return, and go
through approval.apply with everything else, so a decision or an edit made while the source is
down still lands. Each carried record says so: `carried_from` is the time of the last run that
read it from the source, and a run that reads the source again writes it back to "".

The limit is config.CARRY_OVER_DAYS, counted from that last good read. It is enforced from the
records themselves, so it holds even if the run report is lost. Past it the series are dropped,
as they were at once before.

Check sources are not carried. Nothing of theirs is published, so nothing leaves the site, and
their rows are not kept anywhere to carry. The coverage check then covers only the check sources
that answered, which it says itself (`check_towns`). The other direction did need care: the
check compares against the primary rows, so a carried source's series are handed to it as rows
(`as_rows`), or everything the failed source covers would show up as missed for that run.

What the run report records is `failing`, one entry per source in `errors`:

    since          when this run of failures began (the first failed run's time)
    runs           failed runs in a row, this one included
    last_good      the last run that read the source; null when none is known
    carried_over   how many series were kept from that run (0 when none)
    carried_approved  how many of those are published
    carried_until  when the limit runs out
    not_carried    why nothing was kept, when nothing was: one of the reasons below
"""
from __future__ import annotations
import json
from dataclasses import fields
from datetime import datetime, timedelta
from pathlib import Path
from .config import CARRY_OVER_DAYS
from .models import Occurrence, Series
from .series import _cadence

# The day's grace every fetch gives (Connector.in_window), so a carried series keeps exactly
# the dates a successful fetch of an unchanged calendar would have returned, and an event that
# is under way stays on the Today page.
GRACE = timedelta(days=1)

CHECK = "check source"
EXPIRED = "past the limit"
NOTHING = "no earlier listings"
ALL_PAST = "all dates past"
UNREADABLE = "unreadable"

_SERIES_FIELDS = {f.name for f in fields(Series)}


def previous(data_dir: Path) -> tuple[dict, dict]:
    """(events, report) as the last run left them in data/. A file that is missing or cannot be
    read is {}: there is then nothing to carry, which is where every checkout starts."""
    out = []
    for name in ("events.json", "run-report.json"):
        try:
            d = json.loads((data_dir / name).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = {}
        out.append(d if isinstance(d, dict) else {})
    return out[0], out[1]


def _when(value) -> datetime | None:
    """A timestamp as the pipeline writes them, or None for anything else."""
    try:
        d = datetime.fromisoformat(str(value))
    except ValueError:
        return None
    return d if d.tzinfo else None


def _restore(record: dict, now: datetime, last_good: str) -> Series | None:
    """One series of the last run with the dates a fetch would still return, or None when
    every date has passed. The first and last start, the count and the cadence are worked out
    again from what is left, as collapse() would from a fresh read."""
    dated = sorted(((datetime.fromisoformat(o["start"]), o) for o in record.get("occurrences") or []),
                   key=lambda pair: pair[0])
    dated = [(start, o) for start, o in dated if start >= now - GRACE]
    if not dated:
        return None
    starts = [start for start, _ in dated]
    cadence, weekday = _cadence(starts)
    kept = {k: v for k, v in record.items() if k in _SERIES_FIELDS}
    kept.update(occurrences=[o for _, o in dated], first_start=starts[0], last_start=starts[-1],
                count=len(dated), cadence=cadence, weekday=weekday, carried_from=last_good)
    return Series(**kept)


def carry(errors: dict[str, str], sources: dict[str, dict], prev_events: dict, prev_report: dict,
          now: datetime) -> tuple[list[Series], dict[str, dict]]:
    """(the series to keep, the report's `failing` map) for the sources that raised in this run.

    `errors` is the run's id-to-message map, `sources` the registry by id, `prev_events` and
    `prev_report` what `previous()` read, `now` this run's time. The series come back as Series
    objects carrying the approval state and edits they had; the caller adds them to what it
    collapsed and runs approval.apply over the lot."""
    limit = timedelta(days=CARRY_OVER_DAYS)
    was_failing = prev_report.get("failing") or {}
    read_last_run = prev_report.get("sources") or {}
    by_source: dict[str, list[dict]] = {}
    for record in prev_events.get("series") or []:
        if isinstance(record, dict):
            by_source.setdefault(record.get("source_id"), []).append(record)

    carried: list[Series] = []
    failing: dict[str, dict] = {}
    for sid in errors:
        was = was_failing.get(sid) if isinstance(was_failing.get(sid), dict) else {}
        records = by_source.get(sid, [])
        # When the source was last read: what its records say if they were carried already, then
        # what the last report said, then the last run itself if that run read it.
        last_good = (next((r["carried_from"] for r in records if r.get("carried_from")), "")
                     or was.get("last_good")
                     or (prev_events.get("generated_at") if records or sid in read_last_run else ""))
        read = _when(last_good)
        if records and not read:
            # Records with no time to go by are dated from now, so the limit still runs out.
            last_good, read = now.isoformat(), now
        entry = {"since": was.get("since") or now.isoformat(),
                 "runs": (was.get("runs") if isinstance(was.get("runs"), int) else 0) + 1,
                 "last_good": last_good if read else None, "carried_over": 0}
        failing[sid] = entry
        if sources.get(sid, {}).get("role") == "check":
            entry["not_carried"] = CHECK
        elif read and now - read > limit:
            entry["not_carried"] = EXPIRED
        elif not records:
            entry["not_carried"] = NOTHING
        else:
            # The carry-over is a safety net: it must never be why a run fails.
            try:
                kept = [s for s in (_restore(r, now, last_good) for r in records) if s]
            except Exception as e:
                entry["not_carried"] = f"{UNREADABLE}: {type(e).__name__}: {e}"
                continue
            if not kept:
                entry["not_carried"] = ALL_PAST
                continue
            carried.extend(kept)
            entry.update(carried_over=len(kept), carried_approved=0,
                         carried_until=(read + limit).isoformat())
    return carried, failing


def count_approved(failing: dict[str, dict], carried: list[Series]) -> None:
    """Fill in `carried_approved` once approval.apply has run over the carried series."""
    for s in carried:
        if s.approval == "approved":
            failing[s.source_id]["carried_approved"] += 1


def as_rows(carried: list[Series]) -> list[Occurrence]:
    """The carried series as occurrences, for reconcile() only: one row per date, under the
    source's own title, venue and town (the approver's edits are for the site, not for matching
    against a check source). The series' one title stands for every date, which is all the
    record keeps."""
    rows: list[Occurrence] = []
    for s in carried:
        own = s.original or {}
        title, venue, town = (own.get(k, getattr(s, k)) for k in ("title", "venue", "town"))
        for o in s.occurrences:
            rows.append(Occurrence(
                source_id=s.source_id, source_uid=f"{s.id}:{o['start']}", title=title,
                start=datetime.fromisoformat(o["start"]), end=None, all_day=bool(o.get("all_day")),
                venue_raw=venue, town=town, url=s.url, venue=venue, category=s.category))
    return rows
