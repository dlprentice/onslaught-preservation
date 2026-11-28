# CCareer__IsEpisodeAvailable

Status: active function note
Last updated: 2026-11-28 (corrected caller/purpose: IsEpisodeAvailable exclusively gates Goodie unlock instructions in CCareer::UpdateGoodieStates, not multiplayer level locking, which is handled by CFEPMultiplayer; aligned pinned source span references/Onslaught/Career.cpp:1428-1443 and SINT parameter; earlier: aligned CCareer__GetNodeFromWorldNo 0x0041b8f0 per onslaught-decomp; earlier: 2026-11-06 Specimen line added, unpublished fixture sentence replaced by what is and is not published; earlier: removed private-evidence references)
Summary: `CCareer__IsEpisodeAvailable` at `0x00421570`: which campaign completions mark each campaign episode available for Goodie unlock-instruction hints in `CCareer::UpdateGoodieStates`.
Specimen: `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

> Address: 0x00421570 | Source: `references/Onslaught/Career.cpp:1428-1443`

## Status
- **Verified vs Source:** Yes (the retail body in [onslaught-decomp](https://github.com/dlprentice/onslaught-decomp) `src/Career.cpp:1743-1758` matches the pinned source switch table and its `mComplete` checks)

## Purpose
Campaign episode availability check used exclusively by `CCareer::UpdateGoodieStates()` (episodes `1..8`, `references/Onslaught/Career.cpp:904-1026`; `onslaught-decomp` `src/Career.cpp:953-1075`) to gate `SET_GOODIE_INSTRUCTION(...)`, revealing Goodie unlock hints (`GS_INSTRUCTIONS`, state `1`). It has zero callers in `CFEPMultiplayer` or any multiplayer code.

## Signature

Takes the episode number and returns a boolean (`BOOL CCareer::IsEpisodeAvailable(SINT ep)` in `references/Onslaught/Career.h:180` and `Career.cpp:1428-1443`).

## Unlock Table (Source)
Source (`references/Onslaught/Career.cpp:1428-1443`): `CCareer::IsEpisodeAvailable(SINT ep)`

| Episode | Condition |
|---------|-----------|
| 0 | Always available |
| 1 | Always available |
| 2 | `COMPLETE_LEVEL(110)` |
| 3 | `COMPLETE_LEVEL(231)` or `COMPLETE_LEVEL(232)` |
| 4 | `COMPLETE_LEVEL(331)` or `COMPLETE_LEVEL(332)` |
| 5 | `COMPLETE_LEVEL(431)` or `COMPLETE_LEVEL(432)` |
| 6 | `COMPLETE_LEVEL(521)` or `COMPLETE_LEVEL(522)` or `COMPLETE_LEVEL(523)` or `COMPLETE_LEVEL(524)` |
| 7 | `COMPLETE_LEVEL(621)` or `COMPLETE_LEVEL(622)` |
| 8 | `COMPLETE_LEVEL(741)` or `COMPLETE_LEVEL(742)` |

## Notes
- Called exclusively from `CCareer::UpdateGoodieStates()` (`0x0041c470`) to reveal Goodie unlock instructions (`GS_INSTRUCTIONS`); episode `1` is always available, which is why a blank career reset leaves Goodies `0, 1, 8, 14, 33, 36, 41, 42, 43` in state `1` (see [CCareer__UpdateGoodieStates](../../saves/by-function/CCareer__UpdateGoodieStates.md))
- **Not multiplayer level gating:** Multiplayer has 15 levels (6 skirmish, 6 co-op, 3 versus), and a blank save shows 3 of 6 skirmish and 3 of 6 co-op levels locked, but that gate does **not** call `IsEpisodeAvailable`. In retail `CFEPMultiplayer::Render` (`0x0051d160`, `mp_cell_open` in `onslaught-decomp` `src/FEPMultiplayer.cpp:219-234`) and `CFEPMultiplayer::ButtonPressed` (`0x0051ccb0`, `src/FEPMultiplayer.cpp:131-137`), columns `0..2` (`x < 3`; 9 levels: 3 skirmish, 3 co-op, 3 versus) are always open (except under `-e3`, where `mp_cell_open` locks cell `(2, 0)` = level `859`), and columns `3..5` (`x >= 3`; the other 3 skirmish and 3 co-op levels) unlock solely when world `800` or world `741` is complete (`CAREER.GetNodeFromWorldNo(800)->mComplete || CAREER.GetNodeFromWorldNo(741)->mComplete`)
- Evaluated at runtime, not stored directly in the save file
- The retail body confirms this gate checks `CCareerNode.mComplete` (`node+0x04 == 1`) for the world set in each case; it does not use link states.

## Related Functions
- [CCareer__UpdateGoodieStates](../../saves/by-function/CCareer__UpdateGoodieStates.md) - Sole caller (gates `SET_GOODIE_INSTRUCTION` for episodes 1..8)
- `CCareer__GetNodeFromWorldNo` (`0x0041b8f0`, earlier `CCareer__GetNodeFromWorld`; in the decompilation notes, not yet published) - Used to resolve world ids into `CCareerNode*`
- [CCareer__Update](CCareer__Update.md) - Marks nodes complete, affecting `COMPLETE_LEVEL(...)`
- [Career graph semantics](../../saves/career-graph.md) - Distinguishes node-complete gates (episodes) vs link-complete gates (career map world unlock)
