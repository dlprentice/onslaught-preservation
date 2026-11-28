# CFEPSaveGame__IsCheatActive

Status: mixed — inherited cheat reference with scoped autoconfig identity correction
Last updated: 2026-11-28 (aligned receiver class, parameter table, and algorithm to CFEPSaveGame::IsCheatActive reading this->mSaveGameName per onslaught-decomp; corrected Goodies caller from CFEPGoodies::Initialize 0x0045c870 to CFEPGoodies::Process 0x0045d7e0 for indices 0 and 5; earlier: 2026-11-06 Specimen line added, source pin set to the README commit, return type stated as a boolean, callers not surveyed are marked as such; earlier: removed private-evidence references and decompiler-style code)
Summary: retain the retail early-return behavior while separating autoconfig-test and developer-mode fields.
Specimen: `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.
Source File: `references/Onslaught/FEPSaveGame.cpp` at `c3d8ac464259942b83fa8aa7f867c856e77b734d` | Binary: pristine BEA.exe.original.backup, SHA-256 74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750

> The subsystem page [Cheat codes](cheat-codes.md) supersedes this note's receiver-class caveat: the decompilation names the function as a member of `CFEPSaveGame`.

> Address: 0x00465490 | Source: `references/Onslaught/FEPSaveGame.cpp`

## Autoconfig identity correction — September 19

As corrected on 2026-09-19, the first read at `00465490` concerns `00662df4`, CLIParams `+3c`, cleared
by its initializer and set by `-autoconfigtest`. It is distinct from developer
selector `00662dd0` (`+18`). Nonzero still takes `004654a0 → 0046551c`, returning
one before index/name processing. The old `g_bDevModeEnabled` name was misleading;
the measured early-return behavior remains valid.

This flag also has automation consumers. On its gated counter branch,
`CGame__Update` clears it at `0046ea2e` and sets byte `00679ec1` at `0046ea34`.
That observation does not audit the complete automation sequence. Source
`references/Onslaught/FEPSaveGame.cpp`:545–564 has a different, PS2-only `mDevKit` bypass; it must
not supply the retail field identity by analogy.

Private `<maintainer evidence>/test-runs/cli-startup-20260919/selector-neighbors.json`
binds the complete enclosing bodies. This function's `[00465490,0046552b)`
bytes have SHA-256 `39aaeea83c1a3635708e30f6329e68af2435b9c4b7904f62d0d62b4e195dc4fe`.
The function is a member taking the cheat index and returning a boolean (a 32-bit value). The September 19 check alone did not revalidate receiver-class ownership, which [onslaught-decomp](https://github.com/dlprentice/onslaught-decomp) (`src/FEPSaveGame.cpp:590-606`) subsequently byte-matched as `BOOL CFEPSaveGame::IsCheatActive(int cheatno)`.

## Status
- **Signature:** `BOOL CFEPSaveGame::IsCheatActive(int cheatno)` (`__thiscall`; receiver in `ECX` is `CFEPSaveGame*`, reading `this->mSaveGameName`).
- **Verified vs Source:** Partially (mechanism and `CFEPSaveGame` ownership confirmed; retail code table and early-return flags differ from source)

## Purpose

XOR-decrypts cheat codes stored in the binary and checks if the current save game name (`CFEPSaveGame::mSaveGameName`) contains the specified cheat code. This is the core function that enables all cheat code functionality in the PC port.

## Historical source-shaped signature

Earlier notes mistakenly modelled this function as a `CCareer` member (receiver in `ECX`); `CCareer` does not store the save name. In both `references/Onslaught/FEPSaveGame.cpp` and byte-matched `onslaught-decomp` (`src/FEPSaveGame.cpp:590-606`), the receiver is `CFEPSaveGame*`.

## Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| this (ECX) | `CFEPSaveGame*` | Pointer to front-end save-game page instance (stores `mSaveGameName`) |
| cheatno | `int` | Index into cheat table (0-5 known in retail BEA.exe) |

## Return Value

- **TRUE (1)**: Query admitted by the name/code match or either early-return flag below
- **FALSE (0)**: Cheat is not active

## Algorithm

```
1. Check CLI autoconfig-test flag +3c (0x00662df4)
   - If set, return TRUE (all cheats enabled)

2. Check g_bAllCheatsEnabled (0x00679ec1)
   - If set, return TRUE (all cheats enabled)

3. Calculate cheat code address:
   - codePtr = 0x00629464 + (cheatIndex * 256)

4. XOR decrypt cheat code:
   - key = "HELP ME!!" (at 0x00629a64)
   - The binary XOR-decrypts only the first `keyLen` bytes (9) of the 0x100-byte block:
     decrypted[i] = encrypted[i] ^ key[i]  for i in [0..keyLen)
   - Remaining bytes in the 0x100-byte block are ignored

5. Convert `this->mSaveGameName` (`WCHAR[]` on `CFEPSaveGame`) to `char*` via `FromWCHAR`

6. Use strstr(saveName, decryptedCode)
   - If found (non-NULL), return TRUE
   - If not found (NULL), return FALSE
```

## Memory References

| Address | Purpose |
|---------|---------|
| 0x00629464 | Encrypted cheat code table |
| 0x00629a64 | XOR key "HELP ME!!" |
| 0x00662df4 | CLI autoconfig-test flag; nonzero bypasses name/code checks |
| 0x00679ec1 | g_bAllCheatsEnabled flag |

## Known Cheat Indices

| Index | Decrypted Code | Effect |
|-------|----------------|--------|
| 0 | MALLOY | All goodies (works without patch) |
| 1 | TURKEY | All levels |
| 2 | V3R5IOF | Version display (decoded from BEA.exe; no call sites found) |
| 3 | Maladim | God mode (visible toggle under `Controller Options`; real combat-damage effect confirmed) |
| 4 | Aurore | Free camera toggle (debug input) |
| 5 | latête | Goodie gating bypass + state override |

## Callers

- `CFEPGoodies::Process` (`0x0045d7e0`) - checks index 0 (`MALLOY`) and index 5 (`latête`); `0x0045c870` is `CFEPGoodies::Deserialise`, which does not call `IsCheatActive`
- `PauseMenu` - checks index 3 (`Maladim`) for god mode toggle
- Other callers are listed in [Cheat codes](cheat-codes.md#how-a-cheat-switches-on) (`CFEPLevelSelect::IsWorldUnlocked` for index 1, `CGame::ReceiveButtonAction` for index 4).

## Important Discovery

**B4K42 is NOT checked by IsCheatActive!**

The source code (`FEPSaveGame.cpp`) shows `B4K42` in the internal/source table, while the Steam binary's table shows `Maladim` at index 3. Current canonical interpretation is build divergence (source/internal vs Steam retail table), with no confirmed separate retail `B4K42` path.

## Notes

- The cheat codes use **substring matching** - "MyMALLOYSave" would match MALLOY
- XOR encryption is trivially reversible - the key is stored in plaintext
- This function is a **thiscall** - first parameter is in ECX register
