# Groups and presets

Open **Audioserver Management** from the native Group/Join entry or the supplied dashboard card. A room's controls act on that room. A group's **Media Controls** opens a group-named playback view using group actions, not an arbitrary member's player dialog.

## Config fixed groups

Membership is defined in Loxone Config and cannot be edited here. **Membership locked** is a passive roster label: it does not disable playback or group volume. The group view shows the fixed members and available group actions. The request-address room is not an elected leader or a replacement for the group.

## Temporary groups

Use the existing grouping controls to select eligible rooms and save useful arrangements as presets. Available actions depend on current topology, source and feedback. A stale or changed group can refuse an action instead of applying it to a different set of rooms.

## Rooms & Speakers

The directory lists audio rooms alphabetically, including Config-group rooms. A link icon and group name show actual deployed membership; a saved template alone does not make a room grouped. **View group** highlights that exact group in Deployed Groups, where **Media Controls** opens its shared playback view. An independent room's **Media Controls** opens its ordinary room player. Unknown or incomplete membership is not called independent. Search and **Grouped only** affect this directory only.

Room volumes in the directory are read-only. Playback and volume stay in the existing room and group controls. On narrow screens the directory stacks below the group/template panels.

## Volume

Config fixed-group volume now scales each room proportionally from its confirmed starting level. For example, rooms at 20% and 40% become 30% and 60% when the group is moved from 30% to 45%. Targets round to the nearest integer (halves up) and cap each room at 100%, without redistributing the excess. The displayed group value is the rounded average of the actual resulting room levels, so saturation can make it lower than requested. A room at zero stays zero while another room has a positive starting level.

Requesting zero silences all members. Requesting the already displayed nonzero group level is a no-op. If all rooms are at zero, positive proportional scaling has no known balance: set an individual room level first. Temporary/dynamic groups retain their existing equal percentage-point adjustments, and room-only volume remains absolute. Preset volumes and announcements are unchanged.

Feedback and errors remain tied to the current selection; normal use does not require deliberate pauses between adjustments. Each changed fixed room needs a strict native command acknowledgement. Group requests finish on native acceptance even when feedback is delayed, clamped or unchanged; displayed levels remain passive observations, not a claim of physical confirmation. A failed or uncertain partial operation is not automatically retried or undone.

See [announcements](AUTOMATIONS.md) for explicit target choices. Announcements do not change group membership.
