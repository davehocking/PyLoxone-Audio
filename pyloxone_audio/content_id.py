"""Pure scoped native content codec; Qwen541 bodies, primary contract/review."""
from urllib.parse import quote, unquote
from .projection import NativeContentReference, _scope_token, _path_kind

def encode_native_content_id(reference: NativeContentReference, player_id: int) -> str | None:
    if type(reference) is not NativeContentReference:
        return None
    if type(player_id) is not int:
        return None
    if not 1 <= player_id <= 2147483647:
        return None
    if not _scope_token(reference.server_id):
        return None
    kind = _path_kind(reference.native_id)
    if kind is None:
        return None
    if kind[0] != reference.service or kind[1] != reference.media_type:
        return None
    if reference.service == "spotify":
        if not _scope_token(reference.account):
            return None
    elif reference.account != "":
        return None
    out = "pyloxone-native:v1:"
    out += reference.server_id
    out += ":"
    out += str(player_id)
    out += ":"
    out += reference.service
    out += ":"
    out += reference.account
    out += ":"
    out += quote(reference.native_id, safe="")
    return out


def decode_native_content_id(content_id: object, server_id: str, player_id: int) -> NativeContentReference | None:
    if type(content_id) is not str:
        return None
    if len(content_id) > 4096:
        return None
    if not _scope_token(server_id):
        return None
    if type(player_id) is not int:
        return None
    if not 1 <= player_id <= 2147483647:
        return None
    parts = content_id.split(":")
    if len(parts) != 7:
        return None
    if parts[0] != "pyloxone-native" or parts[1] != "v1":
        return None
    if parts[2] != server_id:
        return None
    if parts[3] != str(player_id):
        return None
    try:
        native_id = unquote(parts[6], encoding="utf-8", errors="strict")
    except UnicodeError:
        return None
    kind = _path_kind(native_id)
    if kind is None:
        return None
    if kind[0] != parts[4]:
        return None
    reference = NativeContentReference(parts[4], parts[5], server_id, native_id, kind[1])
    if encode_native_content_id(reference, player_id) != content_id:
        return None
    return reference


