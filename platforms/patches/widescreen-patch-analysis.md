# Widescreen Patch Analysis

Status: historical external-patch analysis; guard-byte section withdrawn 2026-07-28
Last updated: 2026-11-28 (corrected Regions 13-28 code-cave size to 131 changed bytes across a 585-byte span and distinguished 0xCC INT3 padding in Regions 12-17 from 0x00 .text section-tail zero padding in Regions 18-28 past VirtualSize 0x1D6F9D; corrected Region 3 0x00129696 from INT3 padding to BuildDeviceList jne rel32 low byte; fixed owner_fn attributions for Regions 1-2 and 6-11 against onslaught-decomp, 0x005E4AF0 4/3 vs 0x005D8BC4 0.75f aspect constants, and cave 0x005D7F9D BackBufferHeight/BackBufferWidth division order; earlier: 2026-11-06 measurement scope narrowed, bypass claim marked INFERRED, withdrawn recipe reduced to one sentence, region address spaces labelled, tool basis stated)
Summary: the 28-region `BEA_Widescreen.exe` diff and what each region does.
Specimen: pristine `BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

> Analysis of BEA_Widescreen.exe modifications to understand resolution/aspect ratio patching
> Written: December 2025

Status note: this is historical external widescreen-patch analysis and attribution evidence. It is not the patch contract of the retired WinUI/AppCore catalogue, and it does not by itself prove that catalogue's `resolution_gate`/`force_windowed` copied-game flow, runtime FOV parity, or no-noticeable-difference rendering.

## Summary

| Property | Value |
|----------|-------|
| Original File | BEA.exe (Steam) |
| Original SHA256 | `74154BFAE14DDC8ECB87A0766F5BC381C7B7F1AB334ED7A753040EDA1E1E7750` |
| Patched File | BEA_Widescreen.exe |
| Patched SHA256 | `67994E5F5F418CCA2ED253AB643112AC3A82EA1647E8172027EB9C9CC7B37F61` |
| File Size | 2,506,752 bytes (unchanged) |
| Total Changed Bytes | 191 |
| Change Regions | 28 |

Canonical machine-readable region table:
- [`widescreen-diff-regions-28.tsv`](widescreen-diff-regions-28.tsv)
- Contains all 28 regions with file offsets, VAs, before/after bytes, owner attribution (`owner_fn`), evidence pointers (`evidence_refs`), and current behavior classification.
- Unresolved subset tracker: `widescreen-diff-unresolved.md` (archived research record, not published) (bounded unknown queue; currently empty).

## Patching Technique

The widescreen patch uses a classic **code cave** technique:

1. **Hook Points**: Original instructions are replaced with 5-byte JMP instructions
2. **Code Caves**: New code is injected into unused `.text` padding areas — `0xCC` (INT3) inter-function padding (Regions 12–17, 61 changed bytes) and `0x00` `.text` section-tail zero padding past `VirtualSize` `0x1D6F9D` up to `SizeOfRawData` `0x1D7000` (Regions 18–28, 87 changed bytes)
3. **Trampolines**: After executing new code, jumps back to continue original flow
4. **Data Storage**: New float constants for aspect ratio calculations stored in data section

## Patch Regions

### Region 1: 0x0001B087 (3 bytes)
- **Heading address**: file offset. **VA**: 0x0041B087 (`CCamera__GetAspectRatio`, `0x0041b070+0x17`)
- **Change**: `C4 8B 5D` → `F0 4F 9D`
- **Purpose**: Data reference update (retargets `0x005D8BC4` `0.75f` load to widescreen `height / width` global `0x009D4FF0`)

### Region 2: 0x000506CE (5 bytes) - MAIN HOOK
- **Heading address**: file offset. **VA**: 0x004506CE (`CFEPBEConfig__Render`, `0x004505b0+0x11e`, inlined `PushProjection`)
- **Original**: `68 00 00 40 3F` (PUSH 0x3F400000 = 0.75f)
- **Patched**: `E9 5F 78 18 00` (JMP 0x005D7F32)
- **Purpose**: Replaces immediate `0.75f` projection-aspect push with jump to code cave pushing `[0x009D4FF0]`
- **Note**: 0.75f is 3:4 aspect ratio (`height / width` for 4:3)

### Region 3: 0x00129696 (1 byte)
- **Heading address**: file offset. **VA**: 0x00529696 (`CD3DApplication__BuildDeviceList`, `0x00529350+0x346`)
- **Change**: `CC` → `00`
- **Purpose**: Neutralizes the non-4:3 reject gate in `BuildDeviceList` (functional behavior patch; `0xCC` here is the low byte of the `jne rel32` displacement in `BuildDeviceList`, not INT3 padding; see [retail-specimen-baseline.md](../pc/retail-specimen-baseline.md)).

### Region 4: 0x0012B156 (6 bytes)
- **Heading address**: file offset. **VA**: 0x0052B156 (`CD3DApplication__Initialize3DEnvironment`, `0x0052af00+0x256`, inlined `UpdateScreenShape`)
- **Original**: `D9 05 F0 4A 5E 00` (FLD dword ptr [0x005E4AF0], `4.0f / 3.0f`)
- **Patched**: `E9 07 CD 0A 00 90` (JMP 0x005D7E62 + NOP)
- **Purpose**: Replaces the hardcoded 4:3 `aspect` load with a cave computing `BackBufferWidth / BackBufferHeight`

### Region 5: 0x0012B200 (5 bytes)
- **Heading address**: file offset. **VA**: 0x0052B200 (`CD3DApplication__Initialize3DEnvironment`, `0x0052af00+0x300`)
- **Original**: `E8 3B 65 F1 FF` (CALL `CDebugLog__AddMessage` `0x00441740`)
- **Patched**: `E9 98 CD 0A 00` (JMP 0x005D7F9D)
- **Purpose**: Jumps to cave `0x005D7F9D` to populate `0x009D4FF0`/`0x009D4FF4`/`0x009D4FF8` from `m_d3dpp`, then replays the displaced call

### Regions 6-7: Data Reference Updates
- **VA**: `0x0052B983` (`CD3DApplication__ToggleFullscreen`, `0x0052b840+0x143`, inlined `UpdateScreenShape`), `0x0052C790` (`CD3DApplication__UpdateScreenShape`, `0x0052c780+0x10`)
- **Change**: `F0 4A 5E` → `F8 4F 9D`
- **Purpose**: Retargets `4.0f / 3.0f` (`0x005E4AF0`) loads to the runtime `BackBufferWidth / BackBufferHeight` global (`0x009D4FF8`)

### Regions 8-11: FPU Instruction Hooks
- **Region 8 (virtual address 0x0053E32F, `CDXEngine__Render`, `0x0053e2e0+0x4f`)**: replaces `mov edx,[ecx]; call [edx+0x10]` (`CCamera::GetZoom`) with `jmp 0x005D7FD1`.
  - Cave `0x005D7FD1` replays the original vcall, applies `fmul [0x009D4FF4]`, then jumps back to `0x0053E334`.
- **Region 9 (virtual address 0x0053F3B7, `CDXFMV__Play`, `0x0053f190+0x227`)**: replaces `fld [0x00888A40]` (`LT.mScreenShapeScale`) with `jmp 0x005A3955`.
  - Cave `0x005A3955` executes `fld [0x005DB398]; fdiv [0x009D4FF8]`, then jumps back to `0x0053F3BD`.
- **Region 10 (virtual address 0x00541B59, `CDXFrontEndVideo__Render`, `0x00541790+0x3c9`)**: replaces `fld [esp+0xC4]` start with `jmp 0x005D7FE1`.
  - Cave `0x005D7FE1` computes an adjusted value with ratio globals and rejoins via `0x005D7DB5 -> 0x005D7DE6 -> 0x00541B60`.
- **Region 11 (virtual address 0x00541B5E, `CDXFrontEndVideo__Render`, `0x00541790+0x3ce`)**: companion NOP packing for region 10 trampoline (`0x90 0x90`).

### Region 12: Code Cave Block (0x001A3955 - 0x001A3965)
- **Heading address**: file offset. **VA**: 0x005A3955 - 0x005A3965
- **Size**: 17 bytes
- **Location**: Former INT3 padding block used as FPU cave bridge for widescreen path

### Regions 13-28: Code Cave Cluster (0x001D7DB5 - 0x001D7FFD)
- **Heading addresses**: file offsets. **VA**: 0x005D7DB5 - 0x005D7FFD
- **Size**: 131 changed bytes spread across a 585-byte span (`0x005D7DB5`–`0x005D7FFD` inclusive): 44 bytes in Regions 13–17 (`0x005D7DB5`–`0x005D7F3C`) overwriting `0xCC` INT3 padding, and 87 bytes in Regions 18–28 (`0x005D7F9D`–`0x005D7FFD`) overwriting `0x00` `.text` section-tail zero padding past `.text` `VirtualSize` `0x1D6F9D` up to `SizeOfRawData` `0x1D7000` (bytes that remain `0x00` in the new code do not appear as diff regions)
- **Location**: Inter-function `0xCC` padding and `.text` section-tail `0x00` zero padding
- **Contains**:
  - Aspect ratio calculation routines
  - Width/height ratio computation
  - FOV (field of view) adjustments
  - Jump-back trampolines

## Key Addresses

### Original Aspect Ratio Constant
- **Address**: `0x005E4AF0` (file offset `0x1E4AF0`) — `4.0f / 3.0f` (`~1.3333f`, default 4:3 width/height in `CD3DApplication__UpdateScreenShape` and its inlined sites; retargeted to `0x009D4FF8` in Regions 6–7)
- **Inverted aspect constant**: `0x005D8BC4` (file offset `0x1D8BC4`) — `0.75f` (`3:4` height/width in `CCamera__GetAspectRatio`, retargeted to `0x009D4FF0` in Region 1)

### New Aspect Ratio Storage
- **Address**: `0x009D4FF0` (`height / width`), `0x009D4FF4` (`0.75 / (height / width)`), `0x009D4FF8` (`width / height`)
- **Purpose**: Runtime-calculated aspect ratios for widescreen
- **Note**: These addresses are in .bss/uninitialized data section

### Config String
- **Address**: 0x0064BE10
- **Value**: `"ALLOW_WIDESCREEN_MODES"`
- **Purpose**: Config file option to enable widescreen resolutions

## Code Cave Disassembly (Partial)

The hook at `0x004506CE` (in `CFEPBEConfig__Render`) jumps to a cave at `0x005D7F32` that pushes the
calculated `height / width` aspect stored at `0x009D4FF0` and jumps back to `0x004506D3`. A second
cave at `0x005D7F9D` (entered from `CD3DApplication__Initialize3DEnvironment` at `0x0052B200`, where
`m_d3dpp` starts at `CD3DApplication+0x32E58`, making `[EBP+0x32E58]` `BackBufferWidth` and
`[EBP+0x32E5C]` `BackBufferHeight`) computes `height / width` (`0.75` for 4:3, `0.5625` for 16:9) via
`fild [ebp+0x32e5c]; fidiv [ebp+0x32e58]`, stores that result at `0x009D4FF0`, divides the `0.75f`
reference constant at `0x005D8BC4` by it (`0.75 / (height / width)`) and stores that at `0x009D4FF4`,
then divides by `0x005D8BC4` again to store `width / height` at `0x009D4FF8`, followed by the displaced
call and return jump. (Region 16 at `0x005D7E62`, entered from `0x0052B156`, separately computes
`BackBufferWidth / BackBufferHeight` via `fild [ebp+0x32e58]; fidiv [ebp+0x32e5c]`.)

## Windowed Mode Analysis

### Guard Flag Location

> **Corrected 2026-07-28.** This subsection previously read:
>
> > - **Address**: `0x00662f3e` (VA 0x00662F3E, file offset 0x262F3E)
> > - **Historical baseline reports**: 0x00 (disabled in some unpatched binaries)
> > - **Value in current repo `game/BEA.exe`**: 0x01
> > - **Value in current repo `BEA_Widescreen.exe`**: 0x01
>
> Every one of those byte values is a **misread**. VA `0x00662F3E` is RVA
> `0x262F3E`, which lies past `.data`'s raw extent (`0x222000`–`0x261000`) — it
> is **BSS, zero at image load, with no file byte**. File offset `0x262F3E`
> belongs to `.rsrc` (raw `0x261000`–`0x264000`), so a hex editor at that offset
> reads and writes a **resource** byte. Measured on
> `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256
> `74154bfa…`, 2,506,752 bytes: [`tools/pe_read_va.py`](https://github.com/dlprentice/Onslaught-Career-Editor/blob/51129bab45489e5e45ee1c047cbcd8072bf4cc50/tools/pe_read_va.py) (in Onslaught-Career-Editor at pinned commit `51129bab`; removed from `main`) refuses the VA, and an archived private record, whose scan tool is not in
> the public Toolkit repository, finds two absolute reads (`0x00424150`, `0x004714f0`)
> and **zero** absolute writes. The guard is `CCLIParams` member `this+0x186`
> (`0x00662DB8 + 0x186`), written only by `mov byte ptr [ebx+0x186], 1` at
> `0x00423c7d` on the `-testeur` path. Full derivation in
> [../display/windowed-mode-analysis.md](../display/windowed-mode-analysis.md).

- **Address**: `0x00662f3e` (VA `0x00662F3E`, RVA `0x262F3E`) — **BSS; there is
  no corresponding file offset.** It is `CCLIParams+0x186`.
- **Value at image load in the pristine specimen**: `0x00`.
- **Set to `0x01` at runtime** by `-testeur`, and only when `-testeur` precedes
  `-forcewindowed` in the same argument sweep (`jl 0x423c6b` at `0x0042418d`
  makes the comparisons one pass per token).
- **`BEA_Widescreen.exe`**: UNKNOWN and not re-measurable here — the byte
  previously reported for it was a `.rsrc` byte. Nothing in this document now
  depends on it. Parsing that file's section table would settle what, if
  anything, it changed.

### CLIParams Check (from decompilation)
*Decompiler listing omitted.*

The check at file offset 0x24150:
It loads the guard byte `[0x662F3E]` into `AL`, tests it, and skips the
`-forcewindowed` handling when it is zero (`MOV AL,[0x00662f3e]; TEST AL,AL; JE +0x15`
at `0x00424150`).

When the flag is `0x00`, the JZ (jump if zero) is taken and `-forcewindowed` is not processed. *(Corrected 2026-07-28. The sentence that followed here previously read: "In current repo binaries (`0x01`), that guard no longer blocks CLI parsing." That is false — the guard is zero at load in the pristine specimen, the only build measured here, so on the inspected route it blocks `-forcewindowed` handling until `-testeur` opens it.)*

### ~~Guard-Byte Normalization for Variants Where 0x262F3E == 0x00~~ — WITHDRAWN 2026-07-28

> **Withdrawn 2026-07-28.** The recipe that stood here is withdrawn, because its first step addressed a byte in `.rsrc` rather than the guard; the parts that survive are listed below.

Canonical operational guidance is maintained in [../display/windowed-mode-analysis.md](../display/windowed-mode-analysis.md) to avoid drift.

What survives of the old summary:
- The **branch tweak at file offset `0x24157`** (VA `0x00424157`, `74 15`) is a
  real `.text` byte. It is reported in the earlier summary to bypass the guard gate;
  that is INFERRED from the disassembly above and was not re-verified by this
  correction pass. It does not by itself guarantee forced windowed behavior in every
  environment.
- **Wrapper fallback** (`DxWnd` / `dgVoodoo2`) can still be needed on some setups.
- The unpatched route is **`-testeur -forcewindowed`**, in that order.

## Technical Notes

1. **Same file size**: Patch reuses existing padding, no section expansion needed
2. **Code caves**: Uses both `0xCC` (INT3) inter-function padding (Region 12 and Regions 13–17) and `0x00` `.text` section-tail zero padding past `VirtualSize` `0x1D6F9D` (Regions 18–28, 87 of the 131 changed bytes in the tail cluster)
3. **FPU heavy**: Aspect ratio math uses x87 FPU instructions (D8-DF opcodes)
4. **Config integration**: Reads `ALLOW_WIDESCREEN_MODES` from game config
5. **Runtime calculation**: Aspect ratio computed from actual screen dimensions

## Related Files

- [CLI parameter parsing](../command-line/CLIParams__ParseCommandLine.md) - Command-line parameter handling
- [../pc/executable-analysis.md](../pc/executable-analysis.md) - PE structure details
- [Cheats](../../mechanics/cheats/README.md) - cheat rules and god mode (other hidden features)

---

*Analysis performed December 2025; updated with 28-region canonical attribution and behavior clarifications on 2026-03-01.*
*Binary diff via Python; disassembly of both executables.*
