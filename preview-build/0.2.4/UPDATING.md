# Update, rollback and customised installs — 0.2.4

First check the [tested stack and backup instructions](START-HERE.md). Compare the actual component versions, not just a catalogue label. Leave stock PyLoxone's API requirement unchanged. If you need to move stock and Audio together from an older stack, prepare both before stopping Core, then put both matched component trees in place **before** starting it. Use released stock 0.17.0 from [PyLoxone upstream](https://github.com/JoDehli/PyLoxone/releases/tag/0.17.0), not a stock copy from this ZIP. If you cannot do a matched update safely, or cannot recover both components together, stop.

## Replace an earlier standalone Audio preview

Keep the existing independent Audio entry, its settings and dashboards. With Core confirmed stopped, move the complete old `custom_components/loxone_audio` outside `custom_components`, then copy the complete new one into its place. Never merge the directories. Keep a recoverable full HA backup too.

For a terminal copy, set `CONFIG_DIR` and `UNPACKED` as in [Start here](START-HERE.md). Set `RECOVERY` to a new absolute directory **outside the active configuration tree** on the same configuration volume and accessible with Core stopped. If you cannot use a same-volume location outside the config tree, use the supported full-backup recovery route; do not use the block below. Don't start Core until the whole copy and checksum verification have finished. If either fails, leave Core stopped and restore the retained preimage or full backup.

```sh
set -eu
: "${CONFIG_DIR:?Set the active configuration directory}"
: "${UNPACKED:?Set the extracted ZIP directory}"
: "${RECOVERY:?Set a new absolute recovery directory outside the config tree}"
config=$(cd "$CONFIG_DIR" && pwd -P)
case "$RECOVERY" in /*) ;; *) exit 1 ;; esac
parent=$(cd "$(dirname "$RECOVERY")" && pwd -P)
name=$(basename "$RECOVERY")
case "$name" in .|..|/) exit 1 ;; esac
recovery="$parent/$name"
case "$recovery" in "$config"|"$config"/*) exit 1 ;; esac
live="$config/custom_components/loxone_audio"
test ! -L "$config/custom_components"
test -d "$live" && test ! -L "$live" || exit 1
test -f "$UNPACKED/custom_components/loxone_audio/manifest.json"
test "$(stat -c %d "$parent")" = "$(stat -c %d "$live")"
mkdir "$recovery"
mv "$live" "$recovery/loxone_audio"
cp -R "$UNPACKED/custom_components/loxone_audio" "$live"
```

Verify the copied folder against the `custom_components/loxone_audio/` entries in the ZIP checksum file. Start Core and check both integration entries and Browse before using automations. The new Audio UI registers automatically when playback is enabled. Refresh the browser. Remove only an obsolete Audio module URL you previously added yourself; keep unrelated dashboard resources and the separate PyLoxone UI. If you're not sure what owns a URL, leave it alone and ask before removing it.

## Rollback without migrating entities

- **New test install:** if you added the separate test entry, remove only that entry via **Settings → Devices & services**. This removes its preview entities, not stock ones. Stop Core, then move the preview `loxone_audio` directory out of `custom_components`. Leave stock alone if its version did not change. Use the full backup if you need to restore configuration as well.
- **Update of a standalone preview:** do not remove its existing entry. With Core stopped, first move the new `custom_components/loxone_audio` directory to another unused path outside `custom_components`. Move the retained complete `loxone_audio` back to its original path. Do not overlay old files on new files. If stock changed in the same operation, restore the matching previous pair before one Core start; do not force-install an API version. If Core's dependencies, entries or configuration cannot be returned to the prior state by the supported route, restore the full pre-test backup, not just the component files. Restart only once the intended pair is in place, then confirm the previous entries, versions and expected entities.
- **Custom or legacy installations:** use the full pre-test backup if you changed more than the independent preview directory. Keep this preview off any system where you cannot restore the prior PyLoxone and Audio configuration together.

For a standalone directory rollback only, reuse the same absolute `RECOVERY` path from the update, with Core still stopped. The following keeps the rejected tree next to the retained preimage rather than deleting it. If any step refuses, keep Core stopped and check the paths or use the full backup.

```sh
set -eu
: "${CONFIG_DIR:?Set the active configuration directory}"
: "${RECOVERY:?Set the exact recovery directory from the update}"
config=$(cd "$CONFIG_DIR" && pwd -P)
case "$RECOVERY" in /*) ;; *) exit 1 ;; esac
recovery=$(cd "$RECOVERY" && pwd -P)
case "$recovery" in "$config"|"$config"/*) exit 1 ;; esac
live="$config/custom_components/loxone_audio"
prior="$recovery/loxone_audio"
rejected="$recovery/rejected-loxone_audio"
test ! -L "$config/custom_components"
test -d "$prior" && test ! -L "$prior" || exit 1
test -f "$prior/manifest.json"
test ! -L "$live" && test ! -e "$rejected" && test ! -L "$rejected" || exit 1
test "$(stat -c %d "$recovery")" = "$(stat -c %d "$config/custom_components")"
if test -e "$live"; then
    test -d "$live"
    mv "$live" "$rejected"
fi
mv "$prior" "$live"
```

## If stock PyLoxone is customised or you had a legacy Audio overlay

- **Climate-only customisation:** this ZIP does not touch it. Keep the full customised copy and original patch, check it against clean stock 0.17.0 offline, and carry only the intended climate changes if they still apply. Do not overwrite that folder with an older complete component or remove working climate changes merely to try the preview. Untested combinations are not covered.
- **Older integrated Audio overlay (`custom_components/loxone`):** do not add this preview on top of another owner for the same enhanced players. Do not delete or recreate your stock entry, and do not substitute a generic patch for your local changes. Inventory the old overlay, keep its full backup, and try clean stock 0.17.0 plus this preview in a separate test installation first. Only return a production stock tree to its tested baseline if you have an independently checked, reversible path for your setup. This preview will not transfer old players, references, groups, presets or saved actions to new Audio entities.
- **Mixed or unknown overlay:** stop and compare with the exact upstream base before replacing anything. Do not use the historical 0.2.0 pause patches or the 0.2.1 replacement installer on 0.2.4.
