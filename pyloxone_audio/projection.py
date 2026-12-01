"""Portable native identity/clock projection; no replay or currentness authority.

Added in isolated projection457. Caller must qualify room, source/account and
availability; returned native IDs alone are not globally replayable.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
import re
from urllib.parse import unquote
from .native import AudioZoneMetadata, _seconds
from .catalogue import ConfiguredSource


@dataclass(frozen=True, slots=True)
class NativeContentReference:
    service: str
    account: str
    server_id: str
    native_id: str
    media_type: str


@dataclass(frozen=True, slots=True)
class NativeMediaProjection:
    reference: NativeContentReference | None
    media_content_id: str | None
    media_content_type: str | None
    media_position: int | None
    media_position_updated_at: datetime | None

    def standard_fields(self) -> dict:
        """Exactly the standard quartet; scope stays in reference, never flattened."""
        return dict(media_content_id=self.media_content_id,
                    media_content_type=self.media_content_type,
                    media_position=self.media_position,
                    media_position_updated_at=self.media_position_updated_at)


def _scope_token(value: object) -> bool:
    return type(value) is str and re.fullmatch(r"[A-Za-z0-9_-]{1,128}", value) is not None


def _path_kind(path: object) -> tuple[str, str] | None:
    if type(path) is not str:
        return None
    for prefix, service, kind in (
        ("spotify:track:", "spotify", "music"),
        ("spotify:episode:", "spotify", "podcast"),
        ("library:local:track:", "library", "music"),
        ("tunein:station:", "tunein", "channel"),
        ("loxoneradio:station:", "loxoneradio", "channel"),
    ):
        if not path.startswith(prefix):
            continue
        token = path[len(prefix):]
        if re.fullmatch(r"[A-Za-z0-9_.%+-]{1,1024}", token) is None:
            return None
        if re.search(r"%(?![0-9A-Fa-f]{2})", token):
            return None
        try:
            decoded = unquote(token, encoding="utf-8", errors="strict")
        except UnicodeError:
            return None
        if ".private" in decoded or not all(c.isalnum() or c in "._-+" for c in decoded):
            return None
        return service, kind
    return None


def qualified_native_reference(
    snapshot: AudioZoneMetadata | None, source: ConfiguredSource | None,
    server_id: str, *, account_bound: bool, available: bool,
) -> NativeContentReference | None:
    if available is not True:
        return None
    if type(snapshot) is not AudioZoneMetadata or type(source) is not ConfiguredSource:
        return None
    if type(snapshot.player_id) is not int or snapshot.player_id <= 0:
        return None
    if snapshot.event_idle is not True or snapshot.event_active is not False:
        return None
    if snapshot.native_mode not in ("play", "pause", "stop"):
        return None
    kind = _path_kind(snapshot.audio_path)
    if kind is None:
        return None
    service, media_type = kind
    if not _scope_token(server_id):
        return None
    if source.service != service or source.input_id != "":
        return None
    if service == "spotify":
        if snapshot.source != "Spotify":
            return None
        if account_bound is not True or not _scope_token(source.account):
            return None
    elif source.account != "":
        return None
    if service == "library" and snapshot.source != "Local Library":
        return None
    if service == "tunein" and snapshot.source != "TuneIn":
        return None
    if service == "loxoneradio" and snapshot.source != "Loxone Radio":
        return None
    return NativeContentReference(service, source.account, server_id, snapshot.audio_path, media_type)


def observed_native_position(
    snapshot: AudioZoneMetadata | None, *, now: datetime, available: bool,
) -> tuple[int | None, datetime | None]:
    if available is not True:
        return (None, None)
    if type(snapshot) is not AudioZoneMetadata:
        return (None, None)
    if snapshot.event_idle is not True or snapshot.event_active is not False:
        return (None, None)
    kind = _path_kind(snapshot.audio_path)
    if kind != ("spotify", "music") and kind != ("library", "music"):
        return (None, None)
    if kind == ("spotify", "music") and snapshot.source != "Spotify":
        return (None, None)
    if kind == ("library", "music") and snapshot.source != "Local Library":
        return (None, None)
    if snapshot.control_mode not in ("play", "pause"):
        return (None, None)
    permissions = snapshot.playback_restrictions
    if type(permissions) is int and permissions >= 0 and permissions & 32:
        pass
    else:
        return (None, None)
    position = _seconds(snapshot.position)
    duration = _seconds(snapshot.duration)
    if position is None or duration is None or duration <= 0 or position > duration:
        return (None, None)
    observed = snapshot.position_updated_at
    if type(now) is not datetime or type(observed) is not datetime:
        return (None, None)
    if now.utcoffset() is None or observed.utcoffset() is None:
        return (None, None)
    age = (now - observed).total_seconds()
    if age < 0 or age > 30:
        return (None, None)
    return (int(position), observed)


def project_native_media(
    snapshot: AudioZoneMetadata | None, source: ConfiguredSource | None,
    server_id: str, *, account_bound: bool, available: bool, now: datetime,
) -> NativeMediaProjection:
    reference = qualified_native_reference(
        snapshot, source, server_id, account_bound=account_bound, available=available,
    )
    position, observed = observed_native_position(snapshot, now=now, available=available)
    return NativeMediaProjection(
        reference, reference.native_id if reference is not None else None,
        reference.media_type if reference is not None else None, position, observed,
    )
