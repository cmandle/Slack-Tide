"""Decision 19: a source that fails in a run keeps the series the last good run read from it,
with their approval state, for config.CARRY_OVER_DAYS after that last good read; the run report
says so, and the Runs tab and the Sunday review issue show it; and a source that raises gets one
more try in the same run."""
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from zoneinfo import ZoneInfo
from slacktide import approval, build, carryover, cli, config
from slacktide.models import Occurrence, Series
from slacktide.reconcile import reconcile

TZ = ZoneInfo("America/New_York")
NOW = datetime(2098, 12, 31, 17, 0, tzinfo=timezone.utc)   # noon Eastern, a Wednesday
LAST_RUN = NOW - timedelta(hours=12)
WEEK = timedelta(days=config.CARRY_OVER_DAYS)
SOURCES = {"dnrt": {"id": "dnrt", "role": "primary"}, "zeiterion": {"id": "zeiterion", "role": "primary", "review": "auto"},
           "explore": {"id": "explore", "role": "check"}}
BOOM = {"dnrt": "JSONDecodeError: Expecting property name enclosed in double quotes: line 2 column 11 (char 12)"}


def record(sid, days, source="dnrt", status="approved", title="", **more) -> dict:
    """A series as the last run wrote it to events.json: one date per entry in `days`, counted
    from NOW, with the cadence and count the run would have worked out from all of them."""
    starts = [(NOW + timedelta(days=d)).astimezone(TZ) for d in days]
    cadence, weekday = carryover._cadence(starts)
    s = Series(id=sid, title=title or sid, venue="Destruction Brook Woods", town="Dartmouth", category="Active",
               source_id=source, url=f"https://example.org/{sid}", cost="Free", first_start=starts[0],
               last_start=starts[-1], count=len(starts), cadence=cadence, weekday=weekday,
               occurrences=[{"start": t.isoformat(), "end": None, "all_day": False} for t in starts],
               summary="A walk.", categories=["Active"], approval=status,
               decided_by="" if status == "pending" else "luke")
    return {**s.to_dict(), **more}


def events(*records, at=LAST_RUN) -> dict:
    return {"generated_at": at.isoformat(), "series_count": len(records), "series": list(records)}


READ_LAST_RUN = {"sources": {"dnrt": {"rows": 9, "seconds": 0.3}, "zeiterion": {"rows": 1, "seconds": 0.3}}, "errors": {}}


def test_a_failed_source_keeps_its_series_their_approval_and_only_the_dates_still_to_come():
    prev = events(
        record("weekly", [-14, -7, 7, 14, 21]),
        record("today", [-0.25], status="pending"),              # began six hours ago: a fetch would still return it
        record("two-dates", [-3, 5], status="rejected"),
        record("over", [-2]),                                    # every date has passed
        record("edited", [4], title="Better title", edits={"title": "Better title"}, original={"title": "RAW WALK TITLE"},
               edited_by="luke", edited_on="2098-12-20"),
        record("hamlet", [3], source="zeiterion"),               # another source, read as usual in this run
    )
    carried, failing = carryover.carry(BOOM, SOURCES, prev, READ_LAST_RUN, NOW)
    by_id = {s.id: s for s in carried}
    assert set(by_id) == {"weekly", "today", "two-dates", "edited"}
    assert all(isinstance(s, Series) and s.source_id == "dnrt" and s.carried_from == LAST_RUN.isoformat() for s in carried)

    # Past dates are dropped and the series is described again by what is left.
    w = by_id["weekly"]
    assert [o["start"] for o in w.occurrences] == [(NOW + timedelta(days=d)).astimezone(TZ).isoformat() for d in (7, 14, 21)]
    assert (w.count, w.cadence, w.weekday) == (3, "weekly", 2)
    assert w.first_start == NOW + timedelta(days=7) and w.last_start == NOW + timedelta(days=21)
    two = by_id["two-dates"]
    assert (two.count, two.cadence, two.weekday) == (1, "once", None) and two.first_start == NOW + timedelta(days=5)
    assert by_id["today"].count == 1

    # The approval state comes with them, and the edits.
    assert (w.approval, w.decided_by) == ("approved", "luke")
    assert by_id["today"].approval == "pending" and two.approval == "rejected"
    e = by_id["edited"]
    assert e.title == "Better title" and e.original == {"title": "RAW WALK TITLE"} and e.edited_by == "luke"

    assert failing == {"dnrt": {"since": NOW.isoformat(), "runs": 1, "last_good": LAST_RUN.isoformat(),
                                "carried_over": 4, "carried_approved": 0, "carried_until": (LAST_RUN + WEEK).isoformat()}}

    # They go through approval.apply like everything read in the run, so a decision made while
    # the source is down lands, and an entry's edits are laid over the carried record again.
    decisions = {"weekly": {"id": "weekly", "status": "approved", "by": "luke"},
                 "today": {"id": "today", "status": "approved", "by": "coco"},
                 "two-dates": {"id": "two-dates", "status": "rejected", "by": "luke"},
                 "edited": {"id": "edited", "status": "approved", "by": "luke", "date": "2098-12-20", "edits": {"title": "Better title"}}}
    counts = approval.apply(carried, decisions, SOURCES)
    assert dict(counts) == {"approved": 3, "rejected": 1}
    assert (by_id["today"].approval, by_id["today"].decided_by) == ("approved", "coco")
    assert e.title == "Better title" and e.original == {"title": "RAW WALK TITLE"} and e.id == "edited"
    carryover.count_approved(failing, carried)
    assert failing["dnrt"]["carried_approved"] == 3
    assert w.to_dict()["carried_from"] == LAST_RUN.isoformat() and w.to_dict()["first_start"] == w.occurrences[0]["start"]


