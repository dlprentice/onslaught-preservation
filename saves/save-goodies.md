# Save Goodies quick reference

Status: active — quick reference for where Goodie states live in a save and the corrections an editor must keep
Last updated: 2026-11-28 (clarified 233 defined non-reserved slots 0..232 vs 230 wall-displayable slots 0..70 and 74..232, and aligned 71..73 wall unreachability with goodies-system.md; updated retired Companion ownership wording and pinned historical Companion paths to commit 51129bab after the 2026-11-21 retirement into Onslaught CE; earlier: 2026-11-06 companion migration into CE noted, current ownership wording; earlier: retired AppCore/WinUI tools in the past tense)
Summary: where the Goodie states live in a `.bes` save and the corrections an editor must keep.

The authoritative format and evidence boundaries are in [goodies-system.md](goodies-system.md). Unlock copy for the retired standalone Companion lived in [`GoodieUnlockRequirementService.cs`](https://github.com/dlprentice/Onslaught-Career-Editor/blob/51129bab45489e5e45ee1c047cbcd8072bf4cc50/companion/OnslaughtToolkit.Godot/Careers/GoodieUnlockRequirementService.cs) (Onslaught-Career-Editor at pinned commit `51129bab`); player-facing career and Goodies features now live natively in [Onslaught CE](https://github.com/dlprentice/onslaught-ce).

## Storage

- Save size: `10004` bytes
- Version word: `0x4BD1`
- True Goodie base: `0x1F46`
- Entry offset: `0x1F46 + index * 4`
- Stored entries: `300`
- Defined non-reserved entries: indices `0..232` (233 slots; 230 are displayable on the Goodies wall — `0..70` and `74..232` — while `71..73` are never shown)
- Reserved entries: indices `233..299`; preserve them

| Raw dword | State | Product display |
| ---: | --- | --- |
| `0` | unknown | Locked |
| `1` | instructions | Locked with hint |
| `2` | new | Gold badge |
| `3` | old | Blue badge |

MissionScript Goodie indices are one-based: `script index = save index + 1`. Script index `0` is invalid.

## Consequential boundaries

- Patch only a real copied baseline; never synthesize a save or write in place.
- Preserve every byte outside explicitly selected displayable Goodie dwords.
- Goodies `71..73` have source unlock hooks and shipped texture resources, but retail `get_goodie_number` (`0x0045cb80`, identical to `FEPGoodies.cpp:393-438`) produces no wall cell for them (top-row navigation moves from `70` to `74`; see [goodies-system.md](goodies-system.md)).
- Goodie `232` maps to cutscene `33` and lacks a matching `goodie_232_res_PC.aya` in the checked PC archive set.
- Goodie `228` is at `0x22D6`. The old `0x22D4` aligned-view value is not `mCareerInProgress`; that flag is at file offset `0x248A`.

The retired Companion's [`CareerSave`](https://github.com/dlprentice/Onslaught-Career-Editor/blob/51129bab45489e5e45ee1c047cbcd8072bf4cc50/companion/OnslaughtToolkit.Godot/Careers/CareerSave.cs) (Onslaught-Career-Editor `51129bab`) and its tests implemented the byte-preserving Goodie edit before the standalone Companion GUI was retired on 2026-11-21; player-facing career and Goodies management now lives natively in [Onslaught CE](https://github.com/dlprentice/onslaught-ce) (see [`docs/PROGRAM.md`](https://github.com/dlprentice/onslaught-toolkit/blob/main/docs/PROGRAM.md)).
