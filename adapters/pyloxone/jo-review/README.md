# PyLoxone audio adapter 0.2.1 — maintainer source review

## Foundations and landing order

Host PR base: JoDehli/PyLoxone master `ede773fcf52b42b3caa1ddbf070a15ec012920c9`. Stable compatibility baseline: 0.12.1; the PR preserves the subsequent heating/options changes. API base: JoDehli/pyloxone-api main `fbf4e82da037cc33932f4087fcf32e79abbee7a8`.

1. Review the guarded-send/observer API extension and owning tests. It preserves ordinary enqueue callers and adds guarded actual-send completion; this is not a device acknowledgement.
2. Coordinate an upstream API release and replace the host's retained 0.6.1 pin with the exact compatible published version before merging or installing the host contribution. Stock API 0.6.1 lacks the required interface. No future upstream version is assumed.
3. Review the host audio adapter/setup/options/entities/services and lifecycle, then the dependent management UI commit. UI source and compiled module are bundled together; UI cannot land on stock host alone.
4. Update the library and matching reference adapter to 0.2.1 together. The upstream host keeps its own release version. Updating a Python dependency alone does not replace host files/static resources.

`overlay/` is a complete version-bound reference snapshot, not an evergreen replacement for future upstream files. It has no private wheels or file-URI dependencies. Its current retained API pin documents the base, not a usable guarded API release. Do not install it with unmodified API 0.6.1.

## Setup and user testing

Set **Audioserver host** and enable **Use Audio Server player play/pause (experimental; off by default)** in the existing Loxone entry. Diagnostics remain optional. See the repository README, user guide and update/rollback guide. A complete supported Home Assistant backup is required before replacing the integration; configuration migration cannot be undone by copying older component files alone.

Check normal Browse, playback, groups/presets and optional diagnostics in the installation where you intend to use them. Report the version, action, expected/observed result and a minimal sanitised export. Do not send credentials or raw household configuration.

## 0.2.1 delta

- `pyloxone_audio/pause.py` and its package export provide one pure fresh-state qualifier, with portable source/wheel coverage.
- The existing `media_player.py` and `audio_grouping.py` call sites use it only after their normal lifecycle/ownership checks; playing and unqualified targets keep their original native command path.
- The matching library pin, adapter version and generated source/build identities are refreshed. No API protocol, frontend, climate or grouping-membership behaviour changes.

## Maintenance

We maintain the audio library, reference adapter, owning tests and follow-up compatibility fixes. Jo retains review/merge/release control of his repositories. Rebase focused changes onto the then-current host rather than copying this snapshot over newer work. Portable library tests are documented in CONTRIBUTING-RELEASE.md; host/native frontend checks need their owning test environment. No claim of universal large-installation performance is made.