def test_a_failed_source_with_no_earlier_data_carries_nothing(tmp_path):
    # A first checkout: no data/ files at all, or files that cannot be read.
    assert carryover.previous(tmp_path) == ({}, {})
    (tmp_path / "events.json").write_text("<!doctype html>", encoding="utf-8")
    (tmp_path / "run-report.json").write_text("[1, 2]", encoding="utf-8")
    assert carryover.previous(tmp_path) == ({}, {})
    carried, failing = carryover.carry(BOOM, SOURCES, {}, {}, NOW)
    assert carried == []
    assert failing == {"dnrt": {"since": NOW.isoformat(), "runs": 1, "last_good": None, "carried_over": 0,
                                "not_carried": carryover.NOTHING}}

    # The last run read it and it had nothing: the last good read is known, there is nothing to keep.
    carried, failing = carryover.carry(BOOM, SOURCES, events(record("hamlet", [3], source="zeiterion")), READ_LAST_RUN, NOW)
    assert carried == [] and failing["dnrt"]["not_carried"] == carryover.NOTHING
    assert failing["dnrt"]["last_good"] == LAST_RUN.isoformat()

    # It had listings, and every one of them is over.
    carried, failing = carryover.carry(BOOM, SOURCES, events(record("over", [-9, -2])), READ_LAST_RUN, NOW)
    assert carried == [] and failing["dnrt"]["not_carried"] == carryover.ALL_PAST and failing["dnrt"]["carried_over"] == 0

    # A record the carry-over cannot read is reported, not raised: the run goes on.
    bad = record("bad", [3]); bad["occurrences"] = [{"start": "next Tuesday"}]
    carried, failing = carryover.carry(BOOM, SOURCES, events(bad), READ_LAST_RUN, NOW)
    assert carried == [] and failing["dnrt"]["not_carried"].startswith(carryover.UNREADABLE + ": ValueError")


