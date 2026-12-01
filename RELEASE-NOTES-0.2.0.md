# PyLoxone-Audio 0.2.0

Update the library and matching reference audio adapter together. Updating the library alone does not replace integration files or static resources.

This release adds explicit speaker/dynamic-group/Config-group announcement targets, source artwork, richer group management and presets, a Rooms & Speakers directory, group-scoped playback views and proportional volume for fixed groups. It retains authenticated warm command sessions and strengthens request ownership, metadata recovery and announcement observation handling.

Audioserver Management and native Group entrypoints use the bundled frontend. Registration follows initial setup, later Options changes and existing enabled entries. When upgrading an existing manually registered audio module, update both the early-module YAML and any existing dashboard resource to the same new URL, or remove the obsolete audio duplicate; preserve unrelated resources.

Required setup remains **Audioserver host** plus **Use Audio Server player play/pause (experimental; off by default)**. Diagnostics are optional. The current reference adapter requires the guarded-send/observer communication API interface; stock 0.6.1 is insufficient. Consult the matching adapter guide before installation.

Bookmarks remain process-local; complete provider queues are not reconstructed. Group target support does not add arbitrary concurrent announcements or promise acoustic synchronisation across servers.
