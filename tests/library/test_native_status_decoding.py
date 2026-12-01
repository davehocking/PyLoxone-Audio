"""Native status replies are not passive broadcasts; synthetic offline wire."""
import copy
import pytest
from pyloxone_audio import native
from session_support import Peer


def status_row(player=101, shuffle=1):
    # Independently authored status_result shape (not a broadcast transformation).
    return {"playerid": player, "audiopath": "loxoneradio:invented-station",
            "mode": "stop", "power": "on", "volume": 0, "shuffle": shuffle,
            "plrepeat": 0, "pbr": 0, "time": 0, "duration": 0}


@pytest.mark.parametrize("as_list", [False, True])
@pytest.mark.parametrize("shuffle,expected", [(1, True), (0, False)])
async def test_real_status_reply_decodes_native_shuffle(monkeypatch, as_list, shuffle, expected):
    raw = status_row(shuffle=shuffle)
    envelope = {"command": "audio/101/status", "status_result": [raw] if as_list else raw}
    original = copy.deepcopy(envelope)
    peer = Peer()
    peer.response = lambda command: envelope
    monkeypatch.setattr(native, "connect", peer.connect)
    client = native.AudioServerCommands("audio.example.invalid", lambda: ("synthetic", "synthetic"))
    try:
        row = await client.async_player_status(101, is_current=lambda: True)
        assert row.shuffle is expected
        assert row.mode_fields_present == frozenset({"plshuffle", "plrepeat", "pbr"})
        assert row.volume == 0
        assert row.repeat is native.AudioRepeatMode.OFF
        assert envelope == original
        assert peer.sends == ["audio/101/status"]
    finally:
        await client.async_close()
        await peer.finish()
