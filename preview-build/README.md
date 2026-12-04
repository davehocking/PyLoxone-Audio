# Technology-trial preview — PyLoxone-Audio 0.2.1

This manual preview contains the matching audio library, adapter and management UI. It is not a stable upstream or HACS release.

## Matched stack

- Home Assistant **2026.11.3**, Python **3.14**.
- PyLoxone **0.12.1-based host**, including the audio backend/UI changes.
- Audio adapter **0.2.1+private1** and PyLoxone-Audio library **0.2.1**.
- Bundled modified API **0.6.1+private2**, not stock 0.6.1.

The 0.2.1 library and adapter must be updated together. Installing the Python library alone does not update Home Assistant's integration. The API and frontend are unchanged from the preceding trial. HACS/PyLoxone updates can overwrite this component; other version combinations need fresh qualification.

## Download, installation and rollback

**[Download PyLoxone-Audio-0.2.1-preview.zip](https://raw.githubusercontent.com/davehocking/PyLoxone-Audio/main/preview-build/PyLoxone-Audio-0.2.1-preview.zip)** · [SHA256SUMS](SHA256SUMS)

Check your installed versions and local changes first. Take a full downloaded Home Assistant backup. In the ZIP, start with `START-HERE.md` and verify its checksums before installing.

Stop HA Core, move the complete old `custom_components/loxone` folder outside `custom_components`, and install the complete matching folder. Keep the existing integration entry, entities and `.storage`. Do not mix old/new files or manually install Python packages in a Terminal add-on. Home Assistant installs the bundled hash-pinned dependencies in its own runtime. Keep unrelated dashboard resources; remove only obsolete duplicate audio resources, then hard-refresh the browser.

For rollback, restore the retained full HA backup: copying old component files alone does not reverse configuration/token migrations.

## Pause correction

Fresh native feedback can now satisfy Pause for an already-paused/stopped room, or a fully quiet group, without redundant commands. The adapter uses the library's shared qualifier. Playing or unqualified targets retain guarded handling, and genuine failures remain visible; no automatic retry or fallback is added.

The simultaneous 14-player pause pattern is covered by offline HA regression tests. Please confirm that your own whole-house pause script completes with a dynamic group active.

## Keep local climate changes

This fix does not modify climate behaviour. Preserve and reconcile local changes, including upstream #541 customisations, before a whole-component replacement. Do not blindly overwrite a customised installation.

The retained `pause-fix-from-private2.patch` and `pause-fix-from-private3.patch` are **historical 0.2.0-only patches to adapter private4**, not upgrades to 0.2.1. Version 0.2.1 changes the shared library dependency and requires its complete matching package.

[Release notes](../RELEASE-NOTES-0.2.1.md) · [Visual tour](../docs/UI-TOUR.md)