def test_a_source_failing_past_the_limit_is_dropped(monkeypatch):
    def state(last_good, runs=5):
        """The data/ of a run in which the source had already failed `runs` times."""
        since = last_good + timedelta(hours=12)
        prev = events(record("walk", [3], carried_from=last_good.isoformat()), record("hamlet", [3], source="zeiterion"))
        report = {"sources": {"zeiterion": {"rows": 1, "seconds": 0.3}}, "errors": dict(BOOM),
                  "failing": {"dnrt": {"since": since.isoformat(), "runs": runs, "last_good": last_good.isoformat(),
                                       "carried_over": 1, "carried_approved": 1,
                                       "carried_until": (last_good + WEEK).isoformat()}}}
        return prev, report, since

    # Still failing three days on: the streak goes on from where it began, and the records keep
    # the time of the last good read, not the time of the failed run they were last written in.
    good = NOW - timedelta(days=3)
    prev, report, since = state(good)
    carried, failing = carryover.carry(BOOM, SOURCES, prev, report, NOW)
    assert [s.id for s in carried] == ["walk"] and carried[0].carried_from == good.isoformat()
    assert failing["dnrt"] == {"since": since.isoformat(), "runs": 6, "last_good": good.isoformat(), "carried_over": 1,
                               "carried_approved": 0, "carried_until": (good + WEEK).isoformat()}

    # To the day it is kept; a minute past the limit it is not.
    prev, report, _ = state(NOW - WEEK)
    assert len(carryover.carry(BOOM, SOURCES, prev, report, NOW)[0]) == 1
    gone = NOW - WEEK - timedelta(minutes=1)
    prev, report, since = state(gone)
    carried, failing = carryover.carry(BOOM, SOURCES, prev, report, NOW)
    assert carried == []
    assert failing["dnrt"] == {"since": since.isoformat(), "runs": 6, "last_good": gone.isoformat(), "carried_over": 0,
                               "not_carried": carryover.EXPIRED}

    # The limit holds from the records alone, should the run report be lost.
    carried, failing = carryover.carry(BOOM, SOURCES, prev, {}, NOW)
    assert carried == [] and failing["dnrt"]["not_carried"] == carryover.EXPIRED and failing["dnrt"]["runs"] == 1

    # Once its series are out of events.json the report still says why, and since when.
    after = {**report, "failing": failing}
    carried, failing = carryover.carry(BOOM, SOURCES, events(record("hamlet", [3], source="zeiterion")), after, NOW + timedelta(hours=12))
    assert carried == [] and failing["dnrt"]["not_carried"] == carryover.EXPIRED
    assert failing["dnrt"]["runs"] == 2 and failing["dnrt"]["last_good"] == gone.isoformat()

    # The limit is the one constant.
    monkeypatch.setattr(carryover, "CARRY_OVER_DAYS", 2)
    prev, report, _ = state(NOW - timedelta(days=3))
    assert carryover.carry(BOOM, SOURCES, prev, report, NOW)[1]["dnrt"]["not_carried"] == carryover.EXPIRED

    # Records with no time to go by are dated from this run, so their limit still runs out.
    monkeypatch.setattr(carryover, "CARRY_OVER_DAYS", config.CARRY_OVER_DAYS)
    undated = {"series": [record("walk", [3])]}
    carried, failing = carryover.carry(BOOM, SOURCES, undated, {}, NOW)
    assert carried[0].carried_from == NOW.isoformat() and failing["dnrt"]["carried_until"] == (NOW + WEEK).isoformat()


def test_check_sources_are_not_carried_and_the_coverage_check_counts_carried_series():
    # A failed check source: nothing of its is published, so nothing is kept.
    carried, failing = carryover.carry({"explore": "ConnectionError: reset"}, SOURCES,
                                       events(record("walk", [3])), {"sources": {"explore": {"rows": 141, "seconds": 3.2}}}, NOW)
    assert carried == [] and failing["explore"]["not_carried"] == carryover.CHECK and failing["explore"]["carried_over"] == 0

    # A failed primary source: its carried series stand in for its rows in the coverage check,
    # under the source's own title, so what it covers is not listed as missed for the run.
    prev = events(record("walk", [3, 10], title="Better title", edits={"title": "Better title"}, original={"title": "New Year walk"}))
    carried, _ = carryover.carry(BOOM, SOURCES, prev, READ_LAST_RUN, NOW)
    rows = carryover.as_rows(carried)
    assert [(r.source_id, r.title, r.town, r.venue) for r in rows] == [("dnrt", "New Year walk", "Dartmouth", "Destruction Brook Woods")] * 2
    check = [Occurrence(source_id="explore", source_uid=str(d), title="New Year Walk", start=(NOW + timedelta(days=d)).astimezone(TZ),
                        end=None, all_day=False, venue_raw="", town="Dartmouth", url="", venue="DNRT") for d in (3, 10)]
    with_carried, without = reconcile(rows, check), reconcile([], check)
    assert (with_carried["check_matched"], with_carried["check_missed_series"]) == (2, 0)
    assert (without["check_matched"], without["check_missed_series"]) == (0, 1)


