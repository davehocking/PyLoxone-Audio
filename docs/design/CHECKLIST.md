# UI change checklist

Use with [DESIGN.md](../../DESIGN.md) and the [A/D/P visual gallery](README.md). Apply the checks affected by the change; record not-applicable items with a short reason. Do not turn a frontend-only change into an unrelated backend requalification or API migration.

## Before implementation

- [ ] Name the affected component, owning frontend and entrypoints; link its reference figure.
- [ ] Separate approved behaviour, current deployed observations and proposed refinements. Record existing deviations; do not silently expand the authorised increment.
- [ ] Reuse a shared component/renderer across rooms and surfaces. No room-name-specific fix, replacement native player, global HA override or mock state engine.

## Visual and responsive

- [ ] Match the agreed scope hierarchy, typography, spacing and component-role shapes. Preserve host font/theme scaling.
- [ ] Measure actual inner text/controls in light/dark and affected narrow/wide widths. Normal enabled text is at least 4.5:1; disabled states are not counted as enabled-text passes.
- [ ] Check 320px and large HA/WA font tokens where relevant: complete labels, usable fields, no horizontal clipping and reachable modal footer.
- [ ] Provide at least 44px click/touch targets, including the full checkbox label. Use visible focus, keyboard operation and a readable accessible name.
- [ ] One form commit action; neutral Cancel/Close; explicit destructive action/object and safe focus. Do not confuse paired Play/Pause state emphasis with a form's commit hierarchy.

## Behaviour that styling must not change

- [ ] Group actions address the exact captured group; room actions the exact named room. The directory is not a whole-home group; a fixed request address is not a leader.
- [ ] Native Room Player keeps the exact entity, artwork/source/skip capabilities, history, close and return. Test actual owning callers, not registration alone.
- [ ] Preserve captured identity/authentication/connection/context guards, pending ownership, callback retirement and no duplicate dispatch. Pop-up/background copies must not collide in IDs or selector scope.
- [ ] Empty Join remains openable when otherwise eligible, with exact **No Dynamic Groups Available** inside; no exterior warning, stale selection or empty dispatch. Test empty → populated → empty.
- [ ] Join another group includes eligible nonplaying destinations but never implies Play. Own/static exclusion and real authority/unavailable restrictions remain intact.
- [ ] Retain group/room volume algorithms, timing and native playback side effects. Offline template edits never change live levels.
- [ ] Config roster locks block roster edits, not unrelated permitted player navigation or ordinary controls. Do not invent a fixed-group Leader badge.
- [ ] Feedback stays at the initiating action, preserves scroll/context and accurately distinguishes admission, attempted/unconfirmed, partial and observed results. No automatic scrolling, retry, replay, rollback or optimistic playback.

## Evidence and review

- [ ] Attach affected before/after examples and exact source/build identity. Label synthetic versus deployed captures; crop/redact personal/network/account information.
- [ ] Exercise relevant actual compiled-native paths and positive/negative request targets. A mock-up, a blocked request or a passing component stub is not live device success.
- [ ] Keep strict pre-existing acceptance tests; if an oracle is incomplete or superseded, retain its original result and document the separate correction. Include negative checks for forbidden actions, not only element presence.
- [ ] Update this guide/gallery/evidence register together when the agreed design changes. Do not apply the reference token export as runtime CSS without its own scoped implementation and review.
- [ ] State what was not verified: physical phone, sound, firmware, recovery or public installation, as applicable. Browser emulation is not iPhone acceptance.
- [ ] Follow the existing independent review, private activation and public publication boundaries; a docs/style change grants none of these automatically.

## Documentation checks

```sh
npx -y @google/design.md@0.5.0 lint DESIGN.md
```

Also check every local link/image, image hash against `evidence.json`, A/D/P caption/status agreement, export provenance and absence of secrets/private hostnames. This optional CLI validates the design document; it does not replace native rendered contrast/geometry or behavioural tests.
