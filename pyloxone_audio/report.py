"""Explicit group-report temporary events; firmware, never replay, owns restoration."""

from __future__ import annotations

import asyncio
import sys
from urllib.parse import urlsplit
from uuid import uuid4

from .native import AudioCommandError, AudioRepeatMode

REPORT_VOLUME = 25


def _report_diagnostic(state, action, site, member, exc, frame, members):
    """Bounded private evidence only; called behind the owner's failure barrier.

    Never stringify exceptions or retain frames/tracebacks. Native line sites
    below are bound to this distribution's unchanged native.py, not inferred
    from an arbitrary exception message or a missing transport journal entry.
    """
    if action == "phase":
        state["phase"], state["site"], state["member"] = site, site, None
        if type(member) is int:
            state["member"] = next((i for i, p in enumerate(members, 1)
                                     if type(p) is int and p == member and i <= 1024), None)
        state["refusal"] = "UNKNOWN"
        if site == "repeat_request" and not state["cleanup"]:
            state["repeat_request"] = "ENTERED"
        if site == "upload":
            state["upload"] = "ENTERED"
        return
    if action == "cleanup":
        state["cleanup"] = True
        return
    if action in ("repeat_ack", "upload_returned"):
        state["repeat_request" if action == "repeat_ack" else "upload"] = (
            "ACKNOWLEDGED" if action == "repeat_ack" else "RETURNED")
        return
    if action == "refusal":
        state["refusal"] = site
        return
    if action == "payload":
        if not any(state.get(k) for k in ("first_failure", "first_invalidation", "cleanup_failure")):
            return None
        result = {k: state[k] for k in ("phase", "site", "member", "repeat_request", "upload")}
        result.update(version=1, guard_operands="NOT_CAPTURED")
        for key in ("first_failure", "first_invalidation", "cleanup_failure"):
            value = state.get(key)
            result[key] = None if value is None else {
                **value, "source": None if value["source"] is None else dict(value["source"])}
        return result
    source = None
    allowed = {
        __file__: ("pyloxone_audio/report.py", {"async_group_report", "restore_repeat", "confirm_repeat", "updated", "direct_return", "fail", "acquire_session"}),
        __file__.rsplit("/", 1)[0] + "/native.py": ("pyloxone_audio/native.py", {"async_set_repeat", "async_player_status", "async_upload_announcement", "async_announce", "_async_request", "_one_request"}),
    }
    def location(code, line):
        owner = allowed.get(code.co_filename)
        if owner is not None and code.co_name in owner[1]:
            return {"file": owner[0], "function": code.co_name, "line": line}
        return None
    source = location(frame.f_code, frame.f_lineno)
    category = "NONE"
    if exc is not None:
        category = next((name for kind, name in (
            (asyncio.CancelledError, "CANCELLED"), (AudioCommandError, "AUDIO_COMMAND"),
            (TimeoutError, "TIMEOUT"), (ValueError, "VALUE"), (TypeError, "TYPE"),
            (OSError, "OS")) if isinstance(exc, kind)), "OTHER")
        tb = exc.__traceback__
        for _ in range(64):
            if tb is None:
                break
            owned = location(tb.tb_frame.f_code, tb.tb_lineno)
            if owned is not None:
                source = owned
            tb = tb.tb_next
    refusal = state["refusal"]
    if source is not None and source["file"] == "pyloxone_audio/native.py":
        native_site = (source["function"], source["line"])
        if native_site == ("async_set_repeat", 709):
            refusal = "REPEAT_ACK"
            if not state["cleanup"]:
                state["repeat_request"] = "ACK_REFUSED"
        if native_site == ("async_upload_announcement", 723):
            state["upload"] = "LOCAL_REFUSAL"
        elif native_site == ("async_upload_announcement", 738):
            state["upload"] = "HTTP_REFUSAL"
    record = {"phase": state["phase"], "site": state["site"], "member": state["member"],
              "exception": category, "refusal": refusal, "source": source}
    if action == "invalid":
        record.update(phase="observer" if site.startswith("observer_") else state["phase"], site=site, member=None, refusal="INVALIDATED")
        if type(member) is int:
            record["member"] = next((i for i, p in enumerate(members, 1)
                                     if type(p) is int and p == member and i <= 1024), None)
        state.setdefault("first_invalidation", record)
    else:
        state.setdefault("cleanup_failure" if state["cleanup"] else "first_failure", record)