# ---------------------------------------------------------------- the retry

def occ(source, title, when, town="Dartmouth", venue="Destruction Brook Woods"):
    return Occurrence(source_id=source, source_uid=f"{title}|{when.isoformat()}", title=title, start=when.astimezone(TZ),
                      end=None, all_day=False, venue_raw=venue, town=town, url=f"https://example.org/{source}",
                      venue=venue, category="Active")


def test_a_source_that_raises_is_tried_once_more_after_one_pause(monkeypatch):
    calls, sleeps = [], []
    answers = {"flaky": [ValueError("no JSON object in response"), "rows"], "good": ["rows"],
               "down": [ConnectionError("reset"), ConnectionError("reset again")], "check": [TimeoutError("slow"), "rows"]}

    class Fake:
        def __init__(self, source, **kw):
            self.source, self.kw = source, kw
        def fetch(self):
            sid = self.source["id"]
            calls.append((sid, self.kw))
            answer = answers[sid].pop(0)
            if isinstance(answer, Exception):
                raise answer
            return [occ(sid, f"Walk from {sid}", NOW + timedelta(days=3))]

    monkeypatch.setattr(cli, "for_source", Fake)
    registry = [{"id": "flaky", "kind": "tribe"}, {"id": "off", "kind": "tribe", "enabled": False}, {"id": "good", "kind": "tribe"},
                {"id": "down", "kind": "html"}, {"id": "check", "kind": "tribe", "role": "check"}]
    primary, check, errors, timings, retried = cli._ingest(registry, sleep=sleeps.append)
    assert [o.source_id for o in primary] == ["flaky", "good"] and [o.source_id for o in check] == ["check"]   # registry order
    assert errors == {"down": "ConnectionError: reset again"}
    assert retried == {"flaky": "ValueError: no JSON object in response", "check": "TimeoutError: slow"}
    assert sleeps == [config.RETRY_PAUSE_SECONDS]                 # one pause for the run, not one per source
    assert [c[0] for c in calls] == ["flaky", "good", "down", "check", "flaky", "down", "check"]
    assert all(kw == {} for _, kw in calls[:4])                   # the first try may read the development cache
    assert all(kw == {"cache": False} for _, kw in calls[4:])     # the second never does: the bad answer may be in it
    assert set(timings) == {"flaky", "good", "check"} and timings["flaky"]["rows"] == 1

    # A run in which every source answers does not wait.
    answers.update(good=["rows"]); sleeps.clear()
    primary, check, errors, timings, retried = cli._ingest([{"id": "good", "kind": "tribe"}], sleep=sleeps.append)
    assert len(primary) == 1 and errors == {} and retried == {} and sleeps == []


# ---------------------------------------------------------------- the run, its report and the Runs tab

T0 = NOW
REGISTRY = [{"id": "explore", "kind": "tribe", "role": "check", "enabled": True},
            {"id": "dnrt", "kind": "tribe", "role": "primary", "enabled": True},
            {"id": "zeiterion", "kind": "html", "role": "primary", "enabled": True, "review": "auto"}]


def dnrt_rows():
    return [occ("dnrt", "Winter walk", T0 + timedelta(days=2)), occ("dnrt", "Winter walk", T0 + timedelta(days=9)),
            occ("dnrt", "Owl prowl", T0 + timedelta(hours=6)), occ("dnrt", "Spring walk", T0 + timedelta(days=20))]

def zeiterion_rows():
    return [occ("zeiterion", "Hamlet", T0 + timedelta(days=30), town="New Bedford", venue="The Zeiterion")]

def explore_rows():
    return [occ("explore", "Winter Walk", T0 + timedelta(days=9), venue="DNRT")]


