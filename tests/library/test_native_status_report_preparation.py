"""Preparation through real native status adapter; upload is always blocked."""
import asyncio
import copy
import pytest
from pyloxone_audio import native, report
from session_support import Peer


class BeforeUpload(Exception):
    """Deliberately stop before any synthetic upload or native playback."""


def passive(player, shuffle=1, volume=14):
    return {"playerid": player, "eventype": 0, "mode": "stop", "power": "on",
            "audiopath": "loxoneradio:invented-station", "volume": volume,
            "plshuffle": shuffle, "plrepeat": 0, "pbr": 16397}


def status(player, shuffle=1, volume=14):
    # Native status has its own literal schema; never derive from passive().
    return {"playerid": player, "audiopath": "loxoneradio:invented-station",
            "mode": "stop", "power": "on", "volume": volume, "shuffle": shuffle,
            "plrepeat": 0, "pbr": 16397, "time": 0, "duration": 0}


class Metadata:
    def __init__(self, rows):
        self.rows = {r.player_id: r for r in native.parse_audio_events({"audio_event": rows})}
        self.listeners = {}

    def get(self, player):
        return self.rows.get(player)

    def async_add_observer(self, player, callback):
        self.listeners[player] = callback
        return lambda: self.listeners.pop(player, None)

    def publish(self, row):
        parsed = native.parse_audio_events({"audio_event": [row]})[0]
        self.rows[parsed.player_id] = parsed
        self.listeners[parsed.player_id](parsed)


@pytest.fixture
async def preparation(monkeypatch):
    async def run(*, members=(101, 102), shuffle=1, volume=14, alias=None, mutation=None, aba=False):
        metadata = Metadata([passive(p, shuffle, volume) for p in members])
        rows = {p: status(p, shuffle, volume) for p in members}
        if alias is not None:
            for row in rows.values():
                row.pop("shuffle")
                row.update(copy.deepcopy(alias))
        original = copy.deepcopy(rows)
        peer = Peer()
        peer.response = lambda command: {"command": command, "status_result": rows[int(command.split('/')[1])]}
        monkeypatch.setattr(native, "connect", peer.connect)
        client = native.AudioServerCommands("audio.example.invalid", lambda: ("synthetic", "synthetic"))
        uploads = []
        progress = []
        async def blocked_upload(*args, **kwargs):
            uploads.append((args, kwargs))
            raise BeforeUpload()
        monkeypatch.setattr(client, "async_upload_announcement", blocked_upload)
        entered, release = asyncio.Event(), asyncio.Event()
        if mutation:
            async def hold(socket, command):
                if command == f"audio/{members[-1]}/status":
                    entered.set()
                    await asyncio.wait_for(release.wait(), 1)
            peer.on_send = hold
        task = asyncio.create_task(report.async_group_report(
            lambda: None, client, metadata, members, b"synthetic-not-audio", 1,
            is_current=lambda: True, progress=progress.append))
        try:
            if mutation:
                await asyncio.wait_for(entered.wait(), 1)
                changed = passive(members[0], shuffle, volume)
                changed.update(mutation)
                metadata.publish(changed)
                if aba:
                    metadata.publish(passive(members[0], shuffle, volume))
                release.set()
            try:
                await asyncio.wait_for(task, 2)
                outcome = "unexpected-success"
            except BeforeUpload:
                outcome = "blocked-upload"
            except native.AudioCommandError:
                outcome = "refused"
            assert rows == original
            assert not client.announcement_fences and not metadata.listeners
            assert all(command.endswith('/status') for command in peer.sends)
            assert_status(progress[-1], {"status": "ERROR", "members": len(members), "started": 0,
                                    "completed": 0, "restored": 0, "reason": "no_playback_sent"})
            return outcome, uploads, peer.sends
        finally:
            release.set()
            if not task.done():
                task.cancel()
            await asyncio.gather(task, return_exceptions=True)
            await client.async_close()
            await peer.finish()
    return run


