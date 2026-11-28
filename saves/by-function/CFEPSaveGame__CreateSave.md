# CFEPSaveGame__CreateSave

Status: mixed — September 27 result branch rechecked; earlier entry-flow summary retains its limits
Last updated: 2026-11-28 (confirmed retail MCE_* return codes and MEMTYPE_SCRATCHPAD buffer allocation against onslaught-decomp src/FEPSaveGame.cpp and src/MemoryCard.h; earlier: replaced disproven pre-decomp EnumerateSaveFiles_* labels and unnamed 0x00514960 with CPCMemoryCard::GetCardInfo/GetNumSaves/GetSaveName/CreateSave/GetSaveSize per cpcmemorycard-pc-save-backend-semantics.md and onslaught-decomp; 2026-11-06 callee names set to the function-name table; specimen moved into the header; the mapping status dated)
Summary: explicit save checks the slot adapter's result, but that adapter discards a close error after a complete item write.
Specimen: pristine `BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.
Source File: `references/Onslaught/FEPSaveGame.cpp` | Binary: pristine `BEA.exe.original.backup`

> Address: 0x00464c50 | Source: `references/Onslaught/FEPSaveGame.cpp` (`CFEPSaveGame::CreateSave`)

## September 27 result-branch recheck

The full caller body `[0x00464c50,0x0046548f)` is 2,111 bytes, SHA-256
`8f1cecad1e7e0560ca9e16b717b8405995afc36927b4b259c6b3d70d87b14049`.
Fresh instructions show SaveAndMarkInProgress at `0x00465045`, slot write at
`0x0046505d`, and a result comparison against zero at `0x00465062`.
Zero takes the source-correlated success branch: text tokens `0x24/0x25`,
message construction, success transition, `0x008a9584=1` and keyboard-fresh
byte clear. Nonzero goes to error handling at `0x00465107`.

The [original adapter controls](../cpcmemorycard-pc-save-backend-semantics.md#september-27-slot-write-result-recheck)
show that `fwrite=1` followed by `fclose=-1` returns zero. Its close error is
therefore invisible to this caller's decision. A short item write returns one
and does not select that success branch. This caller conclusion is static;
the new native experiment executes only the complete slot adapter, not this
dialog, the complete menu transaction or real filesystem effects. Source
`FEPSaveGame.cpp:432–499` supports the branch correspondence, not whole-body
equivalence. The earlier summary follows.

## Status
- **Verified vs Source:** Behavior-level verified against [onslaught-decomp](https://github.com/dlprentice/onslaught-decomp) (`src/FEPSaveGame.cpp:327-575` and `src/MemoryCard.h:12-20`): control flow and numeric `MCE_*` error codes match `references/Onslaught/FEPSaveGame.cpp` (with retail PC adding `SaveAndMarkInProgress`, `gSaveFromOptions`, and `CPCMemoryCard` file-backed storage)

## Signature

A `CFEPSaveGame` member with no explicit arguments and no return value.

## Purpose

Frontend Save Game menu handler that creates/overwrites a save slot (when allowed), serializes `CAREER` into a temporary buffer, and writes it to disk via `CPCMemoryCard__WriteSave`.

## High-Confidence Behavior (Binary Evidence)

- Queries card/device state and save-file counts via:
  - `CPCMemoryCard__GetCardInfo` (`0x00514960`, device/card info)
  - `CPCMemoryCard__GetNumSaves` (`0x005149c0`, earlier `EnumerateSaveFiles_1`, count saves)
- Computes required save size via `CCareer__SizeOfSaveGame()` (passed through `CPCMemoryCard__GetSaveSize` `0x00515190`) and performs a space/limit check (notably `numsaves > 4095`).
- If space is insufficient and overwrite is not allowed, shows a delete/overwrite prompt path.
- Locates an existing save with the same name via `CPCMemoryCard__GetSaveName` (`0x00514a80`, earlier `EnumerateSaveFiles_2`) + string compare, recording the existing slot index.
- Selects a slot / resolves overwrite rules via `CPCMemoryCard__CreateSave(device, save_name, &slot, allowed_overwrite)` (`0x00514be0`, earlier `EnumerateSaveFiles_Main`).
- On success (`res == MCE_SUCCESS`, `0`):
  1. allocates `buf` for `size` bytes (`new (MEMTYPE_SCRATCHPAD) BYTE[buffersize]` in `onslaught-decomp` `src/FEPSaveGame.cpp:469`)
  2. `CCareer__SaveAndMarkInProgress(&CAREER, buf)` (sets `mCareerInProgress` before dumping)
  3. `CPCMemoryCard__WriteSave(device, slot, save_name, buf, size)`
  4. Shows success/failure UI message boxes and updates frontend state.
  5. Frees `buf`.

## Notes / Open Questions

- Byte-matched retail PC (`onslaught-decomp` `src/MemoryCard.h:12-20`, `src/FEPSaveGame.cpp:447-541`) confirms the exact `MCE_*` numeric codes from Stuart's source: `MCE_SUCCESS = 0`, `MCE_FAILURE = 1`, `MCE_NOCARD = 2`, `MCE_UNFORMATTED = 3`, `MCE_CORRUPT = 4`, `MCE_CARDFULL = 5`, `MCE_FILEEXISTS = 6`, `MCE_NOFILE = 7`, `MCE_TOO_MANY_SAVES = 8`.
- This PC port implements the console-shaped `MEMORYCARD.*` interface via `CPCMemoryCard` backed by `savegames\\<name>.bes` files (see [`CPCMemoryCard__WriteSave`](../cpcmemorycard-pc-save-backend-semantics.md)), rather than console memory-card hardware.