def run_at(monkeypatch, tmp_path, when, primary, check, errors, decisions, retried=None):
    """One `slacktide run` at `when` with the fetch replaced: returns (events, pending, report)."""
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return when.astimezone(tz) if tz else when
    timings = {sid: {"rows": 1, "seconds": 0.1} for sid in {o.source_id for o in primary + check}}
    monkeypatch.setattr(cli, "datetime", Clock)
    monkeypatch.setattr(cli, "DATA", tmp_path)
    monkeypatch.setattr(cli, "load_sources", lambda: REGISTRY)
    monkeypatch.setattr(cli, "fetch_tide", lambda quiet=False: None)
    monkeypatch.setattr(cli, "_ingest", lambda sources, no_cache=False: (primary, check, errors, timings, retried or {}))
    monkeypatch.setattr(approval, "load", lambda: decisions)
    assert cli.cmd_run(SimpleNamespace(no_cache=True)) == 0
    return [json.loads((tmp_path / name).read_text(encoding="utf-8")) for name in ("events.json", "pending.json", "run-report.json")]


def test_run_report_and_runs_tab_across_a_failure_the_limit_and_a_recovery(monkeypatch, tmp_path):
    # A good run: nothing is failing and nothing is carried.
    ev, pend, report = run_at(monkeypatch, tmp_path, T0, dnrt_rows() + zeiterion_rows(), explore_rows(), {}, {})
    ids = {s["title"]: s["id"] for s in ev["series"]}
    assert set(ids) == {"Winter walk", "Owl prowl", "Spring walk", "Hamlet"}
    assert (report["errors"], report["failing"], report["retried"], report["carried_series"]) == ({}, {}, {}, 0)
    assert all(s["carried_from"] == "" for s in ev["series"]) and report["reconcile"]["check_matched"] == 1
    luke = {ids["Winter walk"]: {"id": ids["Winter walk"], "status": "approved", "by": "luke"}}

    # Twelve hours on DNRT fails. Its three series stay, approved and pending as they were, and
    # the report says which source, how many series, from when and until when.
    t1 = T0 + timedelta(hours=12)
    ev, pend, report = run_at(monkeypatch, tmp_path, t1, zeiterion_rows(), explore_rows(), dict(BOOM), luke)
    assert report["errors"] == BOOM
    assert report["failing"] == {"dnrt": {"since": t1.isoformat(), "runs": 1, "last_good": T0.isoformat(), "carried_over": 3,
                                          "carried_approved": 1, "carried_until": (T0 + WEEK).isoformat()}}
    assert (report["carried_series"], report["series"], report["primary_rows"]) == (3, 4, 1)
    assert report["approval"] == {"approved": 2, "pending": 2} and report["by_town"] == {"Dartmouth": 3, "New Bedford": 1}
    assert report["reconcile"]["check_matched"] == 1 and report["reconcile"]["check_missed_series"] == 0
    by_title = {s["title"]: s for s in ev["series"]}
    assert ev["generated_at"] == t1.isoformat() and ev["series_count"] == 4 and set(by_title) == set(ids)
    assert {t: s["id"] for t, s in by_title.items()} == ids
    assert by_title["Winter walk"]["approval"] == "approved" and by_title["Winter walk"]["decided_by"] == "luke"
    assert by_title["Owl prowl"]["approval"] == "pending" and by_title["Owl prowl"]["count"] == 1   # began six hours ago
    assert all(by_title[t]["carried_from"] == T0.isoformat() for t in ("Winter walk", "Owl prowl", "Spring walk"))
    assert by_title["Hamlet"]["carried_from"] == "" and by_title["Hamlet"]["decided_by"] == "source trust"
    assert pend["pending_count"] == 2 and {r["title"] for r in pend["series"]} == {"Owl prowl", "Spring walk"}

    runs = build.admin_runs(report)
    assert "<th>Failing since</th><th>Its listings</th>" in runs and "JSONDecodeError" in runs
    assert "<td>Thu Jan 1, 12:00 AM</td>" in runs                # since, in Eastern time; one run, so no streak line
    assert ("3 series carried over from the last good run, Wed Dec 31, 12:00 PM; 1 of them published. "
            "Kept until Wed Jan 7, 12:00 PM if it keeps failing.") in runs
    assert "failed runs in a row" not in runs and "second try" not in runs and "—" not in runs

    # Three and a half days on it is still failing, the check source with it. Past dates have
    # gone, a decision made meanwhile has landed, and the last good read has not moved.
    t2 = T0 + timedelta(days=3, hours=12)
    luke[ids["Spring walk"]] = {"id": ids["Spring walk"], "status": "approved", "by": "luke"}
    ev, pend, report = run_at(monkeypatch, tmp_path, t2, zeiterion_rows(), [],
                              {"explore": "ConnectionError: reset", **BOOM}, luke)
    by_title = {s["title"]: s for s in ev["series"]}
    assert set(by_title) == {"Winter walk", "Spring walk", "Hamlet"}
    assert (by_title["Winter walk"]["count"], by_title["Winter walk"]["cadence"]) == (1, "once")
    assert by_title["Winter walk"]["first_start"] == (T0 + timedelta(days=9)).astimezone(TZ).isoformat()
    assert by_title["Spring walk"]["approval"] == "approved" and by_title["Spring walk"]["carried_from"] == T0.isoformat()
    assert report["failing"]["dnrt"] == {"since": t1.isoformat(), "runs": 2, "last_good": T0.isoformat(), "carried_over": 2,
                                         "carried_approved": 2, "carried_until": (T0 + WEEK).isoformat()}
    assert report["failing"]["explore"]["not_carried"] == carryover.CHECK and report["reconcile"] is None
    assert report["carried_series"] == 2 and pend["pending_count"] == 0
    runs = build.admin_runs(report)
    assert '<span class="sub">2 failed runs in a row</span>' in runs and "A check source, so nothing to carry over: its rows are never published." in runs

    # Past the limit the series come down, and the report says why.
    t3 = T0 + WEEK + timedelta(hours=1)
    ev, pend, report = run_at(monkeypatch, tmp_path, t3, zeiterion_rows(), explore_rows(), dict(BOOM), luke)
    assert [s["title"] for s in ev["series"]] == ["Hamlet"] and report["carried_series"] == 0 and report["series"] == 1
    assert report["failing"] == {"dnrt": {"since": t1.isoformat(), "runs": 3, "last_good": T0.isoformat(), "carried_over": 0,
                                          "not_carried": carryover.EXPIRED}}
    assert report["reconcile"]["check_missed_series"] == 1       # no longer carried, so honestly missed
    ev, pend, report = run_at(monkeypatch, tmp_path, t3 + timedelta(hours=12), zeiterion_rows(), explore_rows(), dict(BOOM), luke)
    assert report["failing"]["dnrt"]["runs"] == 4 and report["failing"]["dnrt"]["not_carried"] == carryover.EXPIRED
    runs = build.admin_runs(report)
    assert f"Not carried over: last read Wed Dec 31, 12:00 PM, more than {config.CARRY_OVER_DAYS} days ago. Its listings are off the site." in runs

    # The source answers again, on the second try: read fresh, nothing failing, nothing carried.
    t5 = t3 + timedelta(days=1)
    back = [occ("dnrt", "Winter walk", T0 + timedelta(days=9)), occ("dnrt", "Spring walk", T0 + timedelta(days=20))]
    ev, pend, report = run_at(monkeypatch, tmp_path, t5, back + zeiterion_rows(), explore_rows(), {}, luke, retried=dict(BOOM))
    by_title = {s["title"]: s for s in ev["series"]}
    assert (report["errors"], report["failing"], report["carried_series"]) == ({}, {}, 0) and report["retried"] == BOOM
    assert all(s["carried_from"] == "" for s in ev["series"])
    assert by_title["Winter walk"]["id"] == ids["Winter walk"] and by_title["Winter walk"]["approval"] == "approved"
    runs = build.admin_runs(report)
    assert "Source with an error" not in runs and "Answered on the second try this run" in runs and "dnrt (the first try said JSONDecodeError" in runs


