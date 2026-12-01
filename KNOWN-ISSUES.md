# Current limits

- Previous-source bookmarks are in memory; reload/restart can discard them.
- Seeking and position return depend on source/player support; complete queues are not reconstructed.
- Fixed-group membership is managed in Loxone Config.
- Announcements require a qualified target and native event feedback; missing or uncertain feedback can leave an operation unavailable rather than replaying it blindly.
- The reference adapter requires a compatible guarded-send/observer API release; stock API 0.6.1 lacks that contract.
