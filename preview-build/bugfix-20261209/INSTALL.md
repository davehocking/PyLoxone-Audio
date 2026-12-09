# Install, scoped update and rollback

## Back up and verify

Make and download a full supported Home Assistant backup, including state/configuration. Also retain the current `custom_components/loxone` folder outside `custom_components`. Record local climate, template and dashboard changes. Use a new backup/extraction directory each time.

Download the ZIP and adjacent SHA256SUMS, then from their download directory:

```sh
sha256sum -c SHA256SUMS
mkdir extracted-bugfix-20261209
unzip PyLoxone-Audio-0.2.2.dev1-bugfix-20261209-preview.zip -d extracted-bugfix-20261209
cd extracted-bugfix-20261209
sha256sum -c SHA256SUMS
```

Never unzip directly over `/config`. Stop HA Core before replacing files: on HA OS use its owning `ha core stop`/`ha core start` controls from an add-on that remains running; Container/venv installs use their service controls. These documents/scripts do not stop your service for you.

## Existing complete public-API0.2.1 preview — climate-safe scoped update

The included `UPDATE_FROM_PUBLIC_021.patch` changes only `audio_grouping.py`, `_audio_build.py` and `manifest.json` from the exact6December current-host public0.2.1 preview. It does not touch climate or other integrations. **It is not a generic patch for private4, arbitrary upstream or locally modified audio files.**

With HA stopped, a full backup retained, `git` available and usual `/config` layout, adjust PREVIEW and BACKUP first:

```sh
PREVIEW=/path/to/extracted-bugfix-20261209
BACKUP=/config/preview-backups/before-bugfix-20261209
mkdir -p "$BACKUP"
test ! -e "$BACKUP/loxone" || exit 1
cp -a /config/custom_components/loxone "$BACKUP/loxone"
python3 "$PREVIEW/check-update.py" /config
# Continue ONLY when the exact three predecessor hashes passed.
git -C /config apply --check "$PREVIEW/UPDATE_FROM_PUBLIC_021.patch"
# Continue ONLY if the preceding command succeeded.
git -C /config apply "$PREVIEW/UPDATE_FROM_PUBLIC_021.patch"
mkdir -p /config/custom_components/loxone/_wheels
cp "$PREVIEW"/custom_components/loxone/_wheels/pyloxone_audio-0.2.2.dev1-py3-none-any.whl /config/custom_components/loxone/_wheels/
```

Run each command separately and stop on any error. A non-applying patch or failed hash check means **no force, no fuzzy merge, no wholesale replacement**. Preserve your files and have the exact audio baseline/custom changes reconciled first. This is especially important for older private previews and Seb's climate modifications. The hash precheck verifies audio predecessor files; climate remains untouched, but its local changes still need their own testing.

## Fresh installation / deliberately reconciled complete replacement

The ZIP contains the complete current integration and required UI; no separate JS copy or second integration is needed. For a fresh installation copy only its `custom_components/loxone` into the HA configuration after backup. For an existing custom installation, first reconcile and preserve its local changes; do not blindly replace the folder. Keep the entry, entity registry, `.storage`, presets and dashboard resources.

On normal Core startup the manifest installs public `pyloxone-api==0.6.1`, normal transitive dependencies and the exact bundled Audio wheel using a file URI under `/config/custom_components/loxone/_wheels`. Keep the wheel there. Do not substitute a nonexistent development PyPI pin or pip-install in a Terminal add-on. An installation/index error is not evidence of an Audio Server outage. Non-`/config` deployments must deliberately adjust and requalify the wheel URI rather than assume the HAOS path works elsewhere.

Refresh any open browser and verify About/library0.2.2.dev1 and backend identity against VERSIONS.json. Keep the existing Audioserver host/experimental player option. Complete TESTING.md. HACS/upstream updates can overwrite a manual preview; this is not upstream adoption.

## Rollback

Stop HA Core. Move the failed preview folder outside `custom_components` for diagnosis, then restore the exact backed-up `loxone` folder; start Core normally. Its original manifest restores its dependency requirements. Do not delete the entry or hand-edit `.storage`; component files alone cannot reverse any state/token migration. If older setup cannot recover, use the full supported Home Assistant backup. Do not assume that an offline file-restoration test proves your own appliance backup restore or physical sound.
