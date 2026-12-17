# Targeted bug-only field checklist

Back up and verify the installed preview/library/backend identities first. Use only rooms and actions you deliberately authorise. A positive command ACK is not proof of audible sound; keep logs/diagnostics and actual hearing observations separate. Do not manufacture a failure with uncontrolled whole-house playback.

## Exact-room volume

1. In an independent room set a modest absolute level via standard `media_player.volume_set`, then via the explicit exact-room service.
2. Repeat on one mono/stereo room in a temporary dynamic group and a Config fixed group. Check the chosen room changes and all other room levels remain unchanged. Do not confuse this with group-wide volume.
3. Where passive volume is slow or clamped, record actual display/native/app timing rather than resend automatically. The service requires a current positive native ACK, not matching passive display feedback.
4. Compare deliberate whole-group volume: existing relative/additive level differences should remain, subject to0–100 clamps. Fixed-group membership remains Config-owned.

## Grouping recovery

1. Exercise an ordinary successful small temporary-group operation and record membership in the Loxone app, HA room attributes and existing management UI.
2. If an operation genuinely times out or overlaps an external change, retain that failure. The preview performs at most one bounded native read for that uncertainty generation and never replays the mutation. When the server supplies valid current state, the existing controls should recover without an integration reload.
3. Confirm a different final topology is displayed as observed, not the originally requested grouping. An unsupported/invalid/timed-out read must leave controls unavailable, not invent independent rooms or stale `group_members`. A subsequent real valid grouping observation can still recover normally.
4. Record server/firmware, group sizes, mono/stereo/Config layout, timing and diagnostics. Modern read support has been demonstrated on one four-member home group, **not** universally or on the reported10+4 arrangement.

## Regression and safety checks

Check existing music browsing/source selection/return, quiet pause behaviour, grouping/presets, announcement option defaults, Options/reload and a representative unrelated climate control without losing local climate changes. Previous-source bookmarks remain in-memory/best-effort; queued ordinary Next/Previous semantics are unchanged. Existing features are not a promise to implement feature-gap requests.

Offline regressions cover actual owning services and real synthetic Unix native frames, same/changed/empty fresh snapshots, missing/rejected/malformed ACKs, delayed passive feedback, foreign source/topology/auth changes, ABA, cancellation/unload and no replay/fallback. They do not replace your hardware or acoustic testing. No new UI code or asset was changed; the shipped existing UI/model is exercised through its existing owning tests, not claimed as a new complete browser validation.

If a check fails, keep the failure and diagnostics, do not blindly retry an uncertain command; use INSTALL.md rollback if needed.
