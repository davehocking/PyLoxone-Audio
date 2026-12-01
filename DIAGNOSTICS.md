# Versions and audio diagnostics

Open **Audioserver Management → About PyLoxone-Audio** for version information and help with a problem. Opening About does not enable collection or operate your audio rooms.

## Collect a support ZIP

A Home Assistant administrator can:

1. Open **Enable diagnostics** in About. It opens the existing **Audio diagnostics** switch; turn it on deliberately.
2. Repeat the problem using your normal controls. No sound is recorded.
3. Reopen About, check the retained record range and choose **Download diagnostics (.zip)**.
4. Turn collection off with the same control when finished.

If there are no records, the download button is disabled: enable diagnostics and repeat the problem first. **Collection off does not prevent downloading earlier retained records.** First and last records are observations, not proof of uninterrupted coverage. The ZIP records known gaps, dropped events and export omissions.

The file stays on your device. Nothing is automatically uploaded. Inspect it before choosing where to share it.

## What the ZIP contains

- `diagnostics.json`: bounded state/error codes, timings and anonymous references used only within that export.
- `versions.json`: the backend-load version snapshot and build identity.
- `README.txt`: a short contents, coverage and omissions note.

It excludes usernames, credentials, tokens, IP addresses, unnecessary network/device/account identities, real room names, media titles and URLs, announcement text, raw household configuration and unrelated logs. Unknown fields and raw command routes are omitted. This is not a general Home Assistant diagnostic dump, and a command result does not prove physical playback.

## Understand the versions

About distinguishes installed package labels, loaded-code reports, the backend's captured build and the browser UI actually loaded. Open **Build details** for the full values. Labels can differ; package metadata alone does not prove which code is running. Missing values are shown as unavailable. **Copy version information** copies only those displayed version/build fields.

A browser/backend mismatch can mean cached UI; refresh the page normally. If an enhancement is incompatible, use the existing integration diagnostics and version information in Settings.

Diagnostics is optional and separate from the audio playback option in [setup](QUICKSTART.md). For a matching update or rollback, follow [Update and recover](UPDATING.md).
