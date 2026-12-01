"""Reviewer-owned unchanged oracle: no valid start/end across unusable feedback."""
import asyncio
import pytest
from pyloxone_audio import announcement, native
from test_long_event_lifecycle import lifecycle, normal

@pytest.mark.parametrize('gap', [False, True])
async def test_ordinary_announcement_requires_uninterrupted_owned_sequence(lifecycle, gap):
    co, feed, advance = lifecycle
    feed(normal(1))
    co._playing.add(1)
    class Commands:
        announcement_fences = {}
        source_fences = {}
        sends = 0
        async def async_upload_announcement(self, *args, **kwargs):
            pass
        async def async_announce(self, player, filename, volume, *, is_current, on_send):
            assert is_current()
            self.sends += 1
            on_send()
            feed({'playerid':1, 'eventype':5, 'mode':'play', 'volume':10,
                  'plrepeat':0, 'audiopath':'file:///' + filename})
            if gap:
                feed({'playerid':1})
                assert co.get(1) is None, 'bare row must not grant fresh authority'
            feed(normal(1))
    commands = Commands()
    error = None
    try:
        try:
            await asyncio.wait_for(announcement.async_send_prepared_announcement(
                lambda:None, commands, co, 1, b'invented', 1, 10), 2)
        except native.AudioCommandError as exc:
            error = type(exc).__name__
        assert commands.sends == 1
        assert bool(error) == gap, 'unusable feedback must invalidate the historical owned start'
        assert bool(commands.announcement_fences) == gap, 'uncertain sequence must retain no-replay fence'
    finally:
        for release in set(commands.announcement_fences.values()):
            release()
