"""Bug-only recovery via actual HA service/presentation with synthetic native transport."""
import asyncio
import copy
import pytest
from homeassistant.components.media_player import MediaPlayerEntityFeature as F
from homeassistant.exceptions import HomeAssistantError
from pyloxone_audio.native import AudioCommandError
from test_audio_grouping_ha import grouped_setup, audio_setup, action, row, structure


async def fixture(grouped_setup,monkeypatch):
    g=grouped_setup;g.source.clear();g.source.update(structure(14))
    entry,co,_=await g.setup();ids={e._audio_player_id:e.entity_id for e in co.audio_entities}
    await g.feed(entry,row('pair',tuple(range(1,11))))
    owner=co.audio_grouping;owner.native.timeout=.04
    started,release,finished=asyncio.Event(),asyncio.Event(),asyncio.Event()
    calls=[];returned=[row('pair',tuple(range(1,15)))];error=[None]
    async def request(command,reply_key,*,is_current,on_send=None,strict_reply=True):
        assert is_current() and strict_reply
        if on_send is not None:on_send()
        calls.append((command,reply_key))
        if reply_key=='dgroup_update_result':return {'id':'pair'}
        assert command=='audio/cfg/getsyncedplayers' and reply_key=='getsyncedplayers_result'
        started.set()
        try:
            await release.wait()
            if error[0] is not None:raise error[0]
            return copy.deepcopy(returned)
        finally:finished.set()
    monkeypatch.setattr(co.audio_commands,'_async_request',request)
    # Coordinator is the host itself; no secondary fake service owner.
    async def fail_change():
        with pytest.raises(HomeAssistantError):
            await co.hass.services.async_call('media_player','join',{'entity_id':ids[1],'group_members':[ids[p]for p in range(11,15)]},blocking=True)
    return g,entry,co,ids,owner,started,release,finished,calls,returned,error,fail_change


@pytest.mark.parametrize('after',['same','changed','empty'])
async def test_sent_failure_recovers_exact_native_state_without_reload(hass,grouped_setup,monkeypatch,after):
    g,entry,co,ids,owner,started,release,finished,calls,returned,error,fail_change=await fixture(grouped_setup,monkeypatch)
    returned[:]=[row('pair',tuple(range(1,11)))] if after=='same' else [row('pair',tuple(range(1,15)))] if after=='changed' else []
    try:
        await fail_change()
        assert owner.native.uncertain and owner.members(1) is None
        assert not hass.states.get(ids[1]).attributes.get('group_members')
        await asyncio.wait_for(started.wait(),.5)
        # Repeated publication coalesces; no automatic retry of read or mutation.
        owner.notify();owner.notify()
        release.set();await hass.async_block_till_done()
        assert not owner.native.uncertain
        expected=tuple(range(1,11)) if after=='same' else tuple(range(1,15)) if after=='changed' else (1,)
        assert owner.members(1)==tuple(ids[p]for p in expected)
        assert hass.states.get(ids[1]).attributes['group_members']==[ids[p]for p in expected]
        assert hass.states.get(ids[1]).attributes['supported_features'] & F.GROUPING
        assert calls==[('audio/cfg/dgroup/update/pair/'+','.join(map(str,range(1,15))),'dgroup_update_result'),('audio/cfg/getsyncedplayers','getsyncedplayers_result')]
        assert co.audio_grouping is owner and not owner.native._tasks and not owner.native._requests
    finally:release.set()


@pytest.mark.parametrize('invalid',[None,True,{},[{'group':'bad'}]])
async def test_invalid_read_keeps_failed_membership_uncertain(hass,grouped_setup,monkeypatch,invalid):
    g,entry,co,ids,owner,started,release,finished,calls,returned,error,fail_change=await fixture(grouped_setup,monkeypatch)
    # Return exact malformed type, not a parse-valid empty list.
    original=co.audio_commands._async_request
    async def bad(*args,**kwargs):
        value=await original(*args,**kwargs)
        return invalid if args[1]=='getsyncedplayers_result' else value
    monkeypatch.setattr(co.audio_commands,'_async_request',bad)
    try:
        await fail_change();await asyncio.wait_for(started.wait(),.5)
        release.set();await hass.async_block_till_done()
        assert owner.native.uncertain and owner.members(1) is None
        assert not hass.states.get(ids[1]).attributes.get('group_members')
        owner.notify();await hass.async_block_till_done()
        assert len(calls)==2 and not owner.native._tasks and not owner.native._requests
    finally:release.set()


@pytest.mark.parametrize('race',['newer','malformed','membership-aba','auth-aba','unload'])
async def test_stale_recovery_cannot_overwrite_newer_observation_or_owner(hass,grouped_setup,monkeypatch,race):
    g,entry,co,ids,owner,started,release,finished,calls,returned,error,fail_change=await fixture(grouped_setup,monkeypatch)
    try:
        await fail_change();await asyncio.wait_for(started.wait(),.5)
        if race=='newer':await g.callbacks[entry.entry_id]['callback']({owner.binding[1]:__import__('json').dumps({'audio_sync_event':[row('newer',(2,3))]})})
        elif race=='malformed':await g.callbacks[entry.entry_id]['callback']({owner.binding[1]:'{}'})
        elif race=='membership-aba':
            for players in ((2,3),tuple(range(1,11))):
                await g.callbacks[entry.entry_id]['callback']({owner.binding[1]:__import__('json').dumps({'audio_sync_event':[row('pair',players)]})})
        elif race=='auth-aba':
            for token in ('foreign','synthetic-token'):
                co.api.get_token_dict=lambda token=token:{'token':token};owner.notify()
        else:await owner.async_close()
        release.set();await hass.async_block_till_done()
        assert len(calls)==2
        if race=='newer':assert owner.members(2)==(ids[2],ids[3]) and owner.members(1)==(ids[1],)
        elif race=='membership-aba':assert owner.members(1)==tuple(ids[p]for p in range(1,11))
        else:assert owner.members(1) is None
        assert not owner.native._tasks and not owner.native._requests
    finally:release.set()
