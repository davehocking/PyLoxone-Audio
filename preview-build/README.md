# Complete host previews

## Current bug-only development preview

**[Start here: Audio/reference adapter 0.2.2.dev1](bugfix-20261209/START-HERE.md)**

[Complete integration ZIP](bugfix-20261209/PyLoxone-Audio-0.2.2.dev1-bugfix-20261209-preview.zip) · [checksum](bugfix-20261209/SHA256SUMS) · [install/update/rollback](bugfix-20261209/INSTALL.md) · [targeted tests](bugfix-20261209/TESTING.md) · [verification and limits](bugfix-20261209/VERIFICATION.md)

Complete PyLoxone0.13.0 host/UI at current upstream `6acf6d04388769d8caee3ee4d5faf75be4bcf169`, with unchanged public API0.6.1 and the exact bundled development Audio wheel. The preview repairs grouping recovery and exact-room volume; it does not implement feature gaps. It is not a PyPI release, upstream adoption or HACS repository. Preserve local climate work and read the strictly version-bound update instructions before copying files.

Rebuild this preview using Python3.14 and the exact upstream component bytes named in its provenance:

```sh
python preview-build/bugfix-20261209/build.py \
  --host-base /path/to/exact-upstream \
  --output /new/path/PyLoxone-Audio-0.2.2.dev1-bugfix-20261209-preview.zip
```

The builder rejects changed input hashes or an existing output. Complete previews remain excluded from Python wheels/sdists.

## Previous public-pin preview — preserved unchanged

[Audio0.2.1 zero-api-20261206](zero-api-20261206/START-HERE.md) remains the independently versioned previous preview and rollback reference. Its ZIP, checksums, instructions and Jo's review target are unchanged, not silently replaced by this development candidate.

## Historical technology trials

The earlier root `PyLoxone-Audio-0.2.1-preview.zip`, root checksum, old preview.py and private2/private3 utilities apply only to their old stacks. They are not generic installers or updaters for this successor. Do not mix their files or wheels. Published old packages/tags remain untouched.
