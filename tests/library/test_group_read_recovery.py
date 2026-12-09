"""Typed grouping read validation and cleanup-currentness, no HA imports or network."""
import asyncio
import pytest
from pyloxone_audio.native import AudioCommandError, AudioServerCommands
from test_audio_grouping import SERVER, identities, row


@pytest.mark.parametrize('data',[
    [],[row('dynamic',(1,2))],[row('fixed',(3,4),'static'),row('dynamic',(1,2))],
    None,True,{},[{'group':'bad'}],[row('bad',(1,1))],[row('bad',(1,99))],
])
async def test_typed_group_read_validates_complete_bound_snapshot(monkeypatch,data):
    commands=AudioServerCommands('synthetic.invalid',lambda:('synthetic-user','synthetic-token'))
    calls=[]
    async def request(command,key,*,is_current,strict_reply):
        assert is_current() and strict_reply
        calls.append((command,key))
        return data
    monkeypatch.setattr(commands,'_async_request',request)
    try:
        good=isinstance(data,list) and (not data or data[0].get('group') in ('dynamic','fixed'))
        if good:
            assert await commands.async_read_groups(SERVER,identities(),is_current=lambda:True)=={'audio_sync_event':data}
        else:
            with pytest.raises(AudioCommandError):await commands.async_read_groups(SERVER,identities(),is_current=lambda:True)
        assert calls==[('audio/cfg/getsyncedplayers','getsyncedplayers_result')]
    finally:await commands.async_close()


@pytest.mark.parametrize('change',['closed','superseded','cancel','timeout'])
async def test_group_read_never_returns_success_after_boundary(monkeypatch,change):
    commands=AudioServerCommands('synthetic.invalid',lambda:('synthetic-user','synthetic-token'))
    valid=[True];calls=[]
    async def request(*args,**kwargs):
        calls.append(args)
        if change=='closed':commands._closed=True
        elif change=='superseded':valid[0]=False
        elif change=='cancel':raise asyncio.CancelledError()
        else:raise AudioCommandError('synthetic timeout')
        return [row('pair',(1,2))]
    monkeypatch.setattr(commands,'_async_request',request)
    try:
        with pytest.raises(asyncio.CancelledError if change=='cancel' else AudioCommandError):
            await commands.async_read_groups(SERVER,identities(),is_current=lambda:valid[0])
        assert len(calls)==1
    finally:await commands.async_close()
