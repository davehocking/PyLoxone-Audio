"""Bug-only exact-room native path through real HA services; synthetic external I/O."""
import asyncio
import pytest
from homeassistant.exceptions import HomeAssistantError
from custom_components.loxone.const import SENDDOMAIN
from test_audio_grouping_ha import grouped_setup, audio_setup, action, row


@pytest.mark.parametrize('service', ['standard', 'explicit'])
@pytest.mark.parametrize('topology', ['dynamic', 'independent', 'fixed'])
@pytest.mark.parametrize('level', [None, 10])
async def test_exact_room_native_acceptance_without_passive_ack(hass, grouped_setup, monkeypatch, service, topology, level):
    g = grouped_setup
    fixed_id = 'eeeeeeee-2222-3333-4444555555555555'
    if topology == 'fixed':
        for p in (1, 2):
            g.source['controls'][action(p)]['details']['playerGroup'] = fixed_id
        g.source['controls'][fixed_id] = {'uuidAction': fixed_id, 'type': 'AudioPlayerGroup', 'name': 'Synthetic fixed', 'details': {'controls': [{'uuid': action(p)} for p in (1, 2)]}}
    entry, co, ids = await g.setup()
    co.audio_grouping.native.timeout = .1
    await g.feed(entry, *([] if topology == 'independent' else [row('pair', (1, 2), 'static' if topology == 'fixed' else 'dynamic')]))
    if level is not None:
        await g.callbacks[entry.entry_id]['callback']({'volume-1': level, 'volume-2': 38})
    await hass.async_block_till_done()
    native, bus = [], []
    async def request(command, reply_key, *, is_current, on_send, strict_reply=True):
        assert is_current()
        on_send()
        native.append((command, reply_key))
        # No volume feedback: native acceptance must not invent a new level.
        return True
    monkeypatch.setattr(co.audio_commands, '_async_request', request)
    remove = hass.bus.async_listen(SENDDOMAIN, lambda event: bus.append(dict(event.data)))
    target = g.entities[ids[1]]
    before = (target._room_volume_percent, g.entities[ids[2]]._room_volume_percent, co.audio_grouping.native.snapshot)
    try:
        if service == 'standard' and topology == 'independent':
            # The ordinary independent standard slider is deliberately unchanged.
            await hass.services.async_call('media_player', 'volume_set', {'volume_level': .45}, target={'entity_id': ids[1]}, blocking=True)
            await hass.async_block_till_done()
            assert native == [] and bus == [{'uuid': action(1), 'value': 'volume/45'}]
        else:
            domain, name, data = ('media_player', 'volume_set', {'volume_level': .45}) if service == 'standard' else ('loxone', 'audio_room_volume', {'volume_percent': 45})
            await hass.services.async_call(domain, name, data, target={'entity_id': ids[1]}, blocking=True)
            await hass.async_block_till_done()
            assert native == [('audio/1/volume/45', 'volume_result')]
            assert bus == []
        assert (target._room_volume_percent, g.entities[ids[2]]._room_volume_percent, co.audio_grouping.native.snapshot) == before
        assert not co.audio_grouping.native._requests and not co.audio_grouping.native._tasks and not co.audio_grouping.native._scope
    finally:
        remove()


@pytest.mark.parametrize('failure', ['false', 'malformed', 'timeout', 'source-aba', 'membership-aba', 'auth-aba', 'cancel'])
async def test_native_room_failure_never_falls_back_or_revives(hass, grouped_setup, monkeypatch, failure):
    g = grouped_setup
    entry, co, ids = await g.setup()
    await g.feed(entry, row('pair', (1, 2)))
    await g.callbacks[entry.entry_id]['callback']({'volume-1': 10, 'volume-2': 38})
    await hass.async_block_till_done()
    native, bus = [], []
    owner = co.audio_grouping
    owner.native.timeout = .1
    entity = g.entities[ids[1]]
    async def request(command, reply_key, *, is_current, on_send, strict_reply=True):
        assert is_current()
        on_send()
        native.append((command, reply_key))
        if failure == 'false': return False
        if failure == 'malformed': return {'accepted': True}
        if failure == 'timeout': await asyncio.Future()
        if failure == 'cancel': raise asyncio.CancelledError()
        if failure == 'source-aba':
            for value in (1, 0):
                entity._source_generation = value
                owner.native.observe_current()
        elif failure == 'membership-aba':
            for members in ((1, 3), (1, 2)):
                await g.callbacks[entry.entry_id]['callback']({owner.binding[1]: __import__('json').dumps({'audio_sync_event': [row('pair', members)]})})
        else:
            for token in ('changed', 'synthetic-token'):
                co.api.get_token_dict = lambda token=token: {'token': token}
                owner.native.observe_current()
        assert not is_current()
        return True
    monkeypatch.setattr(co.audio_commands, '_async_request', request)
    remove = hass.bus.async_listen(SENDDOMAIN, lambda event: bus.append(dict(event.data)))
    try:
        expected = asyncio.CancelledError if failure == 'cancel' else HomeAssistantError
        with pytest.raises(expected):
            await hass.services.async_call('loxone', 'audio_room_volume', {'volume_percent': 45}, target={'entity_id': ids[1]}, blocking=True)
        await hass.async_block_till_done()
        assert native == [('audio/1/volume/45', 'volume_result')] and bus == []
        assert not owner.native._requests and not owner.native._tasks and not owner.native._scope
        assert entity._room_volume_percent == 10
    finally:
        remove()
