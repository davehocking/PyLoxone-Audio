# Update and recovery

For the separate Audio 0.2.4 tester installer, use its [matched update, rollback and overlay guide](preview-build/0.2.4/UPDATING.md). The replacement instructions below apply only to the historical 0.2.1 reference adapter.

Update **PyLoxone-Audio 0.2.1 and reference audio adapter 0.2.1 together**. Use the adapter matching the documented upstream host base and communication API interface. A package-manager upgrade alone does not replace component files or static resources.

1. Make a supported full Home Assistant backup, including configuration and the current custom integration. Keep the previous complete integration and matching dependencies.
2. Stop Home Assistant through its supported administration route before replacing integration files. Install the complete matching component instead of stock PyLoxone, not alongside it. Do not overwrite an unrecognised customised tree; reconcile your changes offline first.
3. Let Home Assistant resolve the integration's declared dependencies through its supported route. Do not substitute unmodified API 0.6.1 for the required guarded-send interface.
4. Start Home Assistant, check configuration/errors and confirm existing entities, settings and presets. Refresh the browser.
5. If an early-module YAML entry and dashboard resource both register the audio module, update both to the same new URL or remove the obsolete audio duplicate, preserving unrelated resources.

For rollback, restore the complete previous component and its matching dependencies. Entry migration to version 5 can remove stored passwords; returning to PyLoxone 0.10.2 or earlier also requires restoring the pre-update configuration backup. Component-file rollback alone is not configuration recovery.

The reference is version-bound, not an evergreen overlay. Ordinary upstream updates can replace preview files. See the matching adapter guide before migrating to an upstream release.
