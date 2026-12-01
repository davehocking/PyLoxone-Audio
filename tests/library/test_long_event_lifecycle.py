"""Synthetic ordered receiver observations; real coordinator and report owner."""
import asyncio
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest
from pyloxone_audio import metadata, native, report

BASE = datetime(2026, 11, 25, 12, tzinfo=UTC)


def normal(p, repeat=0, mode='play'):
    return {'playerid': p, 'eventype': 0, 'mode': mode,
            'audiopath': f'spotify:track:invented-{p}',
            'parent': {'id': 'spotify:playlist:invented'}, 'sourceName': 'Spotify',
            'time': 42, 'duration': 300, 'volume': 10+p*7,
            'plrepeat': repeat, 'plshuffle': 1, 'pbr': 12288}


@pytest.fixture
async def lifecycle(monkeypatch):
    now = [BASE]
    monkeypatch.setattr(metadata, 'utcnow', lambda: now[0])
    co = metadata.AudioMetadataCoordinator('audio.example.invalid')
    co._create_task = asyncio.create_task
    receiver = co._client._receiver

    def feed(*values):
        rows = native.parse_audio_events({'audio_event': list(values)})
        co._on_update(tuple(receiver._apply(replace(r, received_at=now[0])) for r in rows))

    def advance(seconds):
        now[0] = BASE + timedelta(seconds=seconds)
        co._check_freshness()

    try:
        yield co, feed, advance
    finally:
        await co.async_stop()


@pytest.mark.parametrize('fault', ['missing_start', 'missing_end', 'cancel'])
async def test_incomplete_event_retains_fences_and_never_claims_return(lifecycle, fault):
    co, feed, advance = lifecycle
    members=(1,2)
    before={p:normal(p) for p in members}
    feed(*before.values())
    progress=[]
    entered=asyncio.Event()
    class Commands:
        announcement_fences={}
        source_fences={}
        sends=0
        async def async_player_status(self,p,*,is_current):
            assert is_current()
            return co._client.get(p)
        async def async_upload_announcement(self,*args,**kwargs):
            pass
        async def async_announce(self,players,filename,volume,*,is_current,on_send):
            assert is_current()
            self.sends+=1
            on_send()
            for p in members:
                if fault!='missing_start' or p!=2:
                    feed({'playerid':p,'eventype':5,'mode':'play','volume':25,
                          'plrepeat':0,'audiopath':'file:///'+filename})
                    co._playing.add(p)
            advance(119)
            if fault!='cancel':
                feed(before[1])
            if fault=='missing_start':
                feed(before[2])
            entered.set()
    commands=Commands()
    # Deliberately short prepared duration uses the UNCHANGED real +30s timeout.
    # Controlled metadata clock has already crossed all quiet windows; no end
    # evidence is supplied for the missing member. No timer monkeypatch.
    task=asyncio.create_task(report.async_group_report(lambda:None,commands,co,
        members,b'invented',.01,is_current=lambda:True,progress=progress.append))
    try:
        await asyncio.wait_for(entered.wait(),2)
        if fault=='cancel':
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
        else:
            with pytest.raises(TimeoutError):
                await asyncio.wait_for(task,32)
            assert not task.cancelled(), 'timeout came from the report deadline'
        assert progress[-1]['status']=='DEGRADED' and progress[-1]['restored']==0
        assert progress[-1]['completed']==(0 if fault=='cancel' else 1)
        assert progress[-1]['started']==(1 if fault=='missing_start' else 2)
        assert set(commands.announcement_fences)==set(members)
        with pytest.raises(native.AudioCommandError,match='unavailable'):
            await report.async_group_report(lambda:None,commands,co,members,b'invented',.01,
                is_current=lambda:True,progress=progress.append)
        assert commands.sends==1
    finally:
        if not task.done():
            task.cancel()
        await asyncio.gather(task,return_exceptions=True)
        for release in set(commands.announcement_fences.values()):
            release()


async def test_quiet_104_second_report_outlives_ordinary_metadata(lifecycle):
    co, feed, advance = lifecycle
    members = (1, 2, 3, 4, 5)
    before = {p: normal(p) for p in members}
    feed(*before.values())
    progress, sends, statuses = [], [], []
    entered, finish = asyncio.Event(), asyncio.Event()

    class Commands:
        announcement_fences = {}
        source_fences = {}

        async def async_player_status(self, p, *, is_current):
            assert is_current()
            statuses.append(p)
            return co._client.get(p)

        async def async_upload_announcement(self, *args, **kwargs):
            pass

        async def async_announce(self, players, filename, volume, *, is_current, on_send):
            assert is_current() and players == members and volume == 25
            sends.append((players, filename, volume))
            on_send()
            feed(*({'playerid': p, 'eventype': 5, 'mode': 'play', 'volume': 25,
                    'plrepeat': 0, 'audiopath': 'file:///' + filename} for p in members))
            co._playing.update(members)
            entered.set()
            await asyncio.wait_for(finish.wait(), 2)

    commands = Commands()
    task = asyncio.create_task(report.async_group_report(
        lambda: None, commands, co, members, b'invented', 104,
        is_current=lambda: True, progress=progress.append))
    try:
        await asyncio.wait_for(entered.wait(), 2)
        for second in (31, 61, 91, 103):
            advance(second)
            await asyncio.sleep(0)
            assert all(co.get(p) is None for p in members)
            assert progress[-1]['status'] == 'PENDING', 'quiet expiry is not event loss'
            assert statuses == list(members), 'no workaround status polling'
        advance(104)
        feed(*before.values())
        finish.set()
        await asyncio.wait_for(task, 2)
        assert progress[-1] == {'status': 'PASS', 'members': 5, 'started': 5,
                               'completed': 5, 'restored': 5,
                               'reason': 'native_restoration_verified'}
        assert len(sends) == 1
        assert not commands.announcement_fences
    finally:
        finish.set()
        if not task.done():
            task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        for release in set(commands.announcement_fences.values()):
            release()
