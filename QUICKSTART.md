# Quick start

For the 0.2.4 side-by-side tester preview, follow [Start here](preview-build/0.2.4/START-HERE.md). The steps below apply only to the published 0.2.1 reference adapter.

Use the matching PyLoxone audio adapter and PyLoxone-Audio 0.2.1 together. Installing the library alone does not replace Home Assistant component files or browser resources.

1. Check the exact host base and communication API requirements in [the adapter guide](https://github.com/davehocking/PyLoxone-Audio/blob/main/adapters/pyloxone/jo-review/README.md). Stock API 0.6.1 does not implement the required guarded-send interface.
2. Back up Home Assistant and the complete existing component before installation or upgrade; follow [update and recovery](UPDATING.md).
3. In the existing Loxone entry's options, set **Audioserver host**, enable **Use Audio Server player play/pause (experimental; off by default)** and save. Diagnostics are optional.
4. Open a room player or **Audioserver Management**. See [players and groups](USER-GUIDE.md).

A nested preview directory is not a HACS repository. Use a version-bound integration installer, not an arbitrary full-file overlay on a different host release.