@pytest.mark.parametrize("members", [(101,), (101, 102)])
@pytest.mark.parametrize("shuffle", [0, 1])
@pytest.mark.parametrize("volume", [0, 14])
async def test_native_status_single_and_group_reach_blocked_upload(preparation, members, shuffle, volume):
    outcome, uploads, sends = await preparation(members=members, shuffle=shuffle, volume=volume)
    assert outcome == "blocked-upload"
    assert len(uploads) == 1
    assert sends == [f"audio/{p}/status" for p in members]


@pytest.mark.parametrize("members", [(101,), (101, 102)])
@pytest.mark.parametrize("alias", [{}, {"shuffle": None}, {"shuffle": "false"},
                                    {"shuffle": 0, "plshuffle": 1},
                                    {"shuffle": 1, "plshuffle": None},
                                    {"shuffle": [], "plshuffle": 1},
                                    {"shuffle": 0, "plshuffle": "invalid"}])
async def test_unusable_native_shuffle_refuses_preparation(preparation, members, alias):
    outcome, uploads, sends = await preparation(members=members, alias=alias)
    assert outcome == "refused" and uploads == []


@pytest.mark.parametrize("alias", [{"plshuffle": 0}, {"shuffle": 0, "plshuffle": "0"}])
async def test_legacy_false_and_agreeing_aliases_prepare(preparation, alias):
    outcome, uploads, sends = await preparation(shuffle=0, alias=alias)
    assert outcome == "blocked-upload" and len(uploads) == 1
    assert sends == ["audio/101/status", "audio/102/status"]


@pytest.mark.parametrize("aba", [False, True])
@pytest.mark.parametrize("mutation", [{"volume": 15}, {"audiopath": "tunein:foreign"},
                                       {"audiopath": "loxoneradio:other"},
                                       {"parent": {"id": "foreign-parent"}},
                                       {"sourceName": "foreign-source"}, {"plshuffle": 0},
                                       {"plrepeat": 3}, {"mode": "play"}])
async def test_foreign_passive_changes_during_native_read_still_revoke(preparation, mutation, aba):
    outcome, uploads, sends = await preparation(mutation=mutation, aba=aba)
    assert outcome == "refused" and uploads == []
    assert sends == ["audio/101/status", "audio/102/status"]


@pytest.mark.parametrize("changed", ["credentials", "intent"])
async def test_native_status_post_await_auth_and_intent_checks(monkeypatch, changed):
    credentials = ["synthetic", "synthetic"]
    current = True
    client = native.AudioServerCommands("audio.example.invalid", lambda: (credentials[0], credentials[1]))
    async def request(*args, **kwargs):
        nonlocal current
        await asyncio.sleep(0)
        if changed == "credentials":
            credentials[1] = "different-synthetic"
        else:
            current = False
        return status(101)
    monkeypatch.setattr(client, "_async_request", request)
    try:
        with pytest.raises(native.AudioCommandError, match="authentication or intent changed"):
            await client.async_player_status(101, is_current=lambda: current)
    finally:
        await client.async_close()


def assert_status(actual, expected):
    """Keep behavioral equality while validating additive diagnostic telemetry."""
    assert 'diagnostic' in actual
    diagnostic = actual['diagnostic']
    assert isinstance(diagnostic, dict)
    assert set(diagnostic) == {'version', 'phase', 'site', 'member', 'repeat_request', 'upload', 'guard_operands', 'first_failure', 'first_invalidation', 'cleanup_failure'}
    assert diagnostic['version'] == 1 and diagnostic['guard_operands'] == 'NOT_CAPTURED'
    assert isinstance(diagnostic['first_failure'], dict)
    assert diagnostic['first_failure']['phase'] in {'upload', 'snapshot_status'}
    assert diagnostic['cleanup_failure'] is None
    assert actual == dict(expected, diagnostic=diagnostic)
