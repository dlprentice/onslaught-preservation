# Goodies save and unlock contract

Status: active save contract
Last updated: 2026-11-28 (clarified 233 defined non-reserved save slots 0..232 vs 230 wall-displayable slots 0..70 and 74..232; updated retired Companion ownership wording and pinned historical Companion paths to commit 51129bab after the 2026-11-21 retirement into Onslaught CE; earlier: 2026-11-06 companion migration into CE noted, current ownership wording and published source named; earlier: retired AppCore/WinUI tools in the past tense)
Summary: the 300 Goodie states in the career block, which indices the wall shows, and how unlocks are decided.
Evidence: MEASURED — pristine instructions and the tracked gold save; SOURCE — `Career.cpp`, `FEPGoodies.cpp`.
Specimen: pristine Steam retail `BEA.exe`, held as `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

This document owns the public format boundary and the evidence needed to interpret the product. Exact unlock descriptions were tabulated in the retired Companion's [`GoodieUnlockRequirementService.cs`](https://github.com/dlprentice/Onslaught-Career-Editor/blob/51129bab45489e5e45ee1c047cbcd8072bf4cc50/companion/OnslaughtToolkit.Godot/Careers/GoodieUnlockRequirementService.cs) (Onslaught-Career-Editor at pinned commit `51129bab`), backed by the pinned source references [`Career.cpp`](https://github.com/dlprentice/Onslaught/blob/c3d8ac464259942b83fa8aa7f867c856e77b734d/Career.cpp) and [`FEPGoodies.cpp`](https://github.com/dlprentice/Onslaught/blob/c3d8ac464259942b83fa8aa7f867c856e77b734d/FEPGoodies.cpp); player-facing career and Goodies management now lives natively in [Onslaught CE](https://github.com/dlprentice/onslaught-ce).

## Save layout

`CCareer` stores 300 four-byte Goodie states. The retail save view (followed by save editors, including the retired Companion's `CareerSave`) is:

```text
offset(index) = 0x1F46 + index * 4
stored indices = 0..232 (the wall shows 0..70 and 74..232)
reserved indices = 233..299
storage end = 0x23F6 (exclusive)
```

| Dword | Meaning | UI state |
| ---: | --- | --- |
| `0` | unknown | Locked |
| `1` | instructions available | Locked with hint |
| `2` | newly unlocked | Gold badge |
| `3` | previously viewed | Blue badge |

Steam `CFEPGoodies__Render` (`0x0045E0D0`) confirms that states `0` and `1`
both keep the dark interior. State `0` uses the gray tight ring; state `1` uses
the pale/white tight ring and can display the unlock hint. Neither ring is the
cursor. Selection is a separate animation that expands the selected ring to
`1.25x` and rotates it by up to 45 degrees. State `2` renders gold and state `3`
renders blue. Stuart's `FEPGoodies.cpp` has the same state switch. Horizontal
wall panning changes projected screen position, not the cursor coordinate used
by `get_goodie_number`.

The retired AppCore editor accepted only a real `10004`-byte, version-`0x4BD1` baseline, refused in-place Goodie patching, limited writes to displayable indices, and preserved unselected and reserved bytes ([`BesFilePatcher.cs`](https://github.com/dlprentice/Onslaught-Career-Editor/blob/4ac3c9ae32d97c1293858c49bf9cc485eb814f28/OnslaughtCareerEditor.AppCore/BesFilePatcher.cs), Onslaught-Career-Editor `4ac3c9ae`). After it, the retired Companion's [`CareerSave`](https://github.com/dlprentice/Onslaught-Career-Editor/blob/51129bab45489e5e45ee1c047cbcd8072bf4cc50/companion/OnslaughtToolkit.Godot/Careers/CareerSave.cs) (Onslaught-Career-Editor `51129bab`) and its tests implemented this contract until the standalone Companion GUI was retired on 2026-11-21; player-facing career and Goodies management now lives natively in [Onslaught CE](https://github.com/dlprentice/onslaught-ce) (see [`docs/PROGRAM.md`](https://github.com/dlprentice/onslaught-toolkit/blob/main/docs/PROGRAM.md)).

MissionScript handlers use one-based indices:

```text
script index = save index + 1
save offset = 0x1F46 + (script index - 1) * 4
```

Script index `0` is invalid and would underflow the Goodie array.

## Unlock ownership

The product's source-backed rules cover:

- sequential character bios at indices `0..7`;
- campaign, kill-count, boss, and race unlocks through index `70`;
- three source-backed image Goodies at `71..73`;
- S-rank developer items at `74..77`;
- C-, B-, and A-grade concept-art bands at `78..200`;
- cutscene-driven FMV entries at `201..232`;
- reserved-byte guidance at `233..299`.

Mission scripts unlock save indices `50`, `52`, and `67..70`. FMVs are set by game cutscene handlers rather than `CCareer__UpdateGoodieStates`; save index `232` maps to cutscene `33` because cutscene `32` is absent.

The source table label for Goodie `66` suggests A grades, but the recomputation path counts 26 C-or-better campaign grades. The recomputation behavior is the current authority unless controlled retail runtime evidence establishes a divergence.

## Resource and wall evidence

The checked PC install contains 232 matching Goodie archives for 233 defined non-reserved save slots (`0..232`, of which 230 — `0..70` and `74..232` — are displayable on the Goodies wall). Parsed `GDAT` families were:

| Kind | Interpreted family | Count |
| ---: | --- | ---: |
| `0` | texture/artwork | 149 |
| `1` | model/gallery | 45 |
| `2` | video/cutscene | 33 |
| `3` | level/metadata | 5 |

Every parsed archive's embedded Goodie index matched its filename index. Save index `232` is the only non-reserved (and wall-displayable) slot without a matching `goodie_232_res_PC.aya` in that corpus.

Goodies `71..73` have source data-table entries, unlock/instruction hooks, and shipped texture-only archives (`ca_be_final01`, `ca_be_final02`, and `ca_bea_battle_pic`). The wall can never show them. The retail wall mapper `get_goodie_number` (`0x0045cb80`) is identical to `FEPGoodies.cpp:393-438`: row 0 gives 0-7, 66-70 (`add eax,0x3a`) and 74-77; row 1 gives 8-65; row 2 gives 201-232; row 3 gives 78-200. No cell produces 71-73, which matches the copied-profile observation of top-row navigation (`66, 67, 68, 69, 70, 74`). `UpdateGoodieStates` can still mark them new, so they can be earned but never viewed. The retired WinUI career editor could preview those shipped artwork resources.

## Bounded retail consumption

Stuart Gillam's published source (pinned as the [README](../README.md) describes) establishes the four-byte state shape and state meanings, but its frontend implementation and addresses do not define the console-derived Steam release. The checked Steam executable owns the offsets used here: `CCareer__Load` copies the serialized career from file offset `0x0002`, the retail Goodie array begins at file offset `0x1F46`, and `CFEPGoodies` maps wall coordinate `(2,0)` to save index `2`.

A controlled A/B with the retired WinUI/AppCore editor used disposable copies of one real `10004`-byte, version-`0x4BD1` career save. The control retained Goodie `2 = 0`; the edited output set its dword at `0x1F4E` to `2`. The output differed only at byte `0x1F4E` (`00` to `02`); all other bytes, including reserved indices `233..299`, matched, and the source hash was unchanged. Same-file output and a new output inside the installed game tree were both rejected without creating or changing a file.

Both app-owned game copies had the same verified copied `BEA.exe`. Before any Goodies-wall interaction, automated retail selection of the sole staged save exposed runtime states `1,0,0` for Goodies `1..3` in the control and `1,2,0` at the same addresses in the edited arm. With the live `CFEPGoodies` object at its checked retail vtable and cursor `(2,0)`, the edited cell was gold and exposed `Unlocked! Col. Chuck Kramer`; opening it changed the live state from `2` to `3`, turned the cell blue, and displayed the Kramer image. The control target remained dark at raw state `0`. Process memory before selection, the live cursor, the retail mapper, the label, and the automatic state transition establish the identity; ring appearance alone does not. The Steam load flow also rewrote the copy's `defaultoptions.bea` as an exact mirror of the selected save buffer before wall interaction, independently confirming which buffer it consumed. The staged save and mirror remained byte-identical to the edited output after the live `2`-to-`3` transition, so persistence of the viewed state was not established.

The tested save was named `Maladim`, which makes retail cheat index `3`
available for the unrelated God-mode menu option. Fresh Steam decompilation shows
that `CFEPGoodies__Process` checks only indices `0` (`MALLOY`) and `5`
(`latête`), so that name did not activate an all-Goodies display override. This
establishes causality for Goodie `2` load, wall display, and live state
transition only; it is not a generic no-cheat runtime baseline.

## Corrected offset boundary

The former aligned-view note that treated `0x22D4` as `mCareerInProgress` was wrong:

```text
Goodie 228 = 0x1F46 + 228 * 4 = 0x22D6
mCareerInProgress = file offset 0x248A
```

Writing a progress flag at `0x22D4` corrupts the neighboring Goodie dword. Any editor must use the true view (as the retired Companion's `CareerSave` did).

## Claim boundary

Source tables and static retail evidence establish layout and likely unlock ownership. Copied-save tests establish broad byte preservation, and the bounded retail A/B above establishes Goodie `2` load, wall display, and live transition from new to old. It does not establish disk persistence after that transition, every runtime wall path, retail/source identity for every rule, or rebuild parity. No game payload, private artifact path, or installed-game mutation belongs in this repository.
