# Audio 0.2.1 — current-host queued-command preview

Complete replacement **PyLoxone component**, not a second integration, HACS
release or library upgrade. Includes automatic Audioserver Management delivery.
Build: **zero-api-20261205**, exact host
`546df12ab133e46c82a1caf13a6268e21729243e`, based on upstream master
`b6d727ec60f95f7df4df30a9a3570ef879b0dc9b` (after stable 0.13.0).
Ordinary public dependencies: **pyloxone-api==0.6.1**, **PyLoxone-Audio==0.2.1**.
No private API wheel, extension, new library release or API-release prerequisite.

## Start here

Read [installation/update/rollback](INSTALL.md) and [testing](TESTING.md).
Verify the ZIP against its adjacent SHA256SUMS before extracting; inside the new
extraction run `sha256sum -c SHA256SUMS` to verify every payload.
PROVENANCE.json pins source, dependency versions and payload hashes. The component
manifest/UI/helper are unchanged accepted source, not rewritten during packaging.
HA installs the public pins in its own runtime. Do not run pip in a Terminal
add-on. This nested library preview directory is **not a HACS integration repo**.

Qualified offline: **Core2026.12.0/frontend20261125.4/Python3.14.9**, and the
separate declared **Core2026.10.4/frontend20260930.5** development harness.
Other versions are unqualified, not automatically refused by a patch allowlist.
This is software evidence, not fresh physical playback or browser acceptance.

## Required setup

Keep the existing PyLoxone config entry. Set **Audioserver host (optional; port
7091)** and enable **Use Audio Server player play/pause (experimental; off by
default)** in its Options. This also gates enhanced Browse/Search, source return,
seeking, Shuffle/Repeat, announcements, grouping and management UI. **Audio
diagnostics** is separate and optional. No manual JavaScript copy is required.

## Important limits

Next/Previous checks direction, source, room/group, availability, authentication
and busy state **before queue submission**. Success means queue acceptance, not
socket completion, device acknowledgement or sound. A queued skip may arrive late
after source change (including away-and-back), cancellation or timeout.
Cancellation cannot withdraw queued work; never blindly retry an unknown outcome.
Stock API0.6.1 has no send observer, so send timestamps are not fabricated.
Native Audio operations retain their guarded requests and reply handling.
Bookmarks are process-local; return does not reconstruct an entire queue.

Pause0.2.1 avoids a redundant command only for fresh confirmed quiet targets;
playing/stale/uncertain cases retain guarded handling. Grouped whole-house pause
still needs your own field retest. Fixed-group membership is not editable.
Native Loxone safety functions remain local; this preview does not replace them.

The embedded docs/AUDIO*.md are unchanged source snapshots; their pre-handoff
review/status wording is historical. This guide states the delivery status:
**prepared locally, not published, upstream-approved, adopted or home-tested**.