def test_runs_tab_reads_a_report_from_before_the_carry_over():
    """The report committed before this change has `errors` and nothing else about a failure."""
    runs = build.admin_runs({"errors": {"dnrt": "JSONDecodeError: boom"}, "primary_rows": 101, "series": 45})
    assert '<td class="note">JSONDecodeError: boom</td><td>·</td><td class="note">·</td>' in runs
    assert carryover.stamp(None) == "" and carryover.stamp("soon") == "" and carryover.note({}) == ""


# ---------------------------------------------------------------- the Sunday review issue

def test_the_sunday_issue_lists_failing_sources(monkeypatch, tmp_path, capsys):
    """The limit leans on the weekly review, so the review issue tells the approver which sources
    are failing, since when, what was kept and until when."""
    good = NOW - timedelta(days=3)   # Sunday noon Eastern
    report = {"errors": {"dnrt": "JSONDecodeError: Expecting `property` name\n enclosed in double quotes", "explore": "ConnectionError: reset"},
              "failing": {"dnrt": {"since": (good + timedelta(hours=12)).isoformat(), "runs": 6, "last_good": good.isoformat(),
                                   "carried_over": 16, "carried_approved": 12, "carried_until": (good + WEEK).isoformat()},
                          "explore": {"since": NOW.isoformat(), "runs": 1, "last_good": LAST_RUN.isoformat(), "carried_over": 0,
                                      "not_carried": carryover.CHECK}}}
    names = {"dnrt": {"id": "dnrt", "name": "Dartmouth Natural Resources Trust"}, "explore": {"id": "explore"}}
    lines = carryover.digest_lines(report, names, "https://example.org/admin/#runs")
    assert lines[:2] == ["## Failing sources", ""]
    assert lines[2] == (f"2 sources failed in the last run. A failing source keeps its last good listings for up to "
                        f"{config.CARRY_OVER_DAYS} days after it was last read, then they come down. "
                        "Details on the Runs tab: https://example.org/admin/#runs")
    assert lines[4:] == [
        "- **Dartmouth Natural Resources Trust** (`dnrt`) · failing since Mon Dec 29, 12:00 AM, 6 failed runs in a row · "
        "16 series carried over from the last good run, Sun Dec 28, 12:00 PM; 12 of them published. "
        "Kept until Sun Jan 4, 12:00 PM if it keeps failing. · "
        "it said `JSONDecodeError: Expecting 'property' name enclosed in double quotes`",
        "- **explore** · failing since Wed Dec 31, 12:00 PM · A check source, so nothing to carry over: its rows are never "
        "published. The coverage check covers only the check sources that answered. · it said `ConnectionError: reset`"]

    # In the issue the section sits under the count, which stays the first line (review.yml
    # echoes it), and ahead of the queue.
    url = "https://www.slack-tide.org/admin/#queue"
    pend = approval.pending_payload([record("queued", [2], status="pending")], now=NOW)
    md = approval.digest(pend, url, lines)
    assert md.splitlines()[0].startswith("**1 series waiting**")
    assert md.index("**1 series waiting**") < md.index("## Failing sources") < md.index("## Starting within")
    # A week with nothing waiting still says it; a run with no errors adds nothing.
    quiet = approval.digest({"series": [], "pending_count": 0, "soon_count": 0}, url, lines)
    assert "## Failing sources" in quiet and quiet.endswith("Nothing is waiting. Enjoy the evening.")
    assert carryover.digest_lines({"errors": {}, "failing": {}}, names, "x") == [] and carryover.digest_lines({}, names, "x") == []
    assert approval.digest(pend, url, []) == approval.digest(pend, url) and "Failing" not in approval.digest(pend, url)
    # A report from before the carry-over has the error and nothing else to say.
    old = carryover.digest_lines({"errors": {"dnrt": "JSONDecodeError: boom"}}, {}, "x")
    assert old[2].startswith("1 source failed in the last run.") and old[4:] == ["- **dnrt** · it said `JSONDecodeError: boom`"]

    # `slacktide digest`, as review.yml runs it, reads the last run's report beside the queue.
    (tmp_path / "pending.json").write_text(json.dumps(pend), encoding="utf-8")
    (tmp_path / "run-report.json").write_text(json.dumps(report), encoding="utf-8")
    monkeypatch.setattr(cli, "DATA", tmp_path)
    monkeypatch.setattr(cli, "_sources_by_id", lambda: names)
    assert cli.cmd_digest(SimpleNamespace(review_url=url)) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0].startswith("**1 series waiting**")
    assert "Details on the Runs tab: https://www.slack-tide.org/admin/#runs" in out and "(`dnrt`)" in out and "—" not in out
    (tmp_path / "run-report.json").unlink()   # no report yet: the digest is the queue alone
    assert cli.cmd_digest(SimpleNamespace(review_url=url)) == 0
    assert "Failing sources" not in capsys.readouterr().out
