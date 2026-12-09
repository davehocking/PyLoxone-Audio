# Install, update and rollback

## Back up and stop

Download a full supported Home Assistant backup including configuration and state.
Record Core/frontend versions and custom component, climate, template and dashboard
changes. Preserve and reconcile customisations before any full-folder replacement.
Stop HA Core using its owning controls. For HA OS with filesystem access through
a Terminal/SSH add-on, use `ha core stop`, then later `ha core start`; do not stop
the add-on providing access. Container/venv installations use their service controls.
This package does not run those controls.

Keep the downloaded ZIP and adjacent checksum outside the HA configuration.
Verify from that download directory:

```sh
sha256sum -c SHA256SUMS
mkdir extracted-zero-api-20261206
unzip PyLoxone-Audio-0.2.1-zero-api-20261206-preview.zip -d extracted-zero-api-20261206
cd extracted-zero-api-20261206
sha256sum -c SHA256SUMS
```

Use a NEW extraction directory, never unzip over `/config`. Inspect PROVENANCE.json.
The adjacent checksum file checks only the ZIP; the embedded one checks each member.

## Replace the component, not its saved identity

For stopped HA with usual `/config`, adjust these paths first. BACKUP is a NEW
directory outside custom_components. Keep your full supported backup separately.

```sh
PREVIEW=/path/to/extracted-zero-api-20261206
BACKUP=/config/preview-backups/before-zero-api-20261206
mkdir -p "$BACKUP"
test ! -e "$BACKUP/loxone" || exit 1
if test -d /config/custom_components/loxone; then
  mv /config/custom_components/loxone "$BACKUP/loxone"
fi
mkdir -p /config/custom_components
cp -a "$PREVIEW/custom_components/loxone" /config/custom_components/loxone
```

Start HA normally. The unchanged manifest installs public pins and normal
transitive dependencies in HA's runtime. An index/installation error is not an
Audio Server outage; retain its error and fix installation first. Do not manually
pip-install in an add-on, mix old/new files, or retain old `_wheels` here.
Do not delete/recreate the integration entry, entities or `.storage`. Keep unrelated
dashboard resources. UI registration is automatic; refresh an already-open browser.
Complete TESTING.md, including ordinary non-audio controls.

## Updating / eventual upstream migration

Use backup-stop-replace-start with a fresh backup name each time. Reconcile local
changes rather than treating this snapshot as an evergreen overlay. HACS/upstream
updates can overwrite it. Before moving to a maintainer release, verify that
release contains this adapter/UI and compatible public pins; publishing the library
alone does not establish that. Keep existing entry/entities/templates and retest.

## Rollback

Stop HA. Preserve the failed preview outside custom_components, then restore the
old component. **Old files alone do not reverse token/config migrations.** If state
migrated or old setup fails, restore the complete supported HA backup made before
installation. Do not blindly downgrade packages or hand-edit `.storage`. For a
fresh-install removal also preserve saved entry/state until reconciled.

Preparation exercised extraction, folder replacement/restoration and real synthetic
HA setup/Options/upgrade/unload. It did not test your appliance backup restore,
physical playback or live entities.
