# Windowed Mode Analysis

Status: **partially superseded 2026-07-28**, parser scope corrected 2026-09-26 — the `0x00662f3e` guard-byte claim
and the hex-edit instruction built on it are **withdrawn as false**. The two-gate
model, the startup-flow patch record (no maintained tool applies it), and the wrapper workarounds stand
unchanged. See "Correction 2026-07-28" immediately below.
Last updated: 2026-11-28 (reconciled Key Addresses row for 0x00423c7d with the September 26 initializer-clear correction at 0x00423ad6; earlier: 2026-11-06 tool citations labelled, the command-line route first, copied source replaced by citations, withdrawn steps removed)
Verdict: `-forcewindowed` is real and reachable, but its parser gate
`0x00662f3e` is **BSS — zero at load**; on the inspected startup route,
the parser sets it for `-testeur` appearing **earlier on the same command line**. So `-forcewindowed` alone
does nothing on a stock invocation, and the byte cannot be normalised with a hex
editor because it has no file byte to edit. The measured route is the command-line order
`-testeur -forcewindowed` (Option 4); the startup-flow byte patch at file offset `0x12A644` has no current maintained tool.
Evidence: MEASURED — September 26 initializer/parser reinspection, plus the dated PE section table and reads over the pristine specimen on 2026-07-28 made with `tools/pe_read_va.py` (in Onslaught-Career-Editor at the commit the README gives for `tools/` paths) and with `tools/operand_scan.py` and `tools/disasm_va.py` (archived research records, not published); corroborated by the runtime run recorded in
`retail-capture-provenance-2026-07-25.md` (archived research record, not published).
Specimen: `BEA.exe.original.backup`, SHA-256
`74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`,
2,506,752 bytes (`<maintainer evidence>/safe-copy-bea-pristine/`, read-only). Image base
`0x00400000`. `BEA.exe` was not launched by this pass.

> Investigation of `-forcewindowed` parsing and startup-flow behavior across Steam baselines
> Written: December 2025

## Correction 2026-07-28 — the guard-byte claim was false, and its hex edit was harmful

**What this document previously said:** a hex-editor byte edit to the guard was proposed on the basis of a claim about the canonical copy; the edit is withdrawn and must not be applied.

**The claim was wrong. Measured on the pristine specimen named in the header:**

1. **`0x00662f3e` has no file byte at all.** VA `0x00662f3e` is RVA `0x262f3e`.
   `.data` has virtual extent RVA `0x222000`–`0x5d4614` but **raw** extent
   `0x222000`–`0x261000` (raw size `0x3f000`), and `0x262f3e` is `0x40f3e` into
   the section — past the raw size. It is **BSS: zero at image load, not `0x01`**.
   `tools/pe_read_va.py <specimen> 0x00662f3e --count 4` refuses the address with
   `ValueError: VA 0x00662f3e is in uninitialised part of .data`.

2. **File offset `0x262F3E` belongs to `.rsrc`,** whose raw extent is
   `0x261000`–`0x264000`. The `0x01` that earlier passes read there is a
   **resource byte**, which is exactly why the false claim looked confirmed.
   Following the old step 3 would have corrupted a resource and left the parser
   gate untouched. This is the same failure class the project has already
   recorded elsewhere: a `.data` VA whose naive file offset lands on unrelated
   content.

3. **The mechanism is the opposite of what was described.** The operand scan
   (`tools/operand_scan.py`, archived research record, not published) finds exactly **two** absolute references to `0x00662f3e` in the image, and
   **both are reads** — `0x00424150` and `0x004714f0`, each `mov al, byte ptr
   [0x662f3e]`. That scan found no absolute write. The setting writer is object-relative:

   From `0x00423c6b` it compares the current command-line token with the string
   `"-testeur"` at `0x00624618` through `stricmp` (`0x00568390`) and, on a
   match, stores 1 into `byte ptr [ebx+0x186]` (`0x00423c7d`).

   `ebx` is the `CCLIParams` `this` pointer (`mov ebx, ecx` at `0x00423bd4`;
   `mov ecx, 0x662db8` at `0x004239c0`), and `0x00662DB8 + 0x186 = 0x00662F3E`
   exactly. So the guard is a **member of the CLI-parameter object that
   `-testeur` sets at runtime**, not a shipped constant.

   September 26 reinspection also establishes the initializer's object-relative
   clear at `0x00423ad6`. Thus “the only writer” was too broad. The complete
   [parser contract](../command-line/CLIParams__ParseCommandLine.md)
   distinguishes the zeroing initializer, canonical receiver, ordered options
   and bounds of the writer search.

4. **Ordering matters, and it is structural.** `0x0042418d` is
   `jl 0x423c6b` — the token comparisons are one pass per argument, with the
   `-testeur` compare at the loop head and the guarded `-forcewindowed` compare
   at `0x00424150` in the same pass. The guard can therefore only be set by a
   `-testeur` that appears **before** `-forcewindowed` on the command line.

