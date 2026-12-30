# Using PyLoxone Audio 0.2.4

Use the [side-by-side installation guide](START-HERE.md) first. Only target players that belong to the **PyLoxone Audio** integration; stock PyLoxone is separate. In **Audioserver Management**, find room players, live groups and saved templates. You can also open a room player from Home Assistant and use **Browse** for supported content. Loxone Config owns fixed-group membership.

## PyLoxone Audio in Home Assistant automations

1. Create a new test automation or script instead of modifying a working stock one. In its action editor, add **Media player: Play specified media** (`media_player.play_media`) and select an eligible PyLoxone Audio room or group. **Play media** (`media_player.media_play`) is a different action for resuming playback.
2. Under **Media**, choose **Pick media**. Select a supported Loxone Radio station or indexed Local Library track and save the action. The supported reusable content ID identifies the item, not the destination; keep an explicit destination in the action. This preview does not add TuneIn name search or saved Spotify replay.
3. When a confirmed group member offers **Copy Media ID**, use it to copy that currently confirmed item for reuse in an action. If the member doesn't offer it, pick the item directly instead. Grouped Local Library selection respects paused peers.
4. For an announcement, use the registered `loxone_audio.audio_announce` action. Select the intended Audio player or supported group target and provide the announcement media as `media_content_id`. If the visual editor does not expose that action, use the action's YAML editor. Verify a new action only against the intended target and volume; a returned acknowledgement does not prove sound in every room.

## AudioServer firmware notifications

The Update entity is enabled by default for eligible physical AudioServers. It checks Loxone's public availability feed; it does not send device identifiers, download firmware or install it. Disable that entity in Home Assistant to opt out. An absent entity or unavailable version is not evidence that the server is up to date.

[Other changes and limits](RELEASE-NOTES-0.2.4.md) · [Update and recovery](UPDATING.md)
