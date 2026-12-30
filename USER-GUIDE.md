# Using PyLoxone audio

For the side-by-side 0.2.4 tester preview, use the [0.2.4 player and automation guide](preview-build/0.2.4/USER-GUIDE.md). The instructions below describe the 0.2.1 reference adapter.

Complete the [required setup](README.md#required-setup), then use the existing room media players. Open Browse for supported music sources. Available playback and seek controls depend on the source and current state; Line-In controls mute/unmute, not the external player.

Open **Audioserver Management** for Rooms & Speakers, deployed groups and saved presets. **Media Controls** on a group opens that group's playback view; room controls stay room-scoped. Config groups show **Membership locked** because only Loxone Config changes their membership; playback and volume remain available.

See [groups and presets](GROUPS.md) for volume behaviour, [announcements](AUTOMATIONS.md) for explicit targets and [local diagnostics](DIAGNOSTICS.md) when reporting a problem.