5. **Corroborated by running it, on a different day and by a different method.**
   `retail-capture-provenance-2026-07-25.md` (archived research record, not published)
   records that the pristine binary launched with `-testeur -forcewindowed`
   presents windowed at client 640x480 with the desktop untouched, and derives
   the same `ebx = 0x00662DB8` from the `[ebx+0x38]` store at `0x0042416b`
   (`0x00662DB8 + 0x38 = 0x00662DF0`).

**UNKNOWN, and what would settle it:** the "some historical baselines were
observed at `0x00`" report is unresolvable and is withdrawn as evidence rather
than restated. The address it names has no file byte in *any* PE built this way,
so the reports were almost certainly reading file offset `0x262F3E` — a `.rsrc`
byte that legitimately differs between builds. Settling it would need one of
those historical binaries hashed and its section table parsed; none is held here.

**What is unchanged:** the two-gate model, the `mForceWindowed` offset `0x38`,
the `d3dapp.cpp` source context, the DxWnd and dgVoodoo2 workarounds, and the
record of the startup-flow patch at `0x12A644` (with
`0x129696` as the resolution gate; no current tool applies it). None of those rest on the guard byte.

## Summary

| Finding | Details |
|---------|---------|
| CLI Parameter | `-forcewindowed` exists in binary |
| Guard Flag | `0x00662f3e` is **BSS — zero at load** in the pristine specimen (`74154bfa…`), and is set to `1` at runtime only by `-testeur` appearing earlier on the command line. *(Corrected 2026-07-28 — see above; previously read "Current canonical Steam hash (`74154bfa...`) has `0x00662f3e` = 0x01".)* |
| Flag Storage | `CLIParams.mForceWindowed` at offset 0x38 |
| Root Cause | Launch behavior depends on both CLI parse gating and startup fullscreen-flow gates |
| Copied-executable rows | The retired AppCore editor (Onslaught-Career-Editor [`4ac3c9ae`](https://github.com/dlprentice/Onslaught-Career-Editor/tree/4ac3c9ae32d97c1293858c49bf9cc485eb814f28), the last commit that has it) patched copied executables at `0x12A644` and `0x12BB97`. **Guard-byte normalization is not an alternative** — the guard has no file byte. *(Corrected 2026-07-28.)* |

## The Mystery

Users historically reported inconsistent `-forcewindowed` behavior across Steam binaries/setups. The parameter exists in code, but startup flow determines whether launch remains fullscreen.

**Root Cause (combined flow)**: `-forcewindowed` parsing and startup fullscreen toggles are separate gates. Even when parsing is reachable, startup flow can still force fullscreen without additional display-flow patches.

## Technical Analysis

### CLI Parsing (GUARD-GATED)

In `CCLIParams__GetParams` at `0x00423bc0`:

*Decompiler listing omitted.*

- The parser requires non-zero `0x00662f3e` to process `-forcewindowed`.
- *(Corrected 2026-07-28. This previously read: "In current canonical Steam hash
  (`74154bfa...`), this byte is already `0x01`." It is **zero at load** — the
  address is BSS. It reaches `1` only when `-testeur` is parsed first, via
  `mov byte ptr [ebx + 0x186], 1` at `0x00423c7d`. See "Correction 2026-07-28".)*
- *(Corrected 2026-07-28. This previously read: "Historical baseline reports with
  `0x00` explain why some users saw the parser path skipped." Withdrawn — the
  parser path is skipped for `-forcewindowed` alone on the inspected pristine
  startup route. The ordered `-testeur -forcewindowed` sequence enables it.
  This does not establish every binary variant. The historical `0x00`/`0x01` reports are
  UNKNOWN in origin and are no longer offered as an explanation.)*

### D3D Initialization (Startup Fullscreen Gate)

In `references/Onslaught/d3dapp.cpp:162-170`, the startup call to `ToggleFullscreen` is guarded by the `CLIPARAMS.mForceWindowed` check, and the guard is compiled only when `_DEBUG` and `OPTIMISED_DEBUG` are both undefined. In `DEV_VERSION` builds, the toggle also requires that the model-viewer and cutscene-editor flags are both clear.

If `mForceWindowed` is not set (or later startup flow forces fullscreen), this path falls through to fullscreen mode.

### Evidence

1. **String exists**: `"-forcewindowed"` at `0x006244a0`
2. **Guard-gated parser path**: `0x00662f3e` gates whether `-forcewindowed` is parsed
3. **Startup fullscreen flow**: startup code can still force fullscreen if display-flow patches are not applied
4. **Source-snapshot split context**: preserved source discussions reference `CD3DApplication`/`CEditorD3DApp` split behavior, so source parity is guidance while retail branch behavior is confirmed from BEA.exe evidence.
5. **Result**: launch behavior depends on both parser gate and startup flow

### Root Cause

Current evidence supports a two-gate model: parser gate (`0x00662f3e`) plus startup fullscreen flow. This explains inconsistent field reports and agreed with the Binary Patches implementation of the retired AppCore editor.

## Workarounds

### Option 0: Isolated copied-executable testing (historical)

The Windowed & Mods custom profile of the retired AppCore editor (Onslaught-Career-Editor [`4ac3c9ae`](https://github.com/dlprentice/Onslaught-Career-Editor/tree/4ac3c9ae32d97c1293858c49bf9cc485eb814f28), the last commit that has it) selected the resolution gate and
windowed-startup rows independently. It verified the supported specimen and
changed only the copied executable. No maintained tool offers this now.

### Option 1: DxWnd (Recommended)

DxWnd intercepts DirectX calls and forces windowed mode at the API level.

1. Download DxWnd from https://sourceforge.net/projects/dxwnd/
2. Add BEA.exe to DxWnd
3. Configure windowed mode settings
4. Launch game through DxWnd

### Option 2: dgVoodoo2

dgVoodoo2 is a DirectX wrapper that provides windowed mode support.

1. Download the current release from https://github.com/dege-diosg/dgVoodoo2/releases
2. Extract to game directory
3. Configure via dgVoodooCpl.exe
4. Enable windowed mode in settings

### Option 3: ~~Binary Patch (Guard-byte Normalization)~~ — WITHDRAWN 2026-07-28

**Do not do this.** A byte edit to file offset `0x262F3E` was proposed here and is withdrawn; it must not be applied, because that offset is inside `.rsrc`, not `.data`. Editing it changes a
**resource byte** and does nothing to the parser gate, which is BSS and has no
file byte at all.

The **2026-03 validation note** that stood here — "In current repo binaries, the
guard is already `0x01`" — was reading that same `.rsrc` byte and is withdrawn.

The half of that note which was correct still holds: the startup-flow patch set
(`0x12A644`, optional `0x12BB97`) is the set the retired AppCore editor applied to copied executables, and no current tool offers it. Option 4 is the route to use.

### Option 4: `-testeur -forcewindowed` on the command line (no patching)

MEASURED, on pristine: the shipped parser accepts `-forcewindowed` once
`-testeur` has already been seen in the same argument sweep, and the game then
presents windowed at client 640x480 with the desktop untouched — see
`retail-capture-provenance-2026-07-25.md` (archived research record, not published).
Order matters: `-testeur` must come **first**.

## Key Addresses

| Address | Purpose |
|---------|---------|
| 0x00423bc0 | `CCLIParams__GetParams` - CLI parsing |
| 0x00424150 | Guard flag check (`0x00662f3e`) |
| 0x00424168 | Set `mForceWindowed = 1` |
| 0x006244a0 | String `"-forcewindowed"` |
| 0x00662f3e | Guard flag — `CCLIParams` member `this+0x186`, **BSS, zero at load**; set to `1` at `0x00423c7d` only on the `-testeur` path. No file byte exists for it. *(Corrected 2026-07-28; previously read "current canonical Steam hash `74154bfa...` = 0x01; some historical baselines reported 0x00".)* |
| 0x00423c7d | `mov byte ptr [ebx + 0x186], 1` — sets the guard to `1` on `-testeur` (distinct from `CCLIParams__ctor`'s startup clear at `0x00423ad6`) |
| 0x00624618 | String `"-testeur"` |
| 0x00662db8 | The `CCLIParams` singleton; `+0x186` is the guard, `+0x38` is `mForceWindowed` |
| 0x005290a0 | D3D window/device creation (suspected) |

## Source Code Reference

- `references/Onslaught/CLIParams.h:28` declares `mForceWindowed` as a `BOOL` member of `CCLIParams`. This document uses offset 0x38 for it (see the Summary table).
- `references/Onslaught/d3dapp.cpp:167-168` makes the startup `ToggleFullscreen` call depend on `mForceWindowed`, as described under "D3D Initialization" above. Source parity is guidance; the retail branch is confirmed only by the BEA.exe evidence above.

## Conclusion

The `-forcewindowed` launch outcome is controlled by both parser gating (`0x00662f3e`) and startup fullscreen flow. *(Corrected 2026-07-28. The sentence that followed here previously read: "In current repo binaries, the guard byte is already `0x01`, but startup-flow patches remain the reliable path for consistent windowed startup." The guard byte is **zero at load in the pristine specimen** — it is BSS. Neither clause stands as written.)* The measured route to windowed startup is the command-line order `-testeur -forcewindowed`; the startup-flow patches are recorded but no maintained tool applies them, and the guard is opened at runtime by `-testeur`, not by the image.

**To enable windowed mode in current app workflow:**
1. **Command-line route (measured, no file changed):** launch with `-testeur -forcewindowed`, in that order (Option 4).
2. **Byte patches (no current tool):** the startup-flow patch `0x12A644`, with the resolution gate patch `0x129696` as desired, and the optional follow-up `0x12BB97` for setups where startup still flips to fullscreen, were applied to copied executables by the retired AppCore editor. No maintained tool applies them now, and a hand edit is not recommended. If one is made anyway, copy the executable outside the game folder, verify the pristine SHA-256 first, write only the bytes at the named offsets, re-hash the copy, and keep `BEA.exe.original.backup`.
3. **Wrapper fallback:** use wrapper/translation help only when system-specific behavior still bypasses the command-line route.

---

*Analysis performed December 2025*
*Static binary analysis of the retail executable*
