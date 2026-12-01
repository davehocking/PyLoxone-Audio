"""Observation API controls: quiet is not feedback, expiry is not stream loss."""
import asyncio
from dataclasses import replace

import pytest
from pyloxone_audio import announcement, native
from test_long_event_lifecycle import lifecycle, normal  # noqa: F401


async def test_observer_receives_ordered_rows_not_expiry_or_cached_replay(lifecycle):
    co, feed, advance = lifecycle
    observed, ordinary = [], []
    remove = co.async_add_observer(1, observed.append)
    remove_ordinary = co.async_add_listener(1, lambda: ordinary.append(co.get(1)))
    feed(normal(1))
    co._playing.add(1)
    received_at = co.get(1).received_at
    advance(31)
    assert co.get(1) is None and ordinary[-1] is None
    assert len(observed)==1
    assert observed[0].received_at==received_at
    assert not native.audio_mode_supported(co.get(1), 'repeat')
    feed({**normal(1), 'volume':80}, normal(1))
    assert [r.volume for r in observed]==[17,80,17]
    assert co.get(1) is not None
    co._client._receiver._reset()
    assert co.get(1) is None and observed[-1] is None
    await co.async_stop()
    assert observed[-1] is None
    assert not co._observers and not co._listeners
    remove(); remove(); remove_ordinary(); remove_ordinary()


async def test_entry_stop_invalidates_observation_only_subscribers(lifecycle):
    co, feed, advance = lifecycle
    observed=[]
    remove=co.async_add_observer(99, observed.append)
    await co.async_stop()
    assert observed==[None]
    assert not co._observers
    remove(); remove()


async def test_bad_observer_does_not_hide_other_players(lifecycle, caplog):
    co, feed, advance = lifecycle
    seen=[]
    def broken(row):
        raise ValueError('invented-private-payload-must-not-be-logged')
    co.async_add_observer(1,broken)
    co.async_add_observer(2,seen.append)
    feed(normal(1),normal(2))
    assert len(seen)==1 and seen[0].player_id==2
    assert 'ValueError' in caplog.text
    assert 'invented-private-payload-must-not-be-logged' not in caplog.text


@pytest.mark.parametrize('fault', [None, 'loss', 'foreign', 'ack_loss', 'cancel'])
async def test_long_ordinary_announcement_policy_and_uncertain_send(lifecycle, fault):
    co, feed, advance = lifecycle
    feed(normal(1, repeat=3))
    co._playing.add(1)
    entered=asyncio.Event()
    finish=asyncio.Event()
    sends=[]
    class Commands:
        announcement_fences={}
        source_fences={}
        async def async_upload_announcement(self,*args,**kwargs):
            assert not kwargs  # ordinary path does not acquire report policy
        async def async_announce(self,p,filename,volume,*,is_current,on_send):
            assert p==1 and volume==10 and is_current()
            sends.append(filename)
            on_send()
            feed({'playerid':1,'eventype':5,'mode':'play','volume':10,
                  'plrepeat':3,'audiopath':'file:///'+filename})
            entered.set()
            await asyncio.wait_for(finish.wait(),2)
            if fault=='ack_loss':
                raise OSError('invented ambiguous send')
    commands=Commands()
    task=asyncio.create_task(announcement.async_send_prepared_announcement(
        lambda:None,commands,co,1,b'invented',119,10))
    try:
        await asyncio.wait_for(entered.wait(),2)
        for t in (31,61,91,118):
            advance(t)
            assert co.get(1) is None
        if fault=='loss':
            co._client._receiver._reset()
        elif fault=='foreign':
            feed({'playerid':1,'eventype':5,'mode':'play','audiopath':'file:///foreign.wav'})
        if fault=='cancel':
            task.cancel()
        else:
            advance(119)
            feed(normal(1,repeat=3))
        finish.set()
        if fault in ('loss','foreign'):
            with pytest.raises(native.AudioCommandError):
                await asyncio.wait_for(task,2)
        elif fault=='ack_loss':
            with pytest.raises(OSError):
                await asyncio.wait_for(task,2)
        elif fault=='cancel':
            with pytest.raises(asyncio.CancelledError):
                await task
        else:
            await asyncio.wait_for(task,2)
            assert not commands.announcement_fences
            assert co.get(1).volume==17 and co.get(1).repeat is native.AudioRepeatMode.ONE
        assert len(sends)==1
        if commands.announcement_fences:
            with pytest.raises(native.AudioCommandError,match='Previous announcement'):
                await announcement.async_send_prepared_announcement(lambda:None,commands,co,1,b'invented',119,10)
    finally:
        finish.set()
        if not task.done():
            task.cancel()
        await asyncio.gather(task,return_exceptions=True)
        for release in set(commands.announcement_fences.values()):
            release()
