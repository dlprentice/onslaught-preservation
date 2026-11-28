# High-impact call chains

Status: active — static summary
Last updated: 2026-11-28 (aligned CPauseMenu__Resume, CFEPDebriefing__Init, CWorld__Load, and CText__GetFollowingString names per onslaught-decomp; updated retired Companion wording after the 2026-11-21 retirement into Onslaught CE; earlier: 2026-11-06 companion named; primary owner name follows the published function table; earlier: retired tools no longer described as current)
Summary: static call chains with their product consequence for save and options persistence, the world lifecycle and text lookup.

These chains explain product-relevant ownership and side effects. They are
static evidence unless a linked runtime contract says otherwise.

## Save and options persistence

| Path | Static chain | Product consequence |
| --- | --- | --- |
| Load game | `CFEPLoadGame__StartLoad` → `CCareer__Load` → conditional `CFEPOptions__WriteDefaultOptionsFile` | Loading a retail save can update the boot-time options snapshot. |
| Main menu save | `CFEPMain__Process` → `CCareer__Save` and `CFEPOptions__WriteDefaultOptionsFile`, with an optional platform save write | Career and global options can be persisted by the same frontend transition. |
| Pause resume/exit | `CPauseMenu__Resume` (`0x004d06e0`, earlier `CPauseMenu__ResumeGameAndPersistOptions`) → `CCareer__Save` → optional `CPCMemoryCard__WriteSave` → `CFEPOptions__WriteDefaultOptionsFile` | Resume/exit can update both career data and `defaultoptions.bea`. |
| Debrief | `CFEPDebriefing__Init` (`0x00456780`, earlier `CFEPDebriefing__Initialize`) prepares debrief state upstream of the persistence paths | Debrief initialization itself is not the save write. |

Primary owners are
[`CFEPLoadGame__StartLoad`](../saves/by-function/CFEPLoadGame__DoLoad.md),
[`CCareer__Save`](../saves/by-function/CCareer__Save.md),
`CPauseMenu__Resume` (`0x004d06e0`, earlier `CPauseMenu__ResumeGameAndPersistOptions` in the decompilation notes, not yet published),
and the [save/options contract](../saves/save-options-startup-compatibility.md).
These relationships are why save-editing tools — including [Onslaught CE](https://github.com/dlprentice/onslaught-ce)'s
native career management and, previously, the retired Onslaught Companion (in
[Onslaught-Career-Editor](https://github.com/dlprentice/Onslaught-Career-Editor) at pinned commit `51129bab`) — patch
real baseline files, preserve unknown bytes, and write separate outputs instead of synthesizing saves.

## World lifecycle

`CWorld__Load` (`0x0050b520`, earlier `CWorld__LoadWorldFile`) calls `CWorld__LoadWorld` (`0x0050b9c0`), which in turn reaches header
loading, LOD initialization, initial-thing spawning, and waypoint loading.
Teardown is owned by the corresponding world shutdown/reset cluster. The
reviewed ABI for `CWorld__LoadWorld` has three stack arguments and `RET 0x0c`;
see `CWorld__LoadWorld` (in the decompilation notes, not yet published) and the
reviewed correction plan (archived research record, not published).

## Text lookup

- `CText__Init` (`0x004f2150`) loads the language table and seeds the version, count, text-pool
  and audio-pool state.
- `CText__GetStringById` (`0x004f2580`) performs the versioned entry lookup and returns the
  text-pool fallback after a miss.
- `CText__GetFollowingString` (`0x004f2500`, earlier `CText__GetStringByIdAfter`) performs grouped lookup relative to a matched id
  and uses the same fallback boundary.

See `CText__Init` (in the decompilation notes, not yet published). These static paths
support the language decoder and mission-text maps, but do not prove every DAT
variant or runtime localization behavior.

## Claim boundary

The chains establish bounded call relationships and observed side-effect
ownership. They do not prove every branch, exact object layout, runtime timing,
patch safety, or rebuild parity. Function names follow
[onslaught-decomp](https://github.com/dlprentice/onslaught-decomp); earlier pre-decomp
labels are noted where referenced.
