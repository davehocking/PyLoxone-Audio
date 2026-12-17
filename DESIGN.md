---
version: alpha
name: PyLoxone Audio
description: "Native-adjacent Audio UI. These visual tokens record the owner-approved visual direction, not already-deployed CSS; the approved interaction contracts in the body take precedence."
x-visual-profile-status: approved-direction-not-yet-deployed
colors:
  primary: "#005167"
  primaryLight: "#006078"
  onPrimary: "#FFFFFF"
  background: "#15191B"
  surface: "#202628"
  text: "#EDF1F3"
  muted: "#B3BEC3"
  accent: "#8BD8F7"
  errorSurface: "#381F27"
  errorText: "#FFBAC7"
  backgroundLight: "#F3F5F6"
  surfaceLight: "#FFFFFF"
  textLight: "#18242A"
  mutedLight: "#4D6069"
  accentLight: "#00677E"
  errorSurfaceLight: "#FFF1F4"
  errorTextLight: "#86263B"
typography:
  heading:
    fontFamily: "var(--ha-font-family-body, Roboto, sans-serif)"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 1.4
  body:
    fontFamily: "var(--ha-font-family-body, Roboto, sans-serif)"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.5
  metadata:
    fontFamily: "var(--ha-font-family-body, Roboto, sans-serif)"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.5
spacing:
  xs: 4px
  sm: 8px
  md: 12px
  lg: 16px
  xl: 24px
rounded:
  field: 12px
  dialog: 16px
  action: 999px
components:
  body-dark:
    backgroundColor: "{colors.background}"
    textColor: "{colors.text}"
    typography: "{typography.body}"
  body-light:
    backgroundColor: "{colors.backgroundLight}"
    textColor: "{colors.textLight}"
    typography: "{typography.body}"
  card-dark:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    rounded: "{rounded.field}"
    padding: "{spacing.lg}"
  card-light:
    backgroundColor: "{colors.surfaceLight}"
    textColor: "{colors.textLight}"
    rounded: "{rounded.field}"
    padding: "{spacing.lg}"
  metadata-dark:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.muted}"
    typography: "{typography.metadata}"
  metadata-light:
    backgroundColor: "{colors.surfaceLight}"
    textColor: "{colors.mutedLight}"
    typography: "{typography.metadata}"
  button-primary-dark:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.onPrimary}"
    height: 44px
    rounded: "{rounded.action}"
    padding: "{spacing.md}"
  button-primary-light:
    backgroundColor: "{colors.primaryLight}"
    textColor: "{colors.onPrimary}"
    height: 44px
    rounded: "{rounded.action}"
    padding: "{spacing.md}"
  button-outline-dark:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.accent}"
    height: 44px
  button-outline-light:
    backgroundColor: "{colors.surfaceLight}"
    textColor: "{colors.accentLight}"
    height: 44px
  error-dark:
    backgroundColor: "{colors.errorSurface}"
    textColor: "{colors.errorText}"
  error-light:
    backgroundColor: "{colors.errorSurfaceLight}"
    textColor: "{colors.errorTextLight}"
---

# PyLoxone Audio design language

## Overview

**A shared review contract for Audio-owned UI—not a new theme, a replacement Home Assistant player or a claim that every current screen already conforms.** Consult this guide for every new development increment, including Hermes-owned work; UI changes must follow its relevant contracts. Start here before a UI change, then read the [visual reference gallery](docs/design/README.md) and use the [change checklist](docs/design/CHECKLIST.md).

Keep these deliberately different kinds of authority separate:

- **Approved:** owner-agreed interaction/composition rules and the original combined-view mock-up. Its example playback, membership and levels are not algorithms.
- **Deployed observation:** dated, cropped/redacted screenshots of the real private installation. They show what was rendered, including known inconsistencies; they are not approval of every pixel or proof of a public release.
- **Approved visual direction, implementation pending:** the broader consistency mock-ups and the token profile above, approved by the owner on 17 December 2026. The owner authorised publication and required future development—including Hermes—to use this guide, without claiming a line-by-line review. Approval is not deployment; implement within the next explicitly scoped increment, not by changing an already-frozen one.

