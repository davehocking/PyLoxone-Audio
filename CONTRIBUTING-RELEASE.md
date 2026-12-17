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
