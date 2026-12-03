# Technology-trial preview — PyLoxone-Audio 0.2.0

This is a technology trial and manual preview, not a stable upstream or HACS release. It allows testers to evaluate the matched adapter, backend, and UI without waiting for pending API and integration pull requests to be merged.

## Exact tested stack

- **Home Assistant:** 2026.11.3.
- **Python:** 3.14.
- **PyLoxone host baseline:** 0.12.1, with the bundled audio backend and UI changes — not unmodified stock 0.12.1.
- **Preview audio adapter:** 0.2.0+private4.
- **PyLoxone-Audio library:** 0.2.0.
- **Bundled modified pyloxone-api:** 0.6.1+private2 — **not stock 0.6.1**.

Other combinations are not qualified. **Any update to this matched stack invalidates this trial's qualification.** A HACS/PyLoxone update will overwrite the preview component; Home Assistant, audio-library or API updates can break compatibility. Do not allow automatic updates to replace it mid-trial. Use a newly checked matched package before changing versions.

## Download and upgrade
Before installation, confirm your current Home Assistant, PyLoxone, and adapter versions, along with any local code changes. An arbitrary customised install is not safe to blindly overwrite. A full downloaded Home Assistant backup is required.

**[Download PyLoxone-Audio-0.2.0-preview.zip](https://raw.githubusercontent.com/davehocking/PyLoxone-Audio/main/preview-build/PyLoxone-Audio-0.2.0-preview.zip)** · [SHA256SUMS](SHA256SUMS)

Inside the ZIP, start at `START-HERE.md`. Stop HA Core. Move the whole existing `custom_components/loxone` directory outside `custom_components` and replace it with the supplied whole folder. Do not overlay files, delete existing integration entries/entities, or delete `.storage`. Moving the whole old folder also removes its old in-tree API shim. Home Assistant automatically installs the pinned bundled wheels; do not manually pip-uninstall or pip-install inside a Terminal add-on.

Remove obsolete manual audio module/resource references, or update them all to the matching supplied module URL, preserving unrelated resources. Hard-refresh the browser. Note that version/token/config-entry migrations mean component-file reversal alone is not full rollback: restore the pre-upgrade full HA backup if reverting.

## Pause correction — 3 December 2026

The current download is adapter **`0.2.0+private4`**. Download it again if you have an older same-named ZIP, and verify the checksum. Fresh native feedback now makes an already-paused/stopped room, or a fully quiet group, a no-op instead of sending redundant pause commands. Playing targets and unknown, stale or busy conditions retain guarded handling. Genuine failures still raise errors; no automatic retry or fallback was added.

The simultaneous 14-player pause regression passes offline, alongside the existing group-control checks. Please retest your own whole-house pause while a dynamic group exists and confirm that the calling script completes. The library, bundled API and frontend module are unchanged. This does not change an installed system until you explicitly install it.

### Keep local climate changes

Do not overwrite a customised component blindly. In particular, retain any local climate changes from upstream #541. For an existing matched preview, these scoped patches avoid changing climate files:

- [From adapter `0.2.0+private2`](pause-fix-from-private2.patch) — includes the earlier metadata/install corrections as well as this pause correction.
- [From adapter `0.2.0+private3`](pause-fix-from-private3.patch) — pause correction and generated build/version metadata only.

Check your current adapter version in `custom_components/loxone/manifest.json`. Use only the matching patch, take a full downloaded HA backup, and check that it applies cleanly before stopping Core and modifying files. Patch paths are relative to the HA configuration directory. If you have changed any file touched by the patch or it does not apply cleanly, reconcile those changes first; do not force it. A whole-component replacement requires reapplying your separately retained customisations.

The preview retains the **2 December** service-description whitespace, optional HTTP/Lovelace dependencies and validator-compatible hash-pinned wheel requirements. The extracted package is checked by Home Assistant metadata validation, native dependency installation/hash rejection, and the matched offline audio tests. Your installation and hardware still need retesting.

For screenshots, see the [visual tour](../docs/UI-TOUR.md).
