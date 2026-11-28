# DXPatchManager.cpp

Status: active — historical subsystem notes with scoped corrections below
Last updated: 2026-11-28 (corrected CDXPatchManager 0xD4 layout, CLandscapeIB[48] index buffers and strip-index deserialization, exact onslaught-decomp function sizes, 0x005e5114 CLandscapeVB vtable bounds, and decomp function names; earlier: 2026-11-06 loader receiver and function names follow the decompilation; reconstructed code and research-campaign records removed)
Summary: retained patch-manager analysis; the Engine shutdown receiver is re-derived from pristine bytes, while other historical claims remain to audit.
Source File: retail `DXPatchManager.cpp` label (implementation absent from pinned source); caller `references/Onslaught/DXEngine.cpp`
Specimen: pristine `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

> DirectX terrain patch manager for LOD (Level of Detail) rendering
> Debug source path string for `DXPatchManager.cpp`: `0x0065211c`

## Engine receiver correction — September 26

In pristine `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256
`74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`,
`CDXEngine::ShutDown` sets ECX to the global `0x009c64d8` at `0x0053d462`,
then calls `0x005506e0` at `0x0053d467`. Earlier notes described that receiver
as Engine fields, which was wrong. The caller is the `ShutDown` method (capital D)
in slot 3, not the base `Shutdown` method in slot 0; see the
interface correction (archived research record, not published).
This verifies the call and receiver, not every historical assertion about the
callee's body, object lifetime or complete subsystem behavior.

## Device lifecycle identity — September 27

