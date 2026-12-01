"""Pure validation only: no topology, network, ownership or report policy."""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class AnnouncementOptions:
    kind: str
    explicit: bool
    volume_percent: int

def normalize_announcement_options(extra, current_volume):
    if extra is None:
        extra = {}
    if type(extra) is not dict:
        raise ValueError("Invalid announcement options")
    explicit = 'announcement_target' in extra
    kind = extra.get('announcement_target', 'speaker')
    if type(kind) is not str or kind not in ('speaker', 'dynamic_group', 'fixed_group'):
        raise ValueError("Invalid announcement target")
    if explicit and 'daily_report_group' in extra:
        raise ValueError("Conflicting announcement policy")
    if 'volume' in extra:
        volume = extra['volume']
    elif kind == 'speaker':
        volume = current_volume
    else:
        raise ValueError("Explicit group volume required")
    if type(volume) not in (int, float) or not 0 <= volume <= 1 or not isfinite(volume):
        raise ValueError("Invalid announcement volume")
    return AnnouncementOptions(kind, explicit, int(volume * 100))

def validate_announcement_members(members, *, singleton=False):
    if type(members) not in (list, tuple) or not 1 <= len(members) <= 256 or singleton and len(members) != 1:
        raise ValueError("Invalid announcement members")
    seen = set()
    result = []
    for player in members:
        if type(player) is not int or not 1 <= player <= 2147483647 or player in seen:
            raise ValueError("Invalid announcement members")
        seen.add(player)
        result.append(player)
    return tuple(result)
