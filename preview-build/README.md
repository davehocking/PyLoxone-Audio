# Technology-trial preview — PyLoxone-Audio 0.2.0

This is a technology trial and manual preview, not a stable upstream or HACS release. It allows testers to evaluate the matched adapter, backend, and UI without waiting for pending API and integration pull requests to be merged.

## Exact tested stack

- **Home Assistant:** 2026.11.3.
- **Python:** 3.14.
- **PyLoxone host baseline:** 0.12.1, with the bundled audio backend and UI changes — not unmodified stock 0.12.1.
- **Preview audio adapter:** 0.2.0+private3.
- **PyLoxone-Audio library:** 0.2.0.
- **Bundled modified pyloxone-api:** 0.6.1+private2 — **not stock 0.6.1**.

Other combinations are not qualified. **Any update to this matched stack invalidates this trial's qualification.** A HACS/PyLoxone update will overwrite the preview component; Home Assistant, audio-library or API updates can break compatibility. Do not allow automatic updates to replace it mid-trial. Use a newly checked matched package before changing versions.

## Download and upgrade
Before installation, confirm your current Home Assistant, PyLoxone, and adapter versions, along with any local code changes. An arbitrary customised install is not safe to blindly overwrite. A full downloaded Home Assistant backup is required.

**[Download PyLoxone-Audio-0.2.0-preview.zip](https://raw.githubusercontent.com/davehocking/PyLoxone-Audio/main/preview-build/PyLoxone-Audio-0.2.0-preview.zip)** · [SHA256SUMS](SHA256SUMS)

Inside the ZIP, start at `START-HERE.md`. Stop HA Core. Move the whole existing `custom_components/loxone` directory outside `custom_components` and replace it with the supplied whole folder. Do not overlay files, delete existing integration entries/entities, or delete `.storage`. Moving the whole old folder also removes its old in-tree API shim. Home Assistant automatically installs the pinned bundled wheels; do not manually pip-uninstall or pip-install inside a Terminal add-on.

Remove obsolete manual audio module/resource references, or update them all to the matching supplied module URL, preserving unrelated resources. Hard-refresh the browser. Note that version/token/config-entry migrations mean component-file reversal alone is not full rollback: restore the pre-upgrade full HA backup if reverting.

**Corrected preview — 2 December 2026:** this replaces the earlier same-named ZIP (adapter `0.2.0+private2`). If you downloaded that copy, download it again and verify the new checksum. The correction removes service-description whitespace, declares optional HTTP/Lovelace dependencies, and uses the validator-compatible form of the same hash-pinned local-wheel requirements. Executable code, both wheels and the frontend module URL are unchanged.

The corrected extracted package passed Home Assistant metadata validation, fresh native HA 2026.11.3 dependency installation (including wrong-hash rejection), and focused setup, migration, About and frontend tests. The repository also checks the downloadable ZIP’s metadata, versions and checksums in CI. Your own configuration, custom changes and hardware still need checking; the preparation tests were offline.

For screenshots, see the [visual tour](../docs/UI-TOUR.md).
