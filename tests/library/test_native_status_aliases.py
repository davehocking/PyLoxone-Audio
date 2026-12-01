"""Strict native-status boundary evidence; no cached value or passive expansion."""
import copy
import itertools
import pytest
from pyloxone_audio import native
from session_support import Peer

MISSING = object()
VALID = [(False, False), (True, True), (0, False), (1, True), ("0", False), ("1", True)]
INVALID = [None, 2, -1, 0.0, 1.0, "false", "true", " 0", "1 ", "", [], {}]
VALUES = [(MISSING, None)] + VALID + [(value, None) for value in INVALID]
MATRIX = [(a, b, da if a is not MISSING and b is MISSING else db if a is MISSING else da if da is not None and da is db else None)
          for (a, da), (b, db) in itertools.product(VALUES, repeat=2)]


@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("a,b,expected", MATRIX, ids=[f"aliases-{i}" for i in range(len(MATRIX))])
async def test_status_alias_matrix_without_mutation(monkeypatch, reverse, a, b, expected):
    raw = {"playerid": 101, "eventype": 0, "mode": "pause", "power": "off",
           "audiopath": "spotify:track:invented", "parent": {"id": "spotify:playlist:invented"},
           "time": 0, "duration": 300, "volume": 0, "plrepeat": 0, "pbr": 0}
    aliases = [("shuffle", a), ("plshuffle", b)]
    for key, value in reversed(aliases) if reverse else aliases:
        if value is not MISSING:
            raw[key] = copy.deepcopy(value)
    original = copy.deepcopy(raw)
    client = native.AudioServerCommands("audio.example.invalid", lambda: ("synthetic", "synthetic"))
    async def request(command, reply_key, *, is_current, strict_reply):
        assert (command, reply_key, strict_reply) == ("audio/101/status", "status_result", True)
        assert is_current()
        return raw  # Return original reference to detect caller-payload mutation.
    monkeypatch.setattr(client, "_async_request", request)
    try:
        row = await client.async_player_status(101, is_current=lambda: True)
        assert row.shuffle is expected
        assert ("plshuffle" in row.mode_fields_present) is (a is not MISSING or b is not MISSING)
        assert row.mode_fields_present <= {"pbr", "plrepeat", "plshuffle"}
        assert row.position == 0 and row.volume == 0 and row.playback_restrictions == 0
        assert row.repeat is native.AudioRepeatMode.OFF and row.native_power == "off"
        assert row.shuffle_switch_supported is None
        assert raw == original
    finally:
        await client.async_close()


@pytest.mark.parametrize("raw", [None, [], [{"playerid": 101}, {"playerid": 101}],
                                  [{"playerid": 102}], [None], 1, "invalid"])
async def test_status_rejects_bad_result_shape(monkeypatch, raw):
    client = native.AudioServerCommands("audio.example.invalid", lambda: ("synthetic", "synthetic"))
    async def request(*args, **kwargs):
        return raw
    monkeypatch.setattr(client, "_async_request", request)
    try:
        with pytest.raises(native.AudioCommandError, match="missing or ambiguous"):
            await client.async_player_status(101, is_current=lambda: True)
    finally:
        await client.async_close()


@pytest.mark.parametrize("player", [None, True, 0, -1, "101x", [], {}])
async def test_invalid_requested_player_never_requests(monkeypatch, player):
    client = native.AudioServerCommands("audio.example.invalid", lambda: ("synthetic", "synthetic"))
    async def request(*args, **kwargs):
        pytest.fail("invalid requested player reached I/O")
    monkeypatch.setattr(client, "_async_request", request)
    try:
        with pytest.raises(ValueError):
            await client.async_player_status(player, is_current=lambda: True)
    finally:
        await client.async_close()


@pytest.mark.parametrize("change", ["intent", "credentials"])
async def test_status_post_await_guards_precede_decoding(monkeypatch, change):
    credentials = ["synthetic", "initial"]
    current = True
    client = native.AudioServerCommands("audio.example.invalid", lambda: tuple(credentials))
    async def request(*args, **kwargs):
        nonlocal current
        if change == "intent":
            current = False
        else:
            credentials[1] = "changed"
        return {"playerid": 101, "shuffle": 1}
    monkeypatch.setattr(client, "_async_request", request)
    try:
        with pytest.raises(native.AudioCommandError, match="authentication or intent changed"):
            await client.async_player_status(101, is_current=lambda: current)
    finally:
        await client.async_close()


@pytest.mark.parametrize("event", [0, 5])
async def test_status_and_passive_envelopes_keep_distinct_contracts(monkeypatch, event):
    # Two literal schemas, deliberately not generated from one canonical shape.
    status = {"playerid": 101, "mode": "play", "eventype": event, "shuffle": 1,
              "plrepeat": 3, "audiopath": "spotify:track:invented", "time": 0, "duration": 300}
    passive = {"playerid": 101, "eventype": event, "mode": "play", "plshuffle": 1,
               "plrepeat": 3, "audiopath": "spotify:track:invented", "duration": 300, "time": 0}
    peer = Peer()
    peer.response = lambda cmd: {"command": cmd, "status_result": status}
    monkeypatch.setattr(native, "connect", peer.connect)
    client = native.AudioServerCommands("audio.example.invalid", lambda: ("synthetic", "synthetic"))
    try:
        decoded = await client.async_player_status(101, is_current=lambda: True)
        broadcast = native.parse_audio_events({"audio_event": [passive]})[0]
        assert decoded.shuffle is broadcast.shuffle is (True if event == 0 else None)
        assert decoded.repeat is broadcast.repeat is (native.AudioRepeatMode.ONE if event == 0 else None)
        assert decoded.event_active is broadcast.event_active
        assert decoded.event_repeat is broadcast.event_repeat
        passive_alias = {"playerid": 101, "shuffle": 1, "mode": "stop", "eventype": 0}
        unchanged = native.parse_audio_events({"audio_event": [passive_alias]})[0]
        assert unchanged.shuffle is None and "plshuffle" not in unchanged.mode_fields_present
        assert native.parse_audio_events({"status_result": status}) == ()
    finally:
        await client.async_close()
        await peer.finish()


async def test_wrong_player_wire_status_is_rejected(monkeypatch):
    peer = Peer()
    peer.response = lambda cmd: {"command": cmd, "status_result": {"playerid": 102, "shuffle": 1}}
    monkeypatch.setattr(native, "connect", peer.connect)
    client = native.AudioServerCommands("audio.example.invalid", lambda: ("synthetic", "synthetic"), timeout=0.1)
    try:
        with pytest.raises(native.AudioCommandError):
            await client.async_player_status(101, is_current=lambda: True)
        assert peer.sends == ["audio/101/status"]
    finally:
        await client.async_close()
        await peer.finish()
