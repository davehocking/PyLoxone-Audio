# Visual reference gallery

This gallery turns the [design language](../../DESIGN.md) into examples future work can compare against. Read the status beside each image before copying it.

- **A — Approved layout:** owner-agreed composition/interaction. Example data and mock state logic are not product semantics.
- **D — Deployed observation:** the real private installation, captured on 17 December 2026. A screenshot records reality, including deviations; it does not approve every pixel.
- **P — Proposed visual refinement:** the broader consistency mock-ups. These do not by themselves authorise implementation or establish a shipped feature.

The [evidence register](evidence.json) contains dates, hashes, capture dimensions, redaction/crop notes and exact deployed asset identity. The four D examples were captured from the actual authenticated UI with a browser-local mutation fence, no state/style substitution and **zero write attempts**. Cropping and masking remove account/sidebar context and visible room/group names. Raw captures and authentication material are not included here.

**Deployment scope:** Home Assistant 2026.12.2, private Audio 0.2.2.dev2, communication API 0.6.1. Executing frontend SHA256 `93c943735a2910dbda16700349d67ebbd5ca14bd437192c505ed2d8fa6c0ee0a`. This private development snapshot is newer than the published repository baseline. These images are not a promise that public `main`, a package version label alone or an installable release contains this UI. They are not physical phone, sound, continuity or Garage leader-Move acceptance.

## Approved combined composition

**A1 — Approved combined-view mock-up.** Preserve the hierarchy: clearly whole-group controls first, named room controls below, native Room Player entrypoints retained. The original owner-approved image is retained byte-for-byte. Do not port its example playback, membership or volume arithmetic.

<img src="images/approved-combined-mockup.png" width="360" alt="Approved mock-up: whole-group transport and volume above individual room cards, each with its own scope">

**D1 — Real deployed combined view.** The approved hierarchy is now visible in the private installation. This is a Config-fixed group: the roster is locked, ordinary permitted transport/volume remain separate, and no elected Leader badge is invented. Personal labels are masked. Native component rendering is allowed to differ from mock pixels.

<img src="images/deployed-combined.png" width="360" alt="Real deployed combined group view, labels redacted: whole-group controls above per-room Play, Room Player and volume">

## Deployed Management

**D2 — Real two-column Management.** Group/template panels sit beside an alphabetical all-room directory. Room Player and group controls have different targets; the directory is not one global group. Its volume values are readouts. The empty Join option is inside the field.

![Real deployed Management with personal labels masked and sidebar context cropped](images/deployed-management.png)

**Do not canonise the current gaps.** Smaller directory typography and bright filled-action contrast remain observations from the audit, not the readability targets in the proposed refinement. A current screenshot is not a licence to repeat an inconsistency in a new component.

## Deployed native Room Player

**D3 — Real Home Assistant player, not a custom replacement.** Keep the exact-room route, genuine provider artwork and native source/capability presentation. Do not redraw this player just to make it resemble the custom manager. Its circular native Play control is not permission to use a large circular Join action.

<img src="images/deployed-native-player.png" width="360" alt="Real native Home Assistant room player with room name redacted, retaining provider artwork, Play, volume and source controls">

Provider artwork and host UI appear only as part of this deployment reference; they are not new project artwork assets to reuse. Visible controls/state are not an acoustic test or evidence that every optional capability is present in every state.

## Deployed template draft

**D4 — Real untouched template draft.** The draft explicitly says it does not affect live playback. No draft was saved and no room level was changed for this capture.

<img src="images/deployed-template.png" width="360" alt="Real untouched template editor with disabled Save, primary-styled Cancel, initial red validation and a small saved-volume checkbox">

**Observed deviations, not standards:** initial red validation before a user edit, primary-styled Cancel and the small saved-volume label target. The refinement below demonstrates neutral initial guidance, a neutral Cancel and a full-height checkbox row. Production must retain its actual name/room validation rather than replacing it with a prototype's simplified rules.

## Proposed component refinement

**P1 — One visual language across custom surfaces.** Shared typography, spacing, field/card shapes, button hierarchy and volume presentation. Scope stays explicit: whole-group volume, named-room volume and offline saved template levels remain different operations.

![Proposed combined-group and template-editor component styles; offline concept, not installed changes](images/proposed-phone-components.png)

This is a styling/reference proposal, not a second backend or permission to replace native player/browser/picker logic. The profile in `DESIGN.md` and [its token export](proposed-tokens.dtcg.json) is documentation-only and must not be imported automatically into runtime CSS.

## Proposed narrow picker

**P2 — 320px reference.** The agreed behaviour is an openable, otherwise eligible empty picker with the exact option **No Dynamic Groups Available**, no exterior warning and a disabled ordinary arrow. This image illustrates a readable narrow presentation; it is not evidence of the owner's physical iPhone.

<img src="images/proposed-empty-picker.png" width="320" alt="320px proposal with the complete No Dynamic Groups Available option readable inside the picker and a disabled standard Join arrow">

Test the actual rendered text and inner controls, not only no-overflow or a host-element width. Keep normal keyboard opening, stale-selection clearing and zero empty dispatch. Real unavailable/pending/authority restrictions still disable as required.

## Proposed operation states

**P3 — Honest local feedback.** Pending, not-confirmed and unavailable examples are clearly different. Feedback belongs to the initiating room and remains accessible without programmatically scrolling the user. Do not turn these illustrative sentences into one generic replacement for all backend errors.

![Proposed operation states: waiting for membership confirmation, Move not confirmed and unavailable controls](images/proposed-operation-states.png)

Retain the actual distinction between not sent, write attempted but unconfirmed, partial outcome, confirmed membership and optional listening. Keep diagnostic reasons/references where available. No automatic retry, replay, rollback, optimistic playback or fabricated live result.

## Maintaining the examples

1. Read the approved contract and relevant figure before changing a component.
2. Link affected figures in the PR and use the [checklist](CHECKLIST.md); backend-only/docs-only work can mark visual checks not applicable with a reason.
3. Record a new capture's actual date, viewport, running build and status. Use synthetic fixtures for unsafe/unavailable scenarios instead of forcing household activity.
4. Crop and redact identities while preserving the actual UI; do not silently substitute a synthetic state into a deployed screenshot. Keep source and published-image hashes distinct.
5. Update only affected examples and captions. Change A/D/P status only on real approval/deployment evidence. Keep useful prior provenance in Git history.
6. A visual guide does not authorise a public push, a UI rollout, an API change, a dashboard deletion or a physical test. Follow the separately approved delivery scope.
