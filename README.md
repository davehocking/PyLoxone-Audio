# PyLoxone-Audio

**Trying Audio 0.2.4?** Use the [side-by-side tester installer and Start Here guide](preview-build/0.2.4/README.md). It leaves stock PyLoxone in place and does not migrate devices or entities. The rest of this page describes the published 0.2.1 library and reference adapter, not the 0.2.4 installer.

Audio features for [PyLoxone](https://github.com/JoDehli/PyLoxone), using the music accounts already configured in Loxone and the existing Home Assistant room players. No second integration or separate audio login.

**Library 0.2.1** and **reference audio adapter 0.2.1** must be updated together. The upstream PyLoxone host version is a separate compatibility baseline. Installing the Python library alone does not replace the host integration or its frontend.

## What it adds

- Now-playing information, artwork, Browse and Search for supported Local Library, Spotify and radio sources.
- Playback, volume, source selection and supported seeking; Line-In mutes/unmutes instead of pausing external equipment.
- Temporary groups, saved presets, and playback controls for Config fixed groups without changing their membership.
- A group-named **Media Controls** view and **Audioserver Management**.
- Announcements to an explicitly selected speaker, dynamic group or Config fixed group.
- Version information and optional local diagnostic downloads.

## See it in action

A look at the real interface in dark mode: manage speakers and groups, browse music, and use your existing Home Assistant room players. Personal room and account labels have been redacted.

![Audioserver Management dark mode](docs/images/audioserver-management-dark.png)

**[Take the visual tour →](docs/UI-TOUR.md)** — group controls, music browsing, the native player and the phone-width layout.

## Required setup

Use a matching host adapter. In **Settings → Devices & services → Loxone**, open the existing entry's options:

1. Set **Audioserver host** to your Audio Server's hostname or IP address.
2. Enable **Use Audio Server player play/pause (experimental; off by default)** (`audioserver_playback`).
3. Save.

Despite its name, that option also enables browsing, source selection and return, supported seeking, Shuffle/Repeat, announcements and enhanced grouping. **Audio diagnostics** is separate and optional. Keep music accounts configured in Loxone; native Spotify does not require a separate Home Assistant Spotify login.

## Compatibility and installation

The reference adapter targets PyLoxone's extracted `pyloxone-api` architecture. It requires the guarded-send/observer API extension: unmodified `pyloxone-api==0.6.1` does not provide that interface. Do not replace the dependency with stock 0.6.1 or copy this adapter over an arbitrary host version. See the [version-bound adapter guide](https://github.com/davehocking/PyLoxone-Audio/blob/main/adapters/pyloxone/jo-review/README.md) for the exact host base and dependency requirements.

**Technology trial:** A [version-pinned manual preview](https://github.com/davehocking/PyLoxone-Audio/tree/main/preview-build) bundles the matching integration/UI and patched API so it can be tried before upstream adoption. It is **not a general upgrade or HACS release**: read its exact version requirements, update/overwrite warning and backup instructions first.

For standalone library development on Python 3.14 or newer:

```sh
python -m pip install PyLoxone-Audio==0.2.1
```

Home Assistant users should obtain the matching integration through its supported installation route rather than manually running pip in Home Assistant OS. A nested preview directory is not a HACS repository.

## Guides

- [Players and groups](https://github.com/davehocking/PyLoxone-Audio/blob/main/USER-GUIDE.md)
- [Groups and presets](https://github.com/davehocking/PyLoxone-Audio/blob/main/GROUPS.md)
- [Announcements and automations](https://github.com/davehocking/PyLoxone-Audio/blob/main/AUTOMATIONS.md)
- [Update and recovery](https://github.com/davehocking/PyLoxone-Audio/blob/main/UPDATING.md)
- [Local diagnostics](https://github.com/davehocking/PyLoxone-Audio/blob/main/DIAGNOSTICS.md)
- [Release notes](https://github.com/davehocking/PyLoxone-Audio/blob/main/RELEASE-NOTES-0.2.1.md)

## Limits

Source controls depend on the player's current state and advertised capability. Previous-source bookmarks are held in memory and may be lost on reload/restart; position return is best effort and does not reconstruct an entire queue. Fixed-group membership remains controlled by Loxone Config. Multiple supported announcement target types do not imply arbitrary concurrent announcements. A command acknowledgement is not acoustic confirmation in every room.

## Developers and credits

For UI work, start with the [design language](DESIGN.md), its [approved/proposed/deployed visual references](docs/design/README.md) and the [UI change checklist](docs/design/CHECKLIST.md). The gallery distinguishes the private development snapshot from this published baseline; it is not an installation or release claim.

The Home Assistant-independent library owns Audio Server commands, events and source policies. The host adapter owns setup, entities and cleanup and supplies current authentication. See [API](https://github.com/davehocking/PyLoxone-Audio/blob/main/API.md) and [contribution/testing](https://github.com/davehocking/PyLoxone-Audio/blob/main/CONTRIBUTING-RELEASE.md).

Built on PyLoxone and its contributors' work. Thanks to Sebastian (@SebastianEitzert) for his contributions. Development is human-directed with LLM assistance. [Apache-2.0](https://github.com/davehocking/PyLoxone-Audio/blob/main/LICENSE); existing [notices](https://github.com/davehocking/PyLoxone-Audio/blob/main/NOTICE.md) are retained. The separate communication API retains its own licence.