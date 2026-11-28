# DXPalletizer.cpp - Function Mappings

Status: active static function map
Last updated: 2026-11-28 (corrected BGRA input, palette assignment and collapse, GS swizzling and the landscape-cache caller; earlier: corrected CPalNode +0x04/+0x10 fields, SwizzleBlock page/block dimensions, and MAP.GetSun/GetAmbient globals at 0x006fbe44/0x006fbe54 per onslaught-decomp; aligned OID__AllocObject/OID__FreeObject to CDXMemoryManager__Alloc/CDXMemoryManager__Free; earlier: 2026-11-06 names and sizes taken from the naming authority; spelling made British; console-layout claims narrowed)
Summary: the nine-function octree colour quantiser that converts 32-bit BGRA textures to 8-bit palettised ones, its
node layout, nearest-colour rule and swizzle tables.
Specimen: `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

Evidence: MEASURED — retail function map and the published byte-matched reconstruction.

> Colour palette quantisation for 8-bit indexed textures. The functions are found from the
> `DXPalletizer.cpp` debug source path string at `0x00651d60`.

## Interfaces

Every function except the two swizzles is a member with the receiver in ECX; the swizzles are `__cdecl`.

| Address | Function | Arguments and result |
| --- | --- | --- |
| `0x0054e500` | `CPalNode__Insert` | four colour bytes (three channels and alpha or a fourth channel) and the bit depth; returns a node pointer |
| `0x0054e670` | `CPalNode__BuildPalette` | the output palette words |
| `0x0054e6e0` | `CPalNode__AssignIndices` | a pointer to the palette counter and the minimum pixel count; returns the number of pixels assigned as a `DWORD` |
| `0x0054e790` | `CPalNode__Collapse` | none |
| `0x0054e950` | `CPalNode__scalar_deleting_dtor` | a free-self flag byte; returns the node pointer |
| `0x0054e9d0` | `CDXPalletizer__Palletize` | 32-bit BGRA source, width, height, palette size, index and palette output pointers, then six `BOOL` flags in order: `alpha`, `allocate`, `swizzle`, `full_alpha`, `darken`, `swizzle_palette` |
| `0x0054ef70` | `CDXPalletizer__FindNearestColour` | four colour values; returns the palette index byte |
| `0x0054f090` | `CDXPalletizer__SwizzleBlock` | block width, block height, source block, destination block; returns an `int` |
| `0x0054f380` | `CDXPalletizer__SwizzleTexture` | width, height, source indices, destination; returns an `int` |

The argument types and layout are in the published [`src/DXPalletizer.h:9–75`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.h#L9-L75). A controlled texture-output comparison remains open.

## Overview

DXPalletizer builds a colour tree from 32-bit BGRA pixels and outputs 8-bit indices with an RGBA palette. See [`src/DXPalletizer.h:10–16`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.h#L10-L16), [`src/DXPalletizer.cpp:258–275`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.cpp#L258-L275), [`src/DXPalletizer.cpp:298`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.cpp#L298), [`src/DXPalletizer.cpp:314–331`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.cpp#L314-L331) and [`src/DXPalletizer.cpp:355–370`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.cpp#L355-L370).

The system uses:
- **Octree data structure** - 16-entry child nodes (2^4 for RGBA bit levels)
- **Colour frequency tracking** - Counts pixels per colour region
- **Manhattan distance** - For nearest-colour matching in palette lookup
- **PS2 GS swizzling** — reorders indexed pixels and the 256-entry colour lookup table (CLUT)

## Functions (9 total)

| Address | Name | Size (bytes) | Purpose |
|---------|------|------|---------|
| 0x0054e9d0 | CDXPalletizer__Palletize | 1,425 | Converts BGRA to indices and an RGBA palette |
| 0x0054e500 | CPalNode__Insert | 361 | Insert colour into octree, creating nodes as needed |
| 0x0054e6e0 | CPalNode__AssignIndices | 176 | Recursively assign palette indices to leaf nodes |
| 0x0054e790 | CPalNode__Collapse | 445 | Collapse octree nodes to reduce colours |
| 0x0054e670 | CPalNode__BuildPalette | 102 | Extract final palette from octree |
| 0x0054e950 | CPalNode__scalar_deleting_dtor | 116 | Recursively free octree node memory |
| 0x0054ef70 | CDXPalletizer__FindNearestColour | 274 | Find closest palette entry using Manhattan distance |
| 0x0054f380 | CDXPalletizer__SwizzleTexture | 575 | Swizzles the indexed texture into PS2 GS pages |
| 0x0054f090 | CDXPalletizer__SwizzleBlock | 742 | Swizzle one page/block (up to 128x64) in 16x16 sub-blocks, or 4-row strips when smaller than 16 |

---

## Function Details

### CDXPalletizer__Palletize (0x0054e9d0)

**Main quantisation entry point**

**Algorithm:**
1. Allocates octree root node (0x54 bytes)
2. Iterates all source pixels, inserting into octree
3. While pixels remain unassigned, assigns indices to eligible leaves using the current threshold
   `(left - mNumColours + colours - 1) / (colours - mNumColours)`. After each pass it subtracts the
   number of pixels assigned from `left`. If a pass assigns none and pixels remain, it collapses
   unassigned leaves and retries. See [`src/DXPalletizer.cpp:277–296`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.cpp#L277-L296).
4. Builds the palette from nodes with assigned indices, then maps each source pixel to its nearest entry.
5. Swizzles the indices when `swizzle` is set. With `darken`, it reserves half of the requested palette during
   quantisation and then fills that half with darkened colours.
6. Exports the palette with the PS2 GS CLUT block swizzle when the final palette has 256 entries and either
   `swizzle` or `swizzle_palette` is set. The twelfth parameter, `swizzle_palette`, can request this independently
   of index swizzling. See [`src/DXPalletizer.cpp:254–256`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.cpp#L254-L256) and [`src/DXPalletizer.cpp:325–370`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.cpp#L325-L370).

**Memory allocations:**
- Line 0xee (238): Octree root node - 0x54 bytes
- Line 0xf4 (244): Palette buffer - paletteSize * 4 bytes
- Line 0x136 (310): Index buffer - width * height bytes
- Line 0x147 (327): Temp index buffer - width * height bytes

---

### CPalNode__Insert (0x0054e500)

**Insert colour into octree**

Takes the colour bytes and the current bit depth, which starts at 7.

**Octree node layout (0x54 bytes):**

| Offset | Field |
| --- | --- |
| `0x00` | `CPalColour mColour` — colour bytes r, g, b, a (centre of the region) |
| `0x04` | `SINT mIndex` — assigned palette entry index (initialised to `-1` / `0xFFFFFFFF`) |
| `0x08` | `DWORD mCount` — pixel count in this region |
| `0x0C` | `BOOL mLeaf` — leaf flag (`TRUE` for a leaf) |
| `0x10` | `BOOL mAssigned` — set when the node gets an index or a collapse retains an assigned child |
| `0x14` | `CPalNode *mChildren[2][2][2][2]` — sixteen child node pointers (one per combination of the four channel bits) |

**Algorithm:**
- Walks down octree from MSB to LSB of each colour channel
- Creates child nodes as needed (16 children per level for 4-bit index)
- At depth 0 (leaf), stores exact colour and increments pixel count
- At higher depths, stores region center colour

---

### CPalNode__AssignIndices (0x0054e6e0)

**Assign palette indices to leaf nodes**

Takes a pointer to the running palette index counter and the minimum pixel count a leaf needs.

**Algorithm:**
- Recursively traverses octree
- Leaves whose count reaches the threshold get a palette index and have their count cleared
- Non-leaf nodes recurse into all 16 children
- Returns total pixels assigned

---

### CPalNode__Collapse (0x0054e790)

**Collapse octree to reduce palette size**

Takes no arguments.

**Algorithm:**
- Returns immediately if the node is assigned or already a leaf.
- If every existing child is a leaf, sets the parent's `mLeaf` and adds the children's pixel counts.
  It frees and clears only unassigned children. Each assigned child is retained and sets the parent's
  `mAssigned` flag.
- If any child is a branch, recurses into the children. See [`src/DXPalletizer.cpp:148–196`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.cpp#L148-L196).

---

### CPalNode__BuildPalette (0x0054e670)

**Extract palette from octree**

Takes the palette buffer.

**Algorithm:**
- Recursively walks octree
- For each node with assigned index (index >= 0):
  - Writes RGBA colour to `palette[mIndex]` (byte offset `mIndex * 4`)
- Iterates all 16 children recursively

---

### CPalNode__scalar_deleting_dtor (0x0054e950)

**Free octree node and children**

Takes a flag byte saying whether to free the node itself.

**Algorithm:**
- Recursively frees all 16 children
- If shouldFree & 1, frees self via `CDXMemoryManager__Free` (`0x00549220`)
- Returns node pointer

---

### CDXPalletizer__FindNearestColour (0x0054ef70)

**Find nearest palette entry**

Takes the four colour components and returns the index byte.

**Algorithm:**
- Uses **Manhattan distance** (sum of absolute differences)
- Distance = |r1-r2| + |g1-g2| + |b1-b2| + |a1-a2|
- Iterates palette entries from ECX pointer
- Palette count at offset 0x400 from palette base
- Returns index of closest match

---

### CDXPalletizer__SwizzleTexture (0x0054f380)

**Swizzle an indexed texture into PS2 GS pages**

Takes the width, the height, the source indexed pixels and the output buffer.

**Algorithm:**
- Validates dimensions are powers of 2 (up to 1024)
- Copies up to 128×64 source texels at a time into a 128×64 workspace and calls `CDXPalletizer::SwizzleBlock` on it.
- Copies the corresponding swizzled region to the destination. See [`src/DXPalletizer.cpp:499–568`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.cpp#L499-L568).

---

### CDXPalletizer__SwizzleBlock (0x0054f090)

**Swizzle individual texture block**

Takes the block width (up to 128), the block height (up to 64), the source block and the output block. Processes 16×16 sub-blocks when both dimensions are at least 16, or falls back to 4-row strips using the small-texture swizzle table when width or height is below 16.

The block swizzle uses `sBlock8` for destination block coordinates, `sBlockOrder` for source block order,
`sColumnSwizzle` within blocks and `sSmallSwizzle` for the four-row path. See [`src/DXPalletizer.cpp:406–492`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.cpp#L406-L492).

---

## Data References

| Address | Type | Purpose |
|---------|------|---------|
| 0x00651d60 | string | Debug source path of `DXPalletizer.cpp` |
| 0x00651760 | int[128] | `sSmallSwizzle`, four-row strip order |
| 0x00651960 | int[128] | `sColumnSwizzle`, column order inside 16×16 blocks |
| 0x00651c60 | int[32] | `sBlockOrder`, source-to-destination block indices |
| 0x00651ce0 | int[32] | `sBlock8`, PS2 PSMT8 block layout (4×8) |
| 0x006fbe44 | DWORD | `MAP.GetSun()` (`CHeightField.mHFP.Sun`; read when darkening the second half of the palette) |
| 0x006fbe54 | DWORD | `MAP.GetAmbient()` (`CHeightField.mHFP.Ambient`; read when darkening the second half of the palette) |

---

## Technical Notes

### Octree Colour Quantisation

The octree structure efficiently represents the colour space:
- 8 bits per channel = 8 levels of tree depth
- Each node can have up to 16 children (2^4 for RGBA)
- Leaf nodes represent actual colours used
- Branch nodes represent colour regions

### Swizzling for the PS2 GS

The swizzle functions reorder linear texels for PS2 GS indexed textures. The page layout uses the block and column tables listed under [Data References](#data-references). See [`src/DXPalletizer.cpp:22–59`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXPalletizer.cpp#L22-L59).

### Memory Allocation Pattern

All allocations go through `CDXMemoryManager__Alloc` (`0x005490e0`, previously called `OID__AllocObject` in earlier notes). It takes the size, a memory type, the debug source file and the debug line:
- type 0x5f: Octree nodes
- type 0x61: Pixel/palette buffers

---

## Call Graph

```
CDXPalletizer__Palletize
    |
    +-> CDXMemoryManager__Alloc (octree root)
    +-> CPalNode__Insert (for each pixel)
    |       +-> CDXMemoryManager__Alloc (child nodes)
    |
    +-> CPalNode__AssignIndices
    +-> CPalNode__Collapse
    |       +-> CPalNode__scalar_deleting_dtor
    |
    +-> CPalNode__BuildPalette
    +-> CDXPalletizer__FindNearestColour (for each pixel)
    +-> CDXPalletizer__SwizzleTexture (optional)
    |       +-> CDXPalletizer__SwizzleBlock
    +-> CPalNode__scalar_deleting_dtor (cleanup)
```

---

## Related Files

`CDXLandscape::BuildTextureCache` (`0x00547860`) is the sole retail caller. It builds the PS2 landscape
texture cache with 256 palette entries and index swizzling enabled. See [`src/DXLandscape.cpp:1610–1661`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/DXLandscape.cpp#L1610-L1661).

---

## Discovery Method

Found via xref search to debug path string at 0x00651d60:
- 5 xrefs from 2 functions
- 0x0054e500: 1 xref (CPalNode__Insert)
- 0x0054e9d0: 4 xrefs (CDXPalletizer__Palletize - multiple allocations)

Helper functions discovered by analyzing call targets within the main functions.

---

## Status

- [x] All 9 DXPalletizer functions are named and their interfaces recorded.
- [x] Static call graph, xref, debug-path, and table-address evidence is documented.
- [x] Swizzle table addresses are identified.
- [x] The published reconstruction contains the node layout and PS2 GS swizzle tables.
- [ ] A controlled texture-output comparison remains open.
