# Test checklist and maintainer reproduction

## On your installation — not executed by local preparation

- Check preserved entities, names, automations and custom climate/dashboard changes.
  Exercise ordinary non-audio controls first.
- Configure the required Options in START-HERE. Diagnostics alone does not enable
  playback. Check enable/disable and restart of an already-enabled entry.
- Open native room controls and Audioserver Management. Fixed-group Media Controls
  must target the group; room controls remain room-scoped. No manual JS registration
  or automatic dashboard replacement is intended.
- Try eligible Play/Pause, exact-room Next/Previous, Browse/Search, artwork, source
  return and supported seeking/Shuffle/Repeat. Native HA can hide buttons while
  idle/paused; do not fake playing state to force visibility.
- Try whole-house/group Pause when playing and again already quiet. Report errors;
  do not automatically retry unknown sends.
- For grouping/announcements explicitly choose speaker, dynamic group or Config
  fixed group. Check participants and return; arbitrary concurrent announcements
  and acoustic synchronisation are not promised.
- Report version/build, action, expected/actual outcome and a bounded local support
  export. Inspect before sharing: downloading does not upload. Exclude credentials,
  tokens, household configuration and unrelated logs.

## Exact-source software evidence reused

Full Core12 and declared Core10: **697 passed, 1 inherited translation xfail each**.
Explicit otherwise-ignored audio/group support: **159 passed**. Core12 unique union:
**856 passed, 1 xfail**, not an additive total across repeated runtimes.
Independent affected review: **179 passed**. Known inherited coroutine/plugin and
asyncio fixture deprecation warnings remain; not universally warning-free operation.
Original pristine stable/current-master Core12 automation-constant failures are
preserved; candidate test uses the same registered literal service name rather
than changing runtime automation behavior.

Real public API → independently decrypting synthetic peer tests cover ten
registered direction/scenario combinations, queue-return-before-send and one
correct eventual frame including late source changes. Pre-submit refusals,
background failure/no replay, setup/Options/upgrade/unload and required UI ownership
are separate controls. No private API override is used. This is not firmware proof.

## Maintainer sequence

1. Inspect existing PR589 at PROVENANCE.json's exact host commit and focused diff
   against pinned master. Use the proposed PR's per-file what/why/tests map.
2. In a new Python3.14 venv install root requirements plus requirements-dev and use
   `scripts/test`. That lock selects Core2026.10.4; do not overlay it onto Core12.
3. On the clean commit, `python3.14 tools/preflight.py check` runs the owning full
   profile. Packaging reuses exact-bound existing product evidence instead of
   manufacturing a cached PASS; local preparation is not fresh publication CI.
4. Explicitly select ignored audio/group support modules as documented in host
   pytest configuration; directory collection alone does not establish coverage.
5. Review auth/lifecycle, automatic setup/UI and pins; adopt/rebase against then
   current upstream without overwriting new fixes. Jo owns upstream merge/release;
   the contributor maintains library plus adapter compatibility.

This is not a second library0.2.1 release. No API change is required. Former API31
is obsolete for this integration; withdrawing it remains a separate public action.
