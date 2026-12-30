# Start here — PyLoxone Audio 0.2.4 tester preview

This is a **manual, side-by-side installation**. PyLoxone Audio (`loxone_audio`) runs alongside stock PyLoxone (`loxone`); it does not take over its devices, entity IDs or automations. It is not a Marketplace/HACS listing, a PyPI release or the future migration release.

**Tested together:** Home Assistant Core **2026.12.4** on HAOS **18.4**, stock PyLoxone **0.17.0** selecting released `pyloxone-api` **0.8.0**, and companion PyLoxone UI **0.6.4** where used. Audio declares `pyloxone-api>=0.7.3`, but that lower bound does **not** make stock 0.16.0 a safe match: Core can install and import different API versions on that stack. Do not boot a mixed pair. Later versions are not capped in the package, but are not certified by this preview.

## Before copying anything

1. Read [Update, rollback and customised installs](UPDATING.md) if an older Audio preview or custom PyLoxone is installed. If you cannot establish what is installed or a safe path to the tested baseline, stop rather than overwrite it.
2. Download a full Home Assistant backup to another machine. Keep the complete prior component folders and versions separately; do not store backups under `custom_components`.
3. Check the ZIP with the separate `SHA256SUMS` from the [0.2.4 download page](https://github.com/davehocking/PyLoxone-Audio/tree/main/preview-build/0.2.4). Extract it to a new directory, then run `sha256sum -c SHA256SUMS` **from the extracted directory**. Stop if anything does not match. These guides take precedence over historical links in the unchanged wheel's description.

## Install beside stock PyLoxone

Use a terminal or filesystem access that remains available while **Home Assistant Core** is stopped. In a supported HAOS administration shell, use `ha core stop` and confirm Core is stopped. Do not stop HAOS or the Supervisor. Copy only `custom_components/loxone_audio` from the extracted ZIP into the active configuration's `custom_components` folder. Do not replace `custom_components/loxone`, mix files from different Audio copies or run pip in an add-on. The wheel must stay in `_wheels` inside the new folder: Core installs it from the hash-pinned `/config` path in the manifest.

For a terminal copy, set `UNPACKED` to the extracted directory and `CONFIG_DIR` to the active configuration directory (`/config` on HAOS in the usual terminal add-on). Check both paths before running the block. For an existing `loxone_audio` directory, use the [update procedure](UPDATING.md) instead.

```sh
set -eu
: "${UNPACKED:?Set the extracted ZIP directory}"
: "${CONFIG_DIR:?Set the active configuration directory}"
test -d "$CONFIG_DIR"
test -f "$UNPACKED/custom_components/loxone_audio/manifest.json"
test ! -L "$CONFIG_DIR/custom_components"
test ! -e "$CONFIG_DIR/custom_components/loxone_audio"
test ! -L "$CONFIG_DIR/custom_components/loxone_audio"
mkdir -p "$CONFIG_DIR/custom_components"
cp -R "$UNPACKED/custom_components/loxone_audio" "$CONFIG_DIR/custom_components/loxone_audio"
```

Start Core (`ha core start` on HAOS), check its logs and refresh the browser. In **Settings → Devices & services → Add integration**, look for **PyLoxone Audio**. Enter the Miniserver connection and Audio Server host, keep TLS verification enabled where applicable, and select **Enable native Audio Server playback** to enable the enhanced controls and matching frontend. **Leave “Legacy config-entry ID to adopt” empty.** The form may expose experimental adoption fields, but adoption is outside this preview; do not use it. For an already installed independent Audio entry, reuse it; do not add a duplicate.

Start by checking that both integrations load and that an Audio room can Browse. The preview adds its own Audio entities; your stock entity references stay as they were. See [What to try](RELEASE-NOTES-0.2.4.md), the [player and automation guide](USER-GUIDE.md) and [rollback](UPDATING.md). No physical playback endorsement is implied by the package checks.
