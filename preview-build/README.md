# Complete current-host preview

**[Start here: zero-api-20261206](zero-api-20261206/START-HERE.md)**

[Complete integration ZIP](zero-api-20261206/PyLoxone-Audio-0.2.1-zero-api-20261206-preview.zip)
· [checksum](zero-api-20261206/SHA256SUMS)
· [install/update/rollback](zero-api-20261206/INSTALL.md)
· [test checklist](zero-api-20261206/TESTING.md)
· [source/dependency provenance](zero-api-20261206/PROVENANCE.json)

Current master-based PyLoxone0.13.0 successor with published Audio0.2.1, automatic
management UI and unchanged public API0.6.1. No second integration, manual JS copy
or API extension. A testing preview, not an upstream release or HACS repository.
See START-HERE for qualified Core/frontend versions, Options and queue limitations.
The library's main README remains the owner's supplied wording unchanged.

Rebuild with Python3.14 from the exact clean host commit in provenance:

```sh
python preview-build/zero-api-20261206/build.py \
  --host-source /path/to/exact-clean-host \
  --output /new/path/PyLoxone-Audio-0.2.1-zero-api-20261206-preview.zip
```

The builder refuses a different commit/tree, dirty host, changed guide or existing
output. It reads committed objects, not a broad workspace overlay. Complete
previews remain excluded from Python wheels and source distributions.

## Historical artifacts — unchanged, not the current upgrade path

`PyLoxone-Audio-0.2.1-preview.zip` and root SHA256SUMS retain the earlier
0.12.1/HA2026.11.3 private-API technology trial exactly; not this new public-pin
build. Their embedded instructions apply only to that old stack. The old preview.py
and private2/private3 pause patches are historical version-bound utilities, not
installers/updaters for this successor. Do not mix their files or `_wheels` into the
new component. Published older packages/tags are untouched.
