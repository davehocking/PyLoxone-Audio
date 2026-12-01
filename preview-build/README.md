# Version-bound integration preview

For 0.2.0, start with the [adapter compatibility and maintainer guide](../adapters/pyloxone/jo-review/README.md). The complete source reference is `adapters/pyloxone/overlay/custom_components/loxone`; library and adapter labels are both 0.2.0, while the upstream host baseline is separately pinned.

The adapter requires the guarded-send/observer API interface. Unmodified public API 0.6.1 is insufficient. Do not install this source reference using that dependency or remove its guards. Coordinate the compatible upstream API release and exact pin first. The library itself has no pyloxone-api dependency.

No current normal-installation archive is supplied with an unresolved communication dependency. The nested preview directory is not itself a HACS repository. See [update and recovery](../UPDATING.md) for backup, paired component/resource update and configuration rollback requirements.
