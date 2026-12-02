# See PyLoxone Audio

Explore the working interface in dark mode. Screenshots are cropped for focus, with personal room and account names redacted.

These images show the matching integration UI; the integration changes are being reviewed upstream. Check the [current compatibility requirements](../README.md#compatibility-and-installation) before installing.

## 1. Audioserver Management

![Audioserver Management layout](images/audioserver-management-dark.png)

Deployed groups and saved presets appear on the left, while an alphabetical Rooms & Speakers directory sits on the right. Narrow screens stack these panels for easier viewing. The directory supports filtering and searching, displays deployed group membership, and opens relevant media controls. Volume readings here are display-only.

## 2. Group media controls

![Group playback controls](images/group-controls-dark.png)

Group-specific Media Controls show the group name, playback actions and shared volume. Use **Rooms** to inspect the membership and available room controls. Config fixed groups retain their Loxone Config membership and display "Membership locked," though playback and volume remain available. Temporary groups can be created, and useful arrangements saved as presets; note that a saved preset does not mean the group is currently deployed.

## 3. Music browsing and now playing

![Browse music sources](images/browse-music-dark.png)

Supported Local Library, Spotify, and radio sources can be browsed and searched. The native Home Assistant player displays track information and artwork when supplied by the source. Playback, volume, source selection, Shuffle/Repeat, and seeking depend on source support and current state. Line-In mutes or unmutes rather than controlling external equipment.

![Native Home Assistant room player with track artwork](images/room-player-dark.png)

Track details and artwork appear in Home Assistant's existing room player, rather than a replacement player card. The player pictured is idle, with its track information retained.

## 4. On a phone

<img src="images/mobile-management-dark.png" width="360" alt="Dark-mode management at phone width, with groups above the speaker directory">

The interface adapts to smaller screens by stacking panels vertically. Room controls remain beside each directory entry.

_Responsive browser capture at 430 px width._

For detailed usage instructions, see [USER-GUIDE.md](../USER-GUIDE.md).
