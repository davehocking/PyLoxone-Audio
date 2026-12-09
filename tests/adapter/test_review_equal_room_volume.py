"""Independent-review B2-01 owning regression; synthetic I/O only."""
import asyncio
import pytest
from homeassistant.exceptions import HomeAssistantError
from custom_components.loxone.const import SENDDOMAIN
from test_audio_grouping_ha import grouped_setup, audio_setup, action, row


@pytest.mark.parametrize('service,topology', [
    ('explicit', 'independent'), ('explicit', 'dynamic'), ('explicit', 'fixed'),
    ('standard', 'dynamic'), ('standard', 'fixed'),
])
@pytest.mark.parametrize('queued', [False, True])
@pytest.mark.parametrize('ack', ['accepted', 'rejected', 'malformed', 'missing'])
async def test_equal_room_level_still_requires_current_native_ack(
    hass, grouped_setup, monkeypatch, service, topology, queued, ack,
):
    g = grouped_setup
    fixed_id = 'eeeeeeee-2222-3333-4444555555555555'
    if topology == 'fixed':
        for p in (1, 2):
            g.source['controls'][action(p)]['details']['playerGroup'] = fixed_id
        g.source['controls'][fixed_id] = {
            'uuidAction': fixed_id, 'type': 'AudioPlayerGroup',
            'name': 'Synthetic fixed',
            'details': {'controls': [{'uuid': action(p)} for p in (1, 2)]},
        }
    entry, co, ids = await g.setup()
    owner = co.audio_grouping.native
    owner.timeout = .1
    await g.feed(entry, *([] if topology == 'independent' else [
        row('pair', (1, 2), 'static' if topology == 'fixed' else 'dynamic')
    ]))
    await g.callbacks[entry.entry_id]['callback']({
        'volume-1': 10 if queued else 45, 'volume-2': 38,
    })
    await hass.async_block_till_done()
    snapshot = owner.snapshot
    native, bus = [], []

    async def request(command, reply_key, *, is_current, on_send, strict_reply=True):
        assert is_current()
        on_send()
        native.append((command, reply_key))
        if ack == 'missing':
            await asyncio.Future()
        return {'accepted': True} if ack == 'malformed' else ack == 'accepted'

    monkeypatch.setattr(co.audio_commands, '_async_request', request)
    remove = hass.bus.async_listen(SENDDOMAIN, lambda event: bus.append(dict(event.data)))
    pending = None
    lock_owned = False
    try:
        if queued:
            await owner._lock.acquire()
            lock_owned = True
        domain, name, data = (
            ('media_player', 'volume_set', {'volume_level': .45})
            if service == 'standard' else
            ('loxone', 'audio_room_volume', {'volume_percent': 45})
        )
        pending = asyncio.create_task(hass.services.async_call(
            domain, name, data, target={'entity_id': ids[1]}, blocking=True,
        ))
        if queued:
            async with asyncio.timeout(.5):
                while not owner._tasks:
                    await asyncio.sleep(0)
            await g.callbacks[entry.entry_id]['callback']({'volume-1': 45})
            assert native == []
            owner._lock.release()
            lock_owned = False
        if ack == 'accepted':
            await pending
        else:
            with pytest.raises(HomeAssistantError):
                await pending
        await hass.async_block_till_done()
        assert native == [('audio/1/volume/45', 'volume_result')]
        assert bus == []
        assert g.entities[ids[1]]._room_volume_percent == 45
        assert g.entities[ids[2]]._room_volume_percent == 38
        assert owner.snapshot == snapshot and not owner.uncertain
        assert not owner._requests and not owner._tasks and not owner._scope
    finally:
        if lock_owned:
            owner._lock.release()
        if pending is not None and not pending.done():
            pending.cancel()
            await asyncio.gather(pending, return_exceptions=True)
        remove()
