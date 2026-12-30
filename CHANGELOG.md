# Changelog

## 0.2.4 tester preview (side by side, no migration)

- Reusable IDs for supported Loxone Radio and Local Library content, plus **Copy Media ID** for confirmed group members.
- Grouped Local Library selection respects paused peers. Revised Audioserver Management and clearer native automation and announcement instructions.
- Notification-only firmware availability for eligible AudioServers, enabled by default. No firmware installation, device/entity migration, TuneIn name search or Spotify saved replay.
- [Manual tester installer and guides](preview-build/0.2.4/README.md). No Python package release or Marketplace/HACS listing.

## 0.2.1

- Make Pause idempotent for fresh, confirmed paused/stopped rooms and fully quiet groups, reducing redundant traffic during all-room pause calls.
- Share pause qualification through the library and matching 0.2.1 reference adapter; retain existing confirmation, busy/lifecycle and no-retry safeguards.
- Preserve frontend, API and climate behaviour. See [release notes](RELEASE-NOTES-0.2.1.md).

## 0.2.0

Explicit announcement targets; source artwork; group/preset management; fixed-group playback and proportional volume; capability-based native UI integration; improved ownership and announcement observations. See [release notes](RELEASE-NOTES-0.2.0.md).

## 0.1.7

- Matching library/adapter 0.1.7 and frontend r14.
- Nested Library browsing and native Core 2026.11.1 Group compatibility.
- Native room-only volume, explicit balanced group volume, follower controls and 300 ms tap batching.

## 0.1.6

- Reuse the entry-owned authenticated command connection to reduce warm command and catalogue wait-time.
- Keep fresh mapped playback sessions; otherwise expire after five minutes without meaningful activity.
- Retain request serialization, native proof, revocation and no-replay safeguards; unchanged r13 frontend.


## 0.1.5

- Matching library and reference adapter 0.1.5 with frontend r13.
- Short installation and maintainer guides, with an upgrade from the previous public adapter.

## 0.1.4.post1

- Documentation and packaging revision of library 0.1.4, paired with reference adapter 0.1.4 and the exact library requirement `PyLoxone-Audio==0.1.4.post1`. Audio behaviour and frontend r12 are unchanged.

## 0.1.4

- Longer bounded feedback waits for large serially qualified audio groups.
- Full-width group/member volume sliders with percentage and −/+ controls.
- Original release: library 0.1.4, reference adapter 0.10.3.dev19 and frontend r12 on stock PyLoxone 0.10.3.

[Current release notes](https://github.com/davehocking/PyLoxone-Audio/blob/main/RELEASE-NOTES-0.2.1.md). Earlier releases remain in Git history and GitHub Releases.
