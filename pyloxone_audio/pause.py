"""Fresh native pause-state qualification, shared by room and group callers."""
from datetime import datetime

def pause_already_satisfied(snapshot, player_id, now):
    if snapshot is None:
        return False
    if type(player_id) is not int or player_id < 1 or player_id > 2 ** 31 - 1:
        return False
    snapshot_player = snapshot.player_id
    if type(snapshot_player) is not int or snapshot_player < 1 or snapshot_player > 2 ** 31 - 1:
        return False
    if player_id != snapshot_player:
        return False
    if snapshot.native_mode != "pause" and snapshot.native_mode != "stop":
        return False
    power = snapshot.native_power
    if power is not None and power != "on" and power != "off":
        return False
    if snapshot.event_idle is not True:
        return False
    if snapshot.event_active is not False:
        return False
    received_at = snapshot.received_at
    if isinstance(received_at, datetime) is False:
        return False
    if isinstance(now, datetime) is False:
        return False
    if received_at.utcoffset() is None:
        return False
    if now.utcoffset() is None:
        return False
    age = (now - received_at).total_seconds()
    if age < 0:
        return False
    if age > 30:
        return False
    return True
