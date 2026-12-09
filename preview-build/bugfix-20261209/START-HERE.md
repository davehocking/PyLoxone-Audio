# Bug-only preview — Audio/reference adapter 0.2.2.dev1

Candidate marker: **seb-bugs-20261209-dev1**. This is a development preview, not a PyPI release, HACS repository or upstream acceptance. Published 0.2.1 artifacts and Jo's PR589 remain unchanged.

[Download complete ZIP](PyLoxone-Audio-0.2.2.dev1-bugfix-20261209-preview.zip) · [checksum](SHA256SUMS) · [install/update/rollback](INSTALL.md) · [targeted tests](TESTING.md) · [exact provenance](PROVENANCE.json)

## What changed

- After an unconfirmed membership change, one bounded fresh native grouping read can restore existing grouping controls without an integration reload. The original operation still fails honestly; no mutation is replayed. Invalid, unsupported, timed-out or superseded reads leave grouping unavailable rather than publish stale membership.
- Grouped standard `media_player.volume_set` and explicit exact-room volume now share the existing typed native room route. The explicit room service covers independent, dynamic-group and Config-group rooms; the independent standard slider retains its existing route. A positive current native acknowledgement is required; delayed/missing passive volume display is not mistaken for rejection. Other rooms are not volume targets. Group-wide volume retains its additive policy.

No feature-gap implementation: no automatic pre-grouping, seamless leader handover, generic raw commands, night-volume policy or remembered-volume compensation. API0.6.1 remains unchanged; ordinary queued Next/Previous semantics remain unchanged.

## Stack and qualification

Complete current PyLoxone0.13.0-based host/UI, upstream through `6acf6d04388769d8caee3ee4d5faf75be4bcf169`, plus exact bundled Audio0.2.2.dev1. The host manifest's upstream version remains0.13.0; the distinct compiled backend identity and library/reference-adapter version identify this preview. The UI asset is unchanged. The manifest resolves public API0.6.1 normally and installs the hash-pinned local Audio wheel; **0.2.2.dev1 is not claimed available on PyPI**.

Offline owning-host regressions against the complete extracted preview and exact installed corrected wheel reconcile to793 passing cases and1 inherited translation xfail on Core2026.12.1/frontend20261125.5:792 broad passes plus one focused wheel-hash-context successor, not a newly all-green broad run. The exact installed library passed1,616 cases separately. All71 new owning adapter cases pass from their published paths, including equal-level acknowledgement controls added after independent review. The current-Core native installer resolved public API0.6.1, installed the bundled wheel with41 byte-matched runtime files and rejected a wrong hash. The scoped file-update/rollback check preserved a synthetic local climate change and refused modified audio files. See [verification details](VERIFICATION.md). Offline Python3.14.9 versus home Python3.14.10 is a retained qualification limit.

A read-only native `getsyncedplayers` request returned a complete four-member group on current modern home hardware. Repeating binary-status enable did **not** prove fresh re-emission and is not this repair. This does not establish every firmware's read support, Seb's10+4 topology, fixed-group replies or physical recovery/audio correctness. Broad fault/race coverage is synthetic, not acoustic acceptance. Please run TESTING.md on your own installation.

OpenAI owned design, protocol/lifecycle work, tests and integration. A real restricted Qwen worker supplied the shared volume-planning body; the supervisor repaired a missing256-member bound and independently tested it. Existing accepted model-assisted contributions are retained. Independent review and publication gates are separate from those implementation claims.

## Before installing

Use the matching host and wheel together. Do not delete the existing integration entry, entity registry, saved settings or presets. Preserve unrelated climate work: use the strict scoped update patch only if its preflight succeeds; otherwise stop and reconcile, never force it or overwrite a customised folder. Read INSTALL.md first.