The guide itself is maintained in this repository. Approval status belongs to each rule/example, not to the newest-looking screenshot. The [evidence register](docs/design/evidence.json) records image provenance and the deployed frontend identity.

### Approved interaction and composition contracts

1. **Scope first.** One group-named view places explicitly whole-group Play/Pause, Browse Sources and Group Volume above only that group's room controls. The all-room directory is not a household-wide group.
2. **Keep native room players native.** An exact-room **Room Player** route remains available from directory/member rows, including grouped and Config-fixed rooms. Keep Home Assistant artwork, source, skip and capability-dependent controls; do not replace them with a simplified group view or an arbitrary leader's player.
3. **Locks mean roster locks.** Config membership cannot be edited here. Ordinary permitted playback/volume and native-player navigation remain distinct. A fixed request target is not an elected leader; do not invent a Leader badge from the member used to open it.
4. **Join another group.** Use that exact label and a standard right-arrow action, not a large filled circle. Include otherwise eligible destinations regardless of playback state, excluding own/static groups. An otherwise eligible empty picker stays openable with the exact option **No Dynamic Groups Available** inside it; there is no duplicate exterior warning and no empty dispatch. Real pending/unavailable/authority restrictions still apply.
5. **No implied Play.** Joining a paused/off/otherwise eligible nonplaying destination is membership intent, not permission to start it. Membership and optional listening confirmation remain distinct.
6. **Truthful transport emphasis.** Highlight Pause only while confirmed playing, or Play while confirmed paused/positively qualified resumable idle. Keep Idle labelled Idle; unknown, mixed, unavailable and pending states do not manufacture playback certainty.
7. **Preserve volume behaviour.** Distinguish group volume, named-room volume and offline template levels. Retain the existing algorithm and gesture timing. Volume changes may restart playback; do not conceal native behaviour with corrective pause/play/volume sequences. Do not port a mock-up's average or state setters.
8. **One shared implementation.** Apply the same components and rules to all rooms and relevant entrypoints, not room-name-specific styling or workarounds. Preserve captured targeting, lifecycle/pending ownership, stale-callback/identity guards and navigation/close/return behaviour.

## Colors

Use the Home Assistant theme and native component semantics as the starting point. The front matter is an **owner-approved custom-layer reference palette**, drawn from the consistency mock-ups; it must not become a global HA override or an automatic implementation change. The machine-readable [reference token export](docs/design/proposed-tokens.dtcg.json) has the same scope.

- Brand accent communicates a relevant action/state; it is not an instruction to put white normal-size text on any bright accent fill.
- Enabled normal text must meet **4.5:1** against its actual rendered background. Measure the native inner button, opacity and hover/focus state, not merely an outer CSS declaration. The reference primary pairs measure 8.85:1 dark and 7.13:1 light.
- Neutral actions, unavailable controls, pending feedback and errors have distinct meanings. Disabled-control contrast is not being counted as an enabled-text pass.
- Error colour must not be the default untouched-form appearance. Actual failure reasons and diagnostic references take priority over an attractive stock sentence.

## Typography

Inherit the host font and respect real HA/WA font scaling. The approved custom-layer reference scale is 16px headings, 14px body/actions and 13px metadata at its default size, with 1.4–1.5 line height. Essential room identity, state and action text must not shrink merely to make a grid fit.

Use sentence case in new custom UI. Preserve agreed control names and existing native host terminology where changing it would confuse navigation. Include meaningful accessible names for icon-only actions and their exact room/group scope.

## Layout

- Use the small 4/8/12/16/24px spacing scale for custom composition rather than new one-off gaps. Keep labels, readouts and related actions aligned.
- Management keeps group/template panels beside the room directory at wider widths, then stacks naturally. Named group context remains separate from that directory.
- Controls are content-sized, with usable fields and **at least 44px clickable targets**. Measure the full checkbox label row, not only the small painted square. A gap on paper is not proof that rendered inner controls have separation.
- Check 320/375/430/768/1024/1440px where relevant, both themes, actual HA/WA large-font tokens, keyboard and pointer/touch journeys. No horizontal overflow alone does not prove a readable picker or an unclipped label.
- Keep modal footers reachable and content scrollable. Feedback stays beside the initiating action without automatically scrolling the user or discarding their context.

