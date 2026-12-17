# Development and releases

Python 3.14 or newer is required. Install the project and the portable test/build dependencies in an isolated environment:

```sh
python -m pip install . build twine setuptools pytest pytest-asyncio pytest-socket PyYAML
python -m unittest discover -s tests/release -v
python tools/test_project.py library --work-dir /absolute/new/source-check
umask 022
SOURCE_DATE_EPOCH=1792886400 python -m build
python -m twine check --strict dist/*
python -m pip install --no-deps --target /absolute/new/wheel-install dist/*.whl
python tools/test_project.py library --library-root /absolute/new/wheel-install --work-dir /absolute/new/wheel-check
```

Use fresh output paths. Portable library tests deliberately reject Home Assistant imports and network access. Host adapter and compiled-frontend tests belong to their own owning environments; portable success is not host/hardware qualification.

## UI/design changes

Read [DESIGN.md](DESIGN.md) and the [visual references](docs/design/README.md) before changing Audio-owned UI; use the relevant [change checklist](docs/design/CHECKLIST.md). Link the affected component/reference in the PR and distinguish approved contracts, deployed observations and proposals. Keep native player/browser ownership and actual playback/volume semantics. Documentation-only work does not require a household test, a library release or a deployment.

Preserve licences and contributor credits. Propose focused source PRs against the current upstream base, including owning tests and compatibility updates. The host/library and communication API have distinct release owners; coordinate the exact API dependency pin rather than inventing a version.

The existing GitHub workflow keeps build/test separate from intentional-release token publishing and public-index verification. Every production library release requires exact-head protected CI, GitHub/PyPI delivery and fresh normal-index wheel/sdist installation checks. Local wheelhouse tests are not public-index acceptance. See [PUBLISHING](PUBLISHING.md).

## Public contribution checks (local preparation; not publication permission)

`tools/preflight.py` keeps its build/profile checks and adds a fresh contribution
check before `check` and the pre-push `push` entrypoint. Local/private **home-only**
work is exempt from this added contract/review paperwork, not from ordinary
safety, secrets protection or truthful reporting. Using an open-source dependency
is not public distribution. An actual public destination overrides a home-only
label; an unresolved outward destination blocks rather than being guessed private.
All configured push URLs are inspected. Existing hooks are preserved.

For intended public work, select independently reviewed inputs **outside the
candidate checkout**, using `--contract-dir` or repository-local
`contribution.contractDir`. Set `contribution.intent=public` for that contribution.
`contribution.authority` identifies an existing owner publication grant; setting
it does not create one. Do not configure these for unrelated home-only work.

```sh
# Scope-only preparation; no finished tests/reviews required yet:
python tools/preflight.py publish-check --kind local_prepare --intent public \
  --ref EXACT_COMMIT --contract-dir /absolute/accepted-inputs
# Check exact Git pre-push rows against the actual configured remote:
python tools/preflight.py publish-check origin --intent public \
  --contract-dir /absolute/accepted-inputs --authority EXISTING_GRANT \
  --updates /absolute/git-provided-ref-rows.txt
```

The accepted input directory contains `requirements.json`, `policy.json`,
`oracle.py`, `dependency.json` and `source-contract.json`. The trusted requirement
record fixes allowed paths/symbols, protected literal hashes and exact permitted
reconstruction edits; the collector reads Git objects, not a dirty worktree.
Publication additionally requires `evidence-contract.json`, `evidence.json`,
`raw.log`, `reviews.json`, `claims.txt`, `claims.json` and
`accepted-operation.json`. Required case IDs and review scopes must be fixed in
`requirements.json`, not merely asserted by an evidence receipt. Review scopes
are contract, default compatibility, code and outgoing claims. These small typed
projections are defined in `tools/contract_gate.py`; the IO/provenance seam is
`tools/contribution_check.py`.

The pre-push path preserves all four Git-provided tokens (including annotated
tags and deletions), every configured destination, exact claim bytes, authority
and canonical ref-payload digest. A preparation label cannot disguise a remote
operation. Claim changes, stale evidence, missing required cases, failed/skipped
cases or unrelated/self reviews block the operation. The Git CLI entrypoint does
not publish GitHub text or packages; a trusted primary publisher must pass their
actual payload/destination to the same `contribution_check.check` seam with the
appropriate operation kind before performing a separately authorised write.

**Trust boundary:** hashes bind bytes, not truth or authentic reviewer identity.
The primary must select genuine independently accepted policy, runner/review
receipts, semantically reviewed outgoing claims and actual owner authority.
Candidate-authored JSON is not approval. A local check is not an atomic publishing
transaction; the trusted publisher must use the exact checked refs, claims and
payload, resolve current target state at execution and read back its result.
Direct Git/gh/upload commands can bypass this procedure; a local hook is not a
universal security boundary. Do not infer firmware, physical or performance
acceptance from synthetic/offline passes.

Run `python -m unittest discover -s tests/preflight -v` for the offline gate,
collector and real local-bare/mock controls. Explicitly injected green receipts
are gate tests only, never product-test or independent-review evidence.

## Maintained complete host previews

`preflight.json` explicitly selects the current nested `preview_archive`; the old
root ZIP and its checksums remain historical immutable artifacts. The canonical
profile extracts that selected ZIP, runs official pinned hassfest and exercises
its actual dependency installation. For the public-pin preview, Core12's native
installer targets a **new isolated venv** via uv's interpreter selection; it never
installs into the caller's HA runtime. The old bundled-wheel checker remains for
historical previews on their qualified runtime. Preview material stays outside
Python wheels/sdists. The current bug-only preview carries a hash-pinned development
Audio wheel and unchanged public API0.6.1; its start-here and verification notes
separate source, native installation and field-validation evidence.

Delivery-only preparation may reuse exact-bound accepted product evidence while
exercising new archive/build/installer/smoke checks. This does not create a cached
full-profile PASS: ordinary `check` and installed `push` still require the normal
clean-commit build/tests/lint/profile and fresh public contribution checks. A
planned publication needs separately accepted current claims and actual authority;
local mock/bare-remote rehearsal receipts do not supply either.
