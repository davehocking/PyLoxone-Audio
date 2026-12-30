# What to try — PyLoxone Audio 0.2.4

- **Reusable media IDs:** supported Loxone Radio stations and indexed Local Library tracks can be saved for Home Assistant automations without tying the content ID to the picking room. The destination is still the Audio room or group you explicitly target. Use **Copy Media ID** on a confirmed group member where offered; a member without confirmed content won't supply a usable ID.
- **Grouped Local Library selection:** changing library content respects paused peers; it does not treat them as already playing.
- **Revised Audioserver Management:** use it to find room players, live groups and saved templates. The [native automation walkthrough](USER-GUIDE.md#pyloxone-audio-in-home-assistant-automations) covers picking supported content and using `loxone_audio.audio_announce` with an explicit Audio room or supported group target. Don't edit working stock automations merely to try the new actions.
- **AudioServer firmware availability** is enabled by default for eligible physical AudioServers. It can show an available update but cannot download or install firmware. Disable the update entity in Home Assistant if you don't want it.

TuneIn name search and saving Spotify for later replay are **not** part of the preview. There is no device/entity migration. See [Start here](START-HERE.md) for the tested stack and [update and rollback](UPDATING.md) for older or customised installations.

Thanks to Jo and the PyLoxone contributors, and to Sebastian for his contributions and tester feedback. See [notices](NOTICE.md) and [licence](LICENSE).