`0x0048f320` is `CLandscapeVB__InitDeviceObjects`, formerly `CDXPatch__RestoreAndRebuildIfDirty` and then
`CLandscapeVB__RestoreAndRebuildIfDirty`. Fresh complete-body and caller/RTTI
checks place it in the initialization interface, not the restoration phase.
The [platform note](../source/core/platform-system.md#retail-device-lifecycle--september-27-correction)
records the source/retail list and ordering differences. Its body calls
`0x00500120`, now `CVBuffer__InitDeviceObjects`; it retains that return while
conditionally invoking `0x0048f210` based on receiver member `+0x40`.
No full terrain/resource algorithm or historical field-name claim is certified.

## Name corrections — 2026-07-28

Superseded in place against the 2026-07-27 function-name table. The evidence
grade, and the limits of what a corrected name does and does not establish, are
stated once at the area index (in the decompilation notes, not yet published).
Old cell text is quoted below rather than deleted, so a reader who remembers the
withdrawn label can tell it was corrected and not lost.

| Address | Superseded label | Current name | Correction |
| --- | --- | --- | --- |
| `0x0048f320` | `CDXPatch__RestoreAndRebuildIfDirty` | `CLandscapeVB__InitDeviceObjects` | class corrected historically; lifecycle method rederived September 27 |
| `0x0048f620` | `CDXEngine__RenderPostMissionOverlayAndMenu` | `CLevelBriefingLog__Render` | class prefix and suffix both moved |
| `0x00550380` | `CDXPatch__Constructor` | `CLandscapeVB__ctor` | class prefix and suffix both moved |

Where a row's **suffix** moved rather than only its class prefix, the behavioural
text beside it in this note was written for the old name. This sweep corrected
names against the export and re-derived no behaviour, so read any such gloss as
unverified against the new name until it is re-measured.

---

## Overview

DXPatchManager manages terrain patches for the landscape LOD system. It allocates three `CDXPatchList` pools of `CLandscapeVB` vertex-buffer patches at different detail levels (near/medium/far), 48 `CLandscapeIB` index buffers (3 LOD levels × 16 edge-stitching masks), and the level's deserialized precomputed triangle-strip index table (`mOffsets[49]` and `mData`).

The system uses three patch pools, each with its own **grid step** (the number of height cells along one side of a patch; a patch holds `(grid step + 1)^2` vertices):
- Pool 1: 800 patches, grid step 2 (low detail)
- Pool 2: 300 patches, grid step 4 (medium detail)
- Pool 3: 90 patches, grid step 8 (high detail)

Each patch contains vertex buffer data for terrain geometry rendering.

## Classes

### CDXPatchManager
Main manager class (`0xD4` / 212 bytes; global `PATCHMANAGER` at `0x009c64d8`) that owns the three `CDXPatchList` patch pools, the 48 `CLandscapeIB` index buffers, and the level's precomputed triangle-strip index table. Earlier notes mistook the `0x1C`-byte `new CDXPatchList[3]` allocation (`3 * 8 + 4`) for `CDXPatchManager`'s struct size and misidentified `mIBs` (`CLandscapeIB[48]`) as `CLandscapeTexture[48]`.

**Layout (`onslaught-decomp` `src/landscape.h:94-115`, `0xD4` bytes):**

| Offset | Field |
| --- | --- |
| `+0x00` | `CDXPatchList *mLists` (pointer to `new CDXPatchList[3]`, `0x1C` bytes including 4-byte count header) |
| `+0x04` | `CLandscapeIB *mIBs` (pointer to `new CLandscapeIB[48]`, `0x9C4` bytes including 4-byte count header; 3 LOD levels × 16 edge-stitching masks) |
| `+0x08` | `BOOL mLoaded` (set to `TRUE` by `DeserializeAll`) |
| `+0x0C` | `UWORD *mData` (precomputed 16-bit triangle-strip indices read by `DeserializeAll`) |
| `+0x10..+0xCC` | `SINT mOffsets[0..47]` (start offset into `mData` for each `[level * 16 + edges]` strip set) |
| `+0xD0` | `SINT mOffsets[48]` (total `UWORD` count in `mData`) |

### CDXPatch
Individual terrain patch with vertex buffer data. The decompilation names this 0x50-byte object `CLandscapeVB` (see the name corrections above); this note keeps the older `CDXPatch` heading.

**Layout (inferred), 0x50 bytes, derived from `CVBuffer`:**

| Offset | Field |
| --- | --- |
| `+0x00` | vtable, `0x005e5114` |
| `+0x2C` | grid origin X used by the rebuild |
| `+0x30` | grid origin Z used by the rebuild |
| `+0x34` | height-sample step |
| `+0x38` | vertex count, `(grid_step+1)^2` |
| `+0x3C` | allocation slot, 16-bit (`-1` = free) |
| `+0x40` | rebuild dirty/ready flag |
| `+0x44` | grid size/source step (2, 4 or 8) |
| `+0x4C` | copy of the tile record's metadata |

The loader described under Function Details fills its table and count on the manager, not on this object (the decompilation names it `CDXPatchManager__DeserializeAll`).

### CDXPatchPool (helper struct)
Pool of patches at a specific detail level. The decompilation names this helper `CDXPatchList`; this note keeps the older heading.

**Layout (inferred):** `+0x00` the patch array, `+0x04` the pool capacity.

## Functions (13 documented rows)

Sizes below are exact byte lengths from `onslaught-decomp` (`config/functions.tsv`).

| Address | Name | Size | Notes |
|---------|------|------|-------|
| 0x0048f1e0 | CLandscapeVB__Create | 0x2f | Creates a grid vertex buffer from one `grid_step` argument (47 bytes) |
| 0x0048f210 | CLandscapeVB__Rebuild | 0xd7 | Rebuilds height-sampled grid vertices (215 bytes) |
| 0x0048f2f0 | CLandscapeVB__SetOrigin | 0x24 | Sets patch grid origin/step/complexity fields and rebuilds vertices from `CDXLandscape__CalcLODs` callsite `0x00546fe6` (36 bytes) |
| 0x0048f320 | CLandscapeVB__InitDeviceObjects | 0x1e | September 27: DeviceObject initialization interface; earlier field/rebuild semantics remain separately bounded (30 bytes) |
| 0x00550380 | CLandscapeVB__ctor | 0x12 | Sets vtable to 0x005e5114 (18 bytes) |
| 0x005503a0 | CLandscapeVB__dtor | 0x05 | Five-byte thunk tail-jumping to `CVBuffer__dtor` (`0x004fff80`); earlier notes called it `CDXPatch_T3_005503a0` / `CDXPatch__Destructor_thunk`. |
| 0x005503b0 | CDXPatchList__dtor | 0x17 | Releases patch pool via vtable call (23 bytes) |
| 0x005503d0 | CDXPatchList__Reset | 0x21 | Resets all slot indices to -1 (0xFFFF) (33 bytes) |
| 0x00550400 | CDXPatchList__Allocate | 0x2b | Finds free slot, returns patch pointer (43 bytes) |
| 0x00550430 | CDXPatchManager__Init | 0x24c | Main initialization, creates 3 `CDXPatchList` pools and 48 `CLandscapeIB` index buffers (588 bytes) |
| 0x005506e0 | CDXPatchManager__Shutdown | 0x46 | Frees the `mLists` patch pools and `mIBs` index buffers (70 bytes) |
| 0x00550730 | CDXPatchManager__FreeData | 0x1e | Frees strip-index data buffer `mData` at +0x0C (30 bytes) |
| 0x00550750 | CDXPatchManager__DeserializeAll | 0x9a | Loads `mOffsets[49]` and 16-bit triangle-strip indices into `mData` from resource file (154 bytes) |

## Function Details

### CDXPatchManager__Init (0x00550430)

**Interface:** a member taking the three pool counts (`RET 0xc`).

**Called from:** DXEngine initialization (0x0053d5f0) with parameters (800, 300, 90)

**Purpose:** Initializes the patch manager with three pools of terrain vertex-buffer patches at different grid steps and 48 edge-stitched index buffers.

**Key Operations:**
1. Allocates the 3-entry `CDXPatchList` array (`new CDXPatchList[3]`, `0x1C` bytes = `3 * 8 + 4` count header) and stores it in `mLists` (`+0x00`)
2. Initializes patch pool 1 (`mLists[0]`) with `pool1Count` patches, grid step 2
3. Initializes patch pool 2 (`mLists[1]`) with `pool2Count` patches, grid step 4
4. Initializes patch pool 3 (`mLists[2]`) with `pool3Count` patches, grid step 8
5. Allocates 48 `CLandscapeIB` index-buffer objects (`0x9C4` bytes total: 48 entries of `0x34` bytes plus a 4-byte count header) and stores them in `mIBs` (`+0x04`)
6. Calls `CLandscapeIB__Init` (`0x0048e360`) for 3 LOD levels × 16 edge-stitching masks

**Memory allocations:**
- Patch-list array (`mLists`): `3 * 8 + 4 = 28 bytes` (`0x1C`)
- Pool 1: `800 * 0x50 + 4 = 64,004 bytes`
- Pool 2: `300 * 0x50 + 4 = 24,004 bytes`
- Pool 3: `90 * 0x50 + 4 = 7,204 bytes`
- Index buffers (`mIBs`): `48 * 0x34 + 4 = 2,500 bytes` (`0x9C4`)

### CDXPatchManager__DeserializeAll (0x00550750)

**Interface:** a `CDXPatchManager` member taking the chunk reader.

**Called from:** CResourceAccumulator__ReadResources (0x004d7200)

**Purpose:** Loads precomputed triangle-strip index offsets and 16-bit index data from a resource file during level loading.

**Key Operations:**
1. Reads 3 LOD levels × 16 edge-stitching masks (48 `SINT` strip start offsets) into `mOffsets[0..47]` (`+0x10..+0xCC`)
2. Reads the total 16-bit index count (`SINT`) into `mOffsets[48]` (`+0xD0`)
3. Allocates the 16-bit index array `mData` (`count * 2` bytes, stored at `+0x0C`)
4. Reads `count` 16-bit precomputed triangle-strip indices from the chunk reader into `mData`
5. Sets `mLoaded = TRUE` at offset `+0x08`

### CDXPatchList__Allocate (0x00550400)

**Interface:** a member on the patch pool taking a 16-bit slot id (`RET 0x4`); returns the patch.

**Purpose:** Finds a free patch slot and marks it as allocated.

**Returns:** Pointer to allocated patch, or NULL if pool is full.

**Algorithm:** scans the pool for the first patch whose slot (`+0x3c`) is `-1`, stores the slot id there
and returns that patch; returns null when the pool is exhausted.

### CDXPatchList__Reset (0x005503d0)

**Interface:** takes the patch pool in ECX.

**Purpose:** Marks all patches in pool as free by setting slot index to -1.

**Used for:** Level unload/reload, freeing all terrain patches.

## Vtables

### CLandscapeVB (formerly CDXPatch) vtable at 0x005e5114

Per `onslaught-decomp` (`config/classes.tsv`), `CLandscapeVB` at `0x005e5114` has exactly 5 slots (`+0x00`..`+0x10`):

```
+0x00: 0x00550320  (CLandscapeVB__vector_deleting_dtor, 88 bytes)
+0x04: 0x0048f320  (CLandscapeVB__InitDeviceObjects)
+0x08: 0x00500250  (CVBuffer__RestoreDeviceObjects)
+0x0C: 0x00500280  (CVBuffer__InvalidateDeviceObjects)
+0x10: 0x005002b0  (CVBuffer__DeleteDeviceObjects)
```

Earlier notes overran this table by five dwords: `+0x14` (`0x005e5128`, value `0x00619c40`) is `CShadows`'s RTTI Complete Object Locator, and `+0x18..+0x24` (`0x005e512c..0x005e5138`) are the first four slots of `CShadows`'s separate 5-slot vtable (`0x00551fb0` `CShadows__scalar_deleting_dtor`, `0x00405930` shared stub `CThing__GetRenderSelected`, `0x00552410` `CShadows__RestoreDeviceObjects`, `0x00552470` `CShadows__InvalidateDeviceObjects`).

## Related Classes

- **CVBuffer** - Base class for DirectX vertex buffers (`vbuffer.cpp`)
- **CLandscapeIB** - Landscape triangle-strip index buffer derived from `CIBuffer` (`landscapeib.h`, vtable `0x005dc1d8`, `0x34` bytes; `CLandscapeIB__Init` at `0x0048e360`, `CLandscapeIB__vector_deleting_dtor` at `0x00550680`)
- **CResourceAccumulator** - Resource file loader (`ResourceAccumulator.cpp`)

## Constants

| Value | Meaning |
|-------|---------|
| 0x50 | `CLandscapeVB` (`CDXPatch`) structure size (80 bytes) |
| 0x34 | `CLandscapeIB` structure size (52 bytes; earlier notes misidentified these 48 entries as `CLandscapeTexture`) |
| 0xD4 | `CDXPatchManager` structure size (212 bytes: `mLists`, `mIBs`, `mLoaded`, `mData`, `mOffsets[49]`) |
| 0x1C | `new CDXPatchList[3]` allocation size (`3 * 8 + 4` count header; earlier notes mistook this for `CDXPatchManager`'s struct size) |
| 0xFFFF | Free slot marker |
| 0x30 | Number of `CLandscapeIB` index buffers (48 = 3 LOD levels × 16 edge-stitching masks) |
| 0x10 | Edge-stitching masks per LOD level (16) |

## LOD System

The patch manager implements a terrain LOD system:

| Grid step | Patch Count | Vertex Grid | Use Case |
|-----------|-------------|-------------|----------|
| 2 | 800 | 3x3 | Distant terrain |
| 4 | 300 | 5x5 | Medium distance |
| 8 | 90 | 9x9 | Near terrain |

Vertex count per patch: `(grid step + 1)^2`
- Grid step 2: 9 vertices
- Grid step 4: 25 vertices
- Grid step 8: 81 vertices

## Xrefs to Debug Path (0x0065211c)

| Address | Function | Line# | Context |
|---------|----------|-------|---------|
| 0x0055044d | CDXPatchManager__Init | 0x54 | `new CDXPatchList[3]` allocation (`CDXMemoryManager__Alloc`) |
| 0x00550479 | CDXPatchManager__Init | 0x11 | Patch pool allocation (`mLists[0]`) |
| 0x005504f4 | CDXPatchManager__Init | 0x11 | Patch pool allocation (`mLists[1]`) |
| 0x0055057d | CDXPatchManager__Init | 0x11 | Patch pool allocation (`mLists[2]`) |
| 0x005505f1 | CDXPatchManager__Init | 0x5b | `CLandscapeIB[48]` index-buffer array allocation (`mIBs`) |
| 0x005507b5 | CDXPatchManager__DeserializeAll | 0x94 | `UWORD[count]` strip-index data allocation (`mData`) |

## Notes

1. **Not in Stuart's source:** DXPatchManager.cpp is likely a PC port addition or DirectX-specific implementation not present in the original console source.

2. **Memory management:** Uses `CDXMemoryManager__Alloc` (`0x005490e0`) with allocation type 0x35 for all allocations.

3. **Exception handling:** Multiple Unwind@* functions in exception handler chain for cleanup on allocation failure.

4. **Relationship to DXLandscape:** Works closely with CDXLandscape for terrain rendering, providing the patch geometry that gets textured and rendered.

## Static evidence per function (2026-05)

| Address | Function | Static evidence |
| --- | --- | --- |
| `0x0048f1e0` | `CLandscapeVB__Create` | `RET 0x4`: one stack argument, the grid step. Stores it at `+0x44`, computes `(grid_step+1)^2` at `+0x38`, clears patch fields, writes slot marker `+0x3c = 0xffff`, and calls `CVBuffer__Create` with `0x14`-byte vertices and flags `0x102`. |
| `0x0048f210` | `CLandscapeVB__Rebuild` | Locks the buffer, walks a square grid from the X/Z origin at `+0x2c/+0x30` with step `+0x34`, samples height via `CHeightField__GetHeightSample` (`0x0047ea20`), writes `0x14`-byte vertex rows, unlocks, and marks `+0x40`. |
| `0x0048f2f0` | `CLandscapeVB__SetOrigin` | Earlier analysis called it `CDXLandscape__SetUpdateBoundsAndRebuildVB`. `RET 0x10`: four stack arguments after the receiver. `CDXLandscape__CalcLODs` (`0x00546b40`) calls it at `0x00546fe6` straight after `CDXPatchList__Allocate` returns a patch, passing two tile coordinates scaled by `8`, a grid step of `4 >> lod_slot` and the tile record's metadata from `[ESI+0x0b]`. The body stores them at `+0x2c`, `+0x30`, `+0x34` and `+0x4c`, then calls `CLandscapeVB__Rebuild`. |
| `0x0048f320` | `CLandscapeVB__InitDeviceObjects` | Slot 1 of vtable `0x005e5114`. Calls the `CVBuffer` initialiser, rebuilds when `+0x40` is nonzero, and returns the initialiser's result. |
| `0x00550380` | `CLandscapeVB__ctor` | The vector-constructor calls at `0x005504ab`, `0x0055052a` and `0x005505ad` use it for each `0x50`-byte pool entry. Calls `CVBuffer__ctor` (`0x004fff00`), installs vtable `0x005e5114` and returns the receiver. |
| `0x005503a0` | `CLandscapeVB__dtor` | The vector-destructor calls at `0x005504a6`, `0x00550525` and `0x005505a8` pass it beside the constructor (earlier notes called it `CDXPatch_T3_005503a0`). Five-byte tail-jump to `CVBuffer__dtor` (`0x004fff80`). |
| `0x005503b0` | `CDXPatchList__dtor` | Passed as a callback at `0x005506f0` over 8-byte pool entries; releases the array through vtable slot 0 with delete flag `3` and clears the pointer. |
| `0x005503d0` | `CDXPatchList__Reset` | `CDXLandscape__BuildLevelSpecifics` (`0x00545070`, callsite `0x00545392`) and `CDXLandscape__UpdateArea` (`0x005473b0`, callsite `0x005473d5`) pass a pool in ECX. Walks the entries with `0x50` stride writing `0xffff` at `+0x3c`. |
| `0x00550400` | `CDXPatchList__Allocate` | `CDXLandscape__CalcLODs` (`0x00546b40`) calls it at `0x00546fa6` with one stack slot id. |
| `0x00550430` | `CDXPatchManager__Init` | `CDXEngine__Init` calls it at `0x0053d6c3` with `800`, `300` and `90`. Allocates the `CDXPatchList[3]` table (`0x1C` bytes at `+0x00`) and three `0x50`-byte `CLandscapeVB` arrays, constructs the entries, creates grid vertex buffers for steps `2`, `4` and `8`, allocates 48 `CLandscapeIB` entries (`0x34` bytes each, `0x9C4` bytes at `+0x04`) and calls `CLandscapeIB__Init` (`0x0048e360`) for 3 LOD levels × 16 edge-stitching masks. |
| `0x005506e0` | `CDXPatchManager__Shutdown` | Destroys the `CDXPatchList[3]` array (`mLists`, `+0x00`) via `delete []` (`CDXPatchList__dtor`) and clears `mLists`, then destroys the `CLandscapeIB[48]` array (`mIBs`, `+0x04`) via `CLandscapeIB__vector_deleting_dtor` (`0x00550680`, 88 bytes) and clears `mIBs`. |
| `0x00550730` | `CDXPatchManager__FreeData` | Reached from `ExitCode` (`0x00512070`, callsite `0x005120cb`). Frees the `mData` pointer at `+0x0c` through `CDXMemoryManager__Free` when it is set, then clears it. |
| `0x00550750` | `CDXPatchManager__DeserializeAll` | `CResourceAccumulator__ReadResources` calls it at `0x004d7875`. Reads `3x16` `SINT` strip start offsets into `mOffsets[0..47]` (`+0x10..+0xCC`) and the total index count into `mOffsets[48]` (`+0xD0`) on the `0xD4`-byte `CDXPatchManager` receiver (resolving the earlier false contradiction when `0x1C` was mistaken for the manager's size), allocates `count * 2` bytes (`DXPatchManager.cpp` line `0x94`), reads `count` 16-bit triangle-strip indices into `mData` (`+0x0C`) and marks `mLoaded` (`+0x08`) true. |

`0x0048f180` is `CLandscapeTexture__Refresh` (54 bytes in `onslaught-decomp`; earlier notes called it `CLandscapeTexture__InvalidateTileMaskOrRefreshAll`).

In `onslaught-decomp`, vtable `0x005e5114` (`CLandscapeVB`, 5 slots) has slot 0 at `0x00550320` (`CLandscapeVB__vector_deleting_dtor`, 88 bytes), which calls `CLandscapeVB__dtor` (`0x005503a0`) at `0x0055035c`; the 48 index buffers at `mIBs` (`+0x04`) use `CLandscapeIB` (vtable `0x005dc1d8`, 5 slots; `CLandscapeIB__vector_deleting_dtor` at `0x00550680`, 88 bytes). Runtime terrain rendering and LOD behaviour remain unproven here.
