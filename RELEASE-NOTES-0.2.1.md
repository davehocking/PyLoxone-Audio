# PyLoxone-Audio 0.2.1

A bug-fix release for pausing multiple rooms while a dynamic group exists.

- Already-paused or stopped rooms, and fully quiet groups, can satisfy Pause from fresh native feedback without sending redundant commands.
- Playing or unqualified targets retain the existing guarded command path. Genuine errors remain visible; no automatic retries, fallbacks, volume changes or group-membership changes are added.
- The library provides one shared pause-state qualifier, used by the matching reference adapter.

Update **both the library and reference audio adapter to 0.2.1**. Installing the library alone does not update an existing Home Assistant integration. The complete technology-trial preview includes the matching adapter and patched API; its pinned host and installation requirements still apply.

Preserve local customisations, including climate changes, and take a full downloaded Home Assistant backup before changing an installation. The frontend and communication API are unchanged by this fix.

Thanks to SebastianEitzert for the large-installation report and testing input.