def _content(row):
    return row.audio_path, row.parent_id, row.source_name, row.native_mode


async def async_group_report(
    session, commands, metadata, members, data, duration, *, is_current, progress,
    volume=REPORT_VOLUME, report_policy=True, repeat_scope=None,
):
    """One exact participant-list send, with every member's start/end/restore proof.

    A possible send retains the existing per-player announcement fences until
    exact-owned completion. Failures never trigger source/seek/volume writes.
    Missing optional native volume/position evidence is DEGRADED, not invented.

    Background queue repeat is captured and checked, never changed. Only a
    caller-qualified exact static roster may share collective return proof.
    """
    if repeat_scope is not None and (
        not isinstance(repeat_scope, tuple)
        or not isinstance(members, tuple)
        or not repeat_scope
        or any(type(p) is not int or p <= 0 for p in (*repeat_scope, *members))
        or len(set(repeat_scope)) != len(repeat_scope)
        or repeat_scope != members
    ):
        raise AudioCommandError("Report repeat scope must match the exact members")
    if (
        not isinstance(members, tuple)
        or not members
        or len(set(members)) != len(members)
        or any(
            p in commands.announcement_fences or p in commands.source_fences
            for p in members
        )
    ):
        raise AudioCommandError("Report members are unavailable")
    filename = f"pyloxone-{uuid4().hex}.wav"
    loop = asyncio.get_running_loop()
    finished = loop.create_future()
    finished.add_done_callback(lambda f: None if f.cancelled() else f.exception())
    before = {p: metadata.get(p) for p in members}
    expected_repeat = {p: r.repeat if r is not None else None for p, r in before.items()}
    invalid_members = set()
    started, ended, event_volume = set(), set(), set()
    qualified = set()
    dispatched = False
    broken = False
    removers = []
    end_times = {}
    sampled_at = {}
    sent_at = None
    waiting = True
    cleanup_terminal = False
    diagnostic = {"phase": "admission", "site": "admission", "member": None,
                  "refusal": "UNKNOWN", "repeat_request": "NOT_ENTERED",
                  "upload": "NOT_ENTERED", "cleanup": False}

    def diagnose(action, site=None, member=None, exc=None):
        # The evidence path must never become an operation/exception authority.
        try:
            return _report_diagnostic(diagnostic, action, site, member, exc,
                                      sys._getframe(1), members)
        except BaseException:
            return None

    def acquire_session():
        diagnose("phase", "session")
        try:
            value = session()
        except BaseException as exc:
            diagnose("failure", exc=exc)
            raise
        diagnose("phase", "upload")
        return value

    def report(status, reason, restored=0):
        evidence = diagnose("payload")
        progress(
            {
                "status": status,
                "members": len(members),
                "started": len(started),
                "completed": len(ended),
                "restored": restored,
                "reason": reason,
                **({"diagnostic": evidence} if evidence is not None else {}),
            }
        )

    def release():
        for remove in removers:
            remove()
        for p in members:
            if commands.announcement_fences.get(p) is release:
                commands.announcement_fences.pop(p)
        if not finished.done():
            finished.cancel()

    def fail(player=None):
        nonlocal broken
        broken = True
        # Historical start counts are not completion authority after a gap or
        # foreign event. Only this affected, still-incomplete member must start
        # the exact owned event again; completed members retain their proof.
        if player is not None and player not in ended:
            qualified.discard(player)
            event_volume.discard(player)
        if not finished.done():
            finished.set_exception(
                AudioCommandError("Report ownership changed; no replay was sent")
            )

    def available():
        return not broken and is_current()

    def repeat_current(p, r):
        return r is not None and r.repeat is expected_repeat[p]

    def prepared(p, r):
        return (
            r is not None
            and r.event_idle
            and r.event_active is False
            and _content(r) == _content(before[p])
            and r.volume == before[p].volume
            and r.shuffle == before[p].shuffle
            and repeat_current(p, r)
        )

    def ready():
        return available() and all(prepared(p, metadata.get(p)) for p in members)

    def position_returned(p, row):
        old = before[p]
        if row is None:
            return False
        if old.position is None:
            return old.source not in ("Spotify", "Local Library")
        if row.position is None:
            return False
        now = loop.time()
        allowance = 3
        if old.native_mode == "play":
            sampled = sampled_at.get(p)
            if sampled is None:
                return False
            if sent_at is None:
                # Until actual dispatch the original session keeps playing,
                # including upload and native authentication waits.
                allowance += max(0, now - sampled)
            else:
                end = end_times.get(p)
                if end is None:
                    return False
                # Native interruption suspends the old clock during the event.
                allowance += max(0, sent_at - sampled) + max(0, now - end)
        return old.position - 3 <= row.position <= old.position + allowance

    def same_return(p, row, repeat):
        old = before[p]
        return (p not in invalid_members and row is not None and row.event_idle and row.event_active is False
                and _content(row) == _content(old) and row.volume == old.volume
                and row.shuffle == old.shuffle and row.repeat is repeat
                and position_returned(p, row))

    def direct_return(p, row, repeat):
        matched = same_return(p, row, repeat)
        # A later good direct read must not revive collective return authority
        # over a sibling that already supplied foreign/unusable evidence.
        if not matched and repeat_scope is not None and report_policy:
            diagnose("invalid", "direct_return", p)
            invalid_members.add(p)
        return matched

    def updated(p, r):
        if not available():
            diagnose("invalid", "observer_unavailable", p)
            fail()
            if not dispatched:
                return
        if r is None:
            diagnose("invalid", "observer_missing", p)
            fail(p)
            return
        try:
            path = urlsplit(r.audio_path or "")
        except ValueError:
            diagnose("invalid", "observer_path", p)
            fail(p)
            return
        owned = path.scheme == "file" and path.path.rsplit("/", 1)[-1] == filename
        if p in ended and not (
            repeat_current(p, r) and same_return(p, r, r.repeat)
        ):
            diagnose("invalid", "observer_return", p)
            invalid_members.add(p)
        if not dispatched:
            # A seek can be observed and return while upload/authentication
            # awaits. It irrevocably revokes this member's return proof.
            if p in sampled_at and not position_returned(p, r):
                diagnose("invalid", "observer_position", p)
                invalid_members.add(p)
            if waiting and (not prepared(p, r) or not ready()):
                diagnose("invalid", "observer_preparation", p)
                fail()
        elif r.event_active is True and owned:
            # A received own-event row must positively preserve repeat OFF.
            # Unlike quiet time, missing/invalid or enabled repeat irrevocably
            # breaks report authority, even before the first good event row.
            if (report_policy and r.event_repeat is not AudioRepeatMode.OFF
                or p in event_volume and r.volume != volume):
                diagnose("invalid", "observer_event_settings", p)
                fail(p)
                return
            started.add(p)
            qualified.add(p)
            if r.volume == volume and (not report_policy or r.event_repeat is AudioRepeatMode.OFF):
                event_volume.add(p)
        elif r.event_active is True:
            diagnose("invalid", "observer_foreign_event", p)
            fail(p)
        elif p in qualified and r.event_active is False and r.event_idle and not owned:
            old = before[p]
            end_times.setdefault(p, loop.time())
            if (_content(r) != _content(old) or r.volume != old.volume
                or r.shuffle != old.shuffle or r.repeat is not expected_repeat[p]
                or not position_returned(p, r)):
                diagnose("invalid", "observer_return_settings", p)
                invalid_members.add(p)
            ended.add(p)
            if len(ended) == len(members):
                if not finished.done():
                    finished.set_result(None)
                # Event completion cannot release observers protecting pending
                # return authentication or another member's own feedback.
                if cleanup_terminal:
                    release()
        elif p in qualified:
            # A received unusable/stopped-event row is not quiet time and is
            # not an idle return. Do not revive the old start after an ABA.
            diagnose("invalid", "observer_unusable_event", p)
            fail(p)
        if waiting:
            report("PENDING", "native_event_pending")

    def on_send():
        nonlocal dispatched, sent_at
        sent_at = loop.time()
        dispatched = True
        report("PENDING", "native_send_attempted")

    try:
        if (
            any(
                r is None or not r.event_idle or r.event_active is not False
                for r in before.values()
            )
            or not is_current()
        ):
            diagnose("refusal", "ADMISSION")
            raise AudioCommandError("Report event state unavailable")
        for p in members:
            removers.append(metadata.async_add_observer(p, lambda row, p=p: updated(p, row)))
            commands.announcement_fences[p] = release
        for p in members:
            diagnose("phase", "snapshot_status", p)
            row = await commands.async_player_status(p, is_current=ready)
            if (
                not ready()
                or not row.event_idle
                or row.event_active is not False
                or _content(row) != _content(before[p])
                or row.volume != before[p].volume
                or row.shuffle != before[p].shuffle
            ):
                diagnose("refusal", "PREPARATION")
                raise AudioCommandError("Report preparation was superseded")
            before[p] = row
            sampled_at[p] = loop.time()
        diagnose("phase", "snapshot_evidence")
        if any(r.volume is None or not isinstance(r.repeat, AudioRepeatMode)
               or r.repeat is not expected_repeat[p]
               or type(r.shuffle) is not bool for p, r in before.items()):
            diagnose("refusal", "SNAPSHOT_EVIDENCE")
            raise AudioCommandError("Report volume or native mode evidence unavailable")
        if repeat_scope is not None and report_policy and (
            len({r.repeat for r in before.values()}) != 1
            or any(metadata.get(p).repeat is not before[p].repeat for p in members)
        ):
            diagnose("refusal", "SHARED_REPEAT")
            raise AudioCommandError("Report shared repeat mode is incompatible")
        # Native temporary-event repeat is qualified separately from the
        # suspended background queue. No repeat-control capability is needed.
        diagnose("phase", "upload_binding")
        await commands.async_upload_announcement(acquire_session(), filename, data, report=report_policy)
        diagnose("upload_returned")
        diagnose("phase", "send_admission")
        if not ready() or invalid_members:
            diagnose("refusal", "SEND_ADMISSION")
            raise AudioCommandError("Report preparation changed")
        diagnose("phase", "native_send")
        await commands.async_announce(
            members,
            filename,
            volume,
            is_current=lambda: available() and (dispatched or ready() and not invalid_members),
            on_send=on_send,
        )
        diagnose("phase", "event_wait")
        async with asyncio.timeout(duration + 30):
            await asyncio.shield(finished)
        restored_members = set()
        for p in members:
            diagnose("phase", "return_status", p)
            row = await commands.async_player_status(p, is_current=available)
            old = before[p]
            if repeat_scope is not None and report_policy:
                direct_return(p, row, expected_repeat[p])
            # Native event completion alone cannot establish exact media return.
            position_ok = position_returned(p, row)
            content_ok = (
                available()
                and row.event_idle
                and row.event_active is False
                and _content(row) == _content(old)
                and bool(old.audio_path)
                and old.volume is not None
                and row.volume == old.volume
                and position_ok
                and row.shuffle == old.shuffle
            )
            if (content_ok and available() and same_return(p, row, old.repeat)
                and same_return(p, metadata.get(p), old.repeat)):
                if p in event_volume:
                    restored_members.add(p)
        # Later member status/authentication awaits can revoke an earlier
        # member's proof. Count only still-owned qualifications, with no await
        # between this final whole-group check and publishing the receipt.
        restored = sum(
            available() and same_return(p, metadata.get(p), before[p].repeat)
            for p in restored_members
        )
        if (repeat_scope is not None and report_policy
            and before[members[0]].repeat is not AudioRepeatMode.OFF
            and restored != len(members)):
            restored = 0
        if restored != len(members):
            diagnose("refusal", "RESTORATION")
            diagnose("failure")
        report(
            "PASS" if restored == len(members) else "DEGRADED",
            "native_restoration_verified"
            if restored == len(members)
            else "restoration_unverified",
            restored,
        )
    except BaseException as exc:
        diagnose("failure", exc=exc)
        report(
            "DEGRADED" if dispatched else "ERROR",
            "native_outcome_uncertain" if dispatched else "no_playback_sent",
        )
        raise
    finally:
        diagnose("cleanup")
        waiting = False
        cleanup_terminal = True
        if not dispatched or len(ended) == len(members):
            release()