## Elevation & Depth

Keep a restrained native-adjacent layer hierarchy: page, cards, active dialog, confirmation. Use borders and spacing before decoration. Do not add a permanent overlay, giant floating action, ornamental shadow or another navigation shell to solve an integration-local problem.

## Shapes

The approved custom profile uses 12px fields/cards, 16px dialogs and established pill action roles. Shape follows component role, not a global "make everything round" rule. Native icon buttons and the native player's circular Play control are valid host UI; they do not justify a large circular Join action.

## Components

| Component | Contract | Visual reference |
|---|---|---|
| Management/directory | Responsive panels, readable identity/state, exact room and group entrypoints; directory volumes are readouts, not aggregate controls | [Deployed Management](docs/design/README.md#deployed-management) |
| Combined group context | Whole-group controls above named members; fixed roster locks; no arbitrary leader fallback | [Approved composition and deployed result](docs/design/README.md#approved-combined-composition) |
| Native Room Player/browser | Preserve real native capability/artwork/source/skip/history; do not redraw in the custom manager | [Deployed native player](docs/design/README.md#deployed-native-room-player) |
| Join/Move | Exact empty option inside an openable picker; standard arrow; explicit scoped confirmation and real eligibility | [Approved narrow picker](docs/design/README.md#approved-narrow-picker) |
| Volume | Shared presentation/readout placement, explicit live/group/room/draft scope, unchanged backend semantics | [Approved component direction](docs/design/README.md#approved-component-direction) |
| Forms/templates | One commit action; neutral Cancel/Close; full-height saved-level label; neutral initial help and actual validation | [Observed draft versus approved refinement](docs/design/README.md#deployed-template-draft) |
| Destructive confirmations | Name the action and object, e.g. Delete template + Cancel; no generic Yes/No or destructive default focus | [Review checklist](docs/design/CHECKLIST.md) |
| Feedback | Local accessible status; distinguish not sent, attempted/unconfirmed, partial and observed result; no automatic retry/replay/rollback or optimistic playback | [Illustrative operation states](docs/design/README.md#approved-operation-states) |
| About/support | Distinct integration/library/communication API labels; loaded/expected/executing details remain available progressively | [Review checklist](docs/design/CHECKLIST.md) |

A form's commit hierarchy is not a reason to collapse the paired Play/Pause controls. A reference image never waives runtime targeting, host ownership, availability or stale-request protections.

## Do's and Don'ts

**Do:** reuse the owning shared component; name the scope; preserve source/skip/native player access; keep empty, pending and unavailable states honest; compare before/after in the real owning frontend; record baseline deviations explicitly.

**Don't:** copy mock JavaScript into product semantics; fabricate playing or membership; hardcode a room-specific exception; restyle all Home Assistant; treat a current inconsistency as the standard; infer sound/iPhone/firmware success from browser rendering; delete an old dashboard/resource without reference checks and the appropriate separate scope.

## Review and updates

Use the [UI checklist](docs/design/CHECKLIST.md) for a UI-affecting change and attach the affected references, not an unrelated full backend requalification campaign. A UI-only change still needs correct emitted targets and native lifecycle checks; it does not automatically need a library version bump or API upgrade.

When an agreed design changes, update this guide, the affected example/caption and the evidence register together. Keep old approval/observation provenance; do not replace a screenshot and retain its old date/hash. Label synthetic scenarios explicitly, crop/redact personal labels and never commit tokens, hostnames, IP addresses, account details or raw diagnostics. Add a new evidence status only when the owner actually changes that status.

For structural/token checks, use `npx -y @google/design.md@0.5.0 lint DESIGN.md`. This is optional documentation tooling, not a runtime dependency. Its contrast result does not substitute for measuring the actual rendered native inner controls.
