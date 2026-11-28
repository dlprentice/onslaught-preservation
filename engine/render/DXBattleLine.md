# DXBattleLine.cpp Function Mappings

Status: active static function map
Last updated: 2026-11-28 (cited the published render-method helpers; earlier: separated CBLTexture 0x158/vtable 0x005e4f64 from non-virtual CDXBattleLine 0x80 layout; corrected UpdateHeightmap circular mask, InitMipLevels A4R4G4B4 colours, UpdateVertexBuffer/SetupVertex colours parameter, Render mutually exclusive fallback methods, INFLUENCEMAP/GAME/RENDERINFO globals, CHeightField__Normal description, and decomp constructor names; earlier: 2026-11-06 names taken from the naming authority; render-method purposes, mip-level step and vtable rows corrected; specimen line added)
Summary: the HUD battle-line renderer: its non-virtual 0x80-byte controller, owned 0x158-byte CBLTexture,
terrain heightmap sampling, mesh triangulation, fallback render methods, dynamic overlay and player markers.
Specimen: `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

> Debug source path string for `DXBattleLine.cpp`: `0x00650324`.

## Names

Ten helpers this note uses were unnamed in earlier analysis and now carry names:
`CHeightField__Collide` (`0x0047eb80`), `CHeightField__Normal` (`0x0047ec60`), `PCLTShell__STS`
(`0x00513820`), `PCLTShell__SSS_NoCache` (`0x00513930`), `PCLTShell__D3D_SetTexture` (`0x00513a50`),
`PCLTShell__D3D_DrawIndexedPrimitive` (`0x00513c70`), `CRenderMethod__Try`
(`0x00527cc0`), `CRenderMethod__Validate` (`0x00527d20`),
`CDXSpriteRenderer__DrawSprite` (`0x00555be0`) and `CDXTexture__GetTexture` (`0x00558690`).

---

## Overview

`CDXBattleLine` is a non-virtual DirectX rendering class (`0x80` bytes, no vtable, no `CTexture` inheritance; owned by `CHud` at `+0x30`) that visualizes the "battle line" on the HUD — the tactical radar showing territory control and unit positions. It owns a separate `0x158`-byte `CBLTexture` (`mInfluenceTexture` at `+0x04`, derived from `CDXTexture` / `CTexture` / `DeviceObject`, vtable `0x005e4f64`) for the influence colour ramp, a 128×128 heightmap `CDXTexture` (`mHeightTexture` at `+0x08`), marker textures, triangulated mesh buffers, and a dynamic overlay vertex buffer.

`CDXBattleLine__BuildMesh` allocates and uses a separate 0x18-byte `CTriangulate` work object, so the
helper island at `0x004f7170..0x004f7940` belongs to `CTriangulate`, not to `CDXBattleLine`:
`CTriangulate__ctor` (`0x004f7170`), `CTriangulate__AddPoint` (`0x004f7460`),
`CTriangulate__SplitTriangle` (`0x004f74b0`),
`CTriangulate__CheckEdge` (`0x004f7660`), `CTriangulate__FindEdge`
(`0x004f78c0`) and `CTriangulate__Relax` (`0x004f7940`). Its context is
`CDXBattleLine__BuildMesh` (`0x0053a5e0`), `CDXBattleLine__RenderOverlay` (`0x0053b470`) and
`CHud__RenderBattleline` (`0x00487d10`).

`CHud__RenderBattleline` calls `CDXBattleLine__Update`
(`0x00414cb0`) at `0x00488071`. That helper calls `CSquad__Unknown4e6610`
(`0x004e6610`) at `0x00414d1c` and `CDXBattleLine__AddOverlayPoint` (`0x0053b5f0`) at `0x00414ce2`
and `0x00414d35`; it walks the battle-line list `0x00855140` and the influence/deferred list
`0x008550a0`, appending yellow and red overlay vertices.

`0x0053a140` is a one-instruction `JMP 0x00556d90` thunk into the `CDXTexture` destructor; the authority table names the thunk `CBLTexture__dtor`. The overlay append
helper takes three stack arguments (`RET 0xc`).

Runtime battle-line rendering and teardown and original source-file spelling remain open.

## Class Structure

### Vtable at 0x005e4f64

Per `onslaught-decomp` (`config/classes.tsv` and `src/BattleLine.h`), vtable `0x005e4f64` belongs to **`CBLTexture`** (`0x158` bytes; bases `CDXTexture@0x0`, `CTexture@0x8`, `DeviceObject@0x0`), which `CDXBattleLine` owns via `mInfluenceTexture` at `+0x04` (allocated via `CDXMemoryManager__Alloc` `0x005490e0` with memory type `2` / `MEMTYPE_TEXTURE`). Earlier versions of this note conflated `CBLTexture` with `CDXBattleLine`.

| Offset | Address | Function | Notes |
|--------|---------|----------|-------|
| 0x00 | 0x0053a120 | CBLTexture__scalar_deleting_dtor | Slot 0 |
| 0x04 | 0x0053a010 | CBLTexture__InitDeviceObjects | Calls `CDXTexture__InitDeviceObjects`, then `InitMipLevels` and `UpdateHeightmap` on `HUD.mBattleLine` |
| 0x08 | 0x0053a040 | CBLTexture__RestoreDeviceObjects | JMP to `0x00557060` (`CDXTexture__RestoreDeviceObjects`) |
| 0x0C | 0x005572c0 | CDXTexture__InvalidateDeviceObjects | Inherited |
| 0x10 | 0x00558600 | CDXTexture__DeleteDeviceObjects | Inherited |
| 0x14 | 0x00556e90 | CDXTexture__Init | Inherited |
| 0x18 | 0x00556fc0 | CDXTexture__InitEmpty | Virtual call in `CDXBattleLine__Init` |
| 0x1C | 0x00405930 | CThing__GetRenderSelected | Shared zero-returning stub |
| 0x20 | 0x005593a0 | CDXTexture__Select | Inherited |

### Object Size

- `CDXBattleLine`: `0x80` bytes (128 bytes), non-virtual (no vtable, no `CTexture` base)
- `CBLTexture`: `0x158` bytes (344 bytes), allocated via `CDXMemoryManager__Alloc` (`0x005490e0`) with memory type `2` (`MEMTYPE_TEXTURE`)

### Member Offsets (Partial)

`CDXBattleLine` layout (`0x80` bytes, per `onslaught-decomp` `src/BattleLine.h:56-80`):

| Offset | Type | Name | Notes |
|--------|------|------|-------|
| 0x00 | `CTriangulate*` | `mTriangulate` | Triangulation work object |
| 0x04 | `CBLTexture*` | `mInfluenceTexture` | Line/gradient texture (`0x158` bytes, vtable `0x005e4f64`) |
| 0x08 | `CDXTexture*` | `mHeightTexture` | 128×128 A4R4G4B4 heightmap texture created in `CDXBattleLine__InitResources` |
| 0x0C | `CDXTexture*` | `mMarkerTexture` | `"hud\marker.tga"` |
| 0x10 | `CDXTexture*` | `mUnknown10` | Cleared in ctor and released in `CDXBattleLine__ShutDown` |
| 0x14 | `CDXTexture*` | `mEngineMarkerTexture` | `"hud\V2\BattleEngineMarker.tga"` |
| 0x18 | `FVector2*` | `mPoints` | Copied triangulated vertex positions (8 bytes per vertex) |
| 0x1C | `int` | `mNumTriangles` | Triangle count from `mTriangulate` |
| 0x20 | `int` | `mNumPoints` | Vertex count from `mTriangulate` |
| 0x24 | `UBYTE` | `mUnknown24` | Set to `2` in `CDXBattleLine__PostLoadProcess` |
| 0x48 | `float` | `mScaleX` | X scale mapping influence map to radar |
| 0x4C | `float` | `mScaleY` | Y scale mapping influence map to radar |
| 0x50 | `float` | `mOffsetX` | X offset for radar mapping |
| 0x54 | `float` | `mOffsetY` | Y offset for radar mapping |
| 0x58 | `int` | `mPulse` | Pulsing colour boost computed in `CDXBattleLine__AddOverlayPoint` |
| 0x5C | `BOOL` | `mOverlayLocked` | Set/cleared around dynamic overlay VB lock |
| 0x60 | `int` | `mNumOverlayPoints` | Reset by `CDXBattleLine__Update`; capped at 500 |
| 0x64 | `int` | `mUnknown64` | First `Init` argument (`origin_x`, `-7`) |
| 0x68 | `int` | `mUnknown68` | Second `Init` argument (`origin_y`, `14`) |
| 0x70 | `CVBuffer*` | `mVB` | Dynamic vertex buffer for battle-line mesh (`SBattleLineVertex`, `0x20` bytes) |
| 0x74 | `CIBuffer*` | `mIB` | Index buffer for battle-line mesh |
| 0x78 | `CVBuffer*` | `mOverlayVB` | 500-vertex dynamic buffer for overlay points (`SBattleLinePoint`, `0x14` bytes) |
| 0x7C | `SBattleLinePoint*` | `mOverlayData` | Current write cursor after locking `mOverlayVB` |

## Functions

### CDXBattleLine__Init (0x0053a050)

**Interface:** Member with the receiver in ECX; takes `origin_x` (int), `origin_y` (int); returns nothing

Initializes the `0x80`-byte `CDXBattleLine` object. `CHud__Init` passes ECX as the newly allocated `CDXBattleLine` instance, then stack constants `-7` and `14`; the function stores those values at `this+0x64/+0x68`, allocates the `0x158`-byte `CBLTexture` stored at `this+0x04` (`mInfluenceTexture`), installs `CBLTexture` vtable `0x005e4f64`, and creates the influence texture as 128×1 or 128×128 A4R4G4B4 based on hardware flags.

**Key Operations:**
1. Stores `origin_x` at offset `0x64` (`mUnknown64`) and `origin_y` at offset `0x68` (`mUnknown68`)
2. Allocates `CBLTexture` via `CDXMemoryManager__Alloc` (`0x005490e0`, `0x158` bytes, `MEMTYPE_TEXTURE`)
3. Calls `CDXTexture__ctor` (`0x00556cc0`) to initialize the `CDXTexture` base class
4. Installs `CBLTexture` vtable `0x005e4f64` and stores the pointer at `this+0x04` (`mInfluenceTexture`)
5. Calls `InitEmpty`: 128×128 if `(0x00888a90 & 0x20)` (`D3DPTEXTURECAPS_SQUAREONLY`) or `SQUARE_TEXTURES_ONLY.mValue` (`0x0089c924`), else 128×1 (`TEXFMT_A4R4G4B4`)
6. Calls `CDXBattleLine__InitMipLevels` to fill the influence colour ramp across all mip levels

**Called from:** CHud__Init (0x00481450)

---

### CBLTexture__scalar_deleting_dtor (0x0053a120)

**Interface:** Member with the receiver in ECX; takes `delete_flags` (byte); returns a pointer

Scalar deleting destructor at vtable slot `0x005e4f64[0]`. `RET 0x4` proves one stack flag after ECX; the body calls `CBLTexture__dtor`, frees `this` when `delete_flags & 1`, and returns `this`.

**Called from:** Vtable slot 0

---

### CBLTexture__dtor (0x0053a140)

**Interface:** Receiver in ECX; no stack arguments; returns nothing

One-instruction `JMP 0x00556d90` thunk to the real `CDXTexture__dtor`; the base destructor at `0x00556d90` is described in `DXSurf.cpp.md` (in the decompilation notes, not yet published).

**Called from:** CBLTexture__scalar_deleting_dtor (0x0053a120)

---

### CDXBattleLine__InitResources (0x0053a150)

**Interface:** Receiver in ECX; no stack arguments; returns nothing

Loads marker textures and creates vertex/index buffers for battle line rendering.

**Key Operations:**
1. Finds "hud\marker.tga" texture (offset 0x0C)
2. Allocates CVBuffer (0x2c bytes) for markers (offset 0x78)
3. Creates dynamic vertex buffer (500 vertices, stride 0x14, flags 0x44)
4. Finds "hud\V2\BattleEngineMarker.tga" texture (offset 0x14)
5. Allocates heightmap `CDXTexture` (`0x158` bytes, `mHeightTexture` at offset `0x08`)
6. Creates 128×128 A4R4G4B4 texture (`InitEmpty(128, 128, TEXFMT_A4R4G4B4, 1, 0, 1)`)

**Called from:** CHud__InitResources (0x00481650)

---

### CDXBattleLine__PostLoadProcess (0x0053a280)

**Interface:** Receiver in ECX; no stack arguments; returns an int

Sets up the battle line for rendering by setting state to 2 and rebuilding the mesh.

**Key Operations:**
1. Saves 0x00889010, sets it to 1
2. Sets state byte at offset 0x24 to 2
3. Calls BuildMesh to generate terrain mesh
4. Restores 0x00889010
5. Returns 1

**Called from:** 0x00481af0 (via JMP)

---

### CDXBattleLine__UpdateHeightmap (0x0053a390)

**Interface:** Receiver in ECX; no stack arguments; returns nothing

Updates `mHeightTexture` (`+0x08`) by sampling terrain across the radar disc using a circular mask of radius squared `46^2 = 2116` (`0x844`) centred at `(48, 48)`.

**Key Operations:**
1. Gets map extents from `CHeightField__GetExtents` (`0x0047ef20`)
2. Calculates center and extent with 1.21x padding
3. Iterates over the locked surface grid (`0..desc.Width-1` × `0..desc.Height-1`; the compiler rewrites the induction variables around `x - 48` and `y - 48` for the circle test `(x - 48)^2 + (y - 48)^2 < 46^2`)
4. For each pixel inside the circular mask:
   - Samples terrain height via `CHeightField__Collide` (`0x0047eb80`); if above water (`< area->mWaterLevel`), reads the surface normal via `CHeightField__Normal` (`0x0047ec60`), computes clamped intensity `c` in `0..3` from `int((n.X + n.Y) * 4.5f + 1.5f)`, and writes A4R4G4B4 `0xf000 + c * 0x111`; underwater pixels inside the circle get `0xf000`
   - Pixels outside the circle get `0`

**Called from:** BuildMesh (0x0053a5e0)

---

### CDXBattleLine__BuildMesh (0x0053a5e0)

**Interface:** Receiver in ECX; no stack arguments; returns nothing

Builds the mesh for battle line rendering using triangulation and height data.

**Key Operations:**
1. Gets battle bounds and calculates mesh extents
2. Calls UpdateHeightmap to sample terrain
3. Allocates triangulation mesh via `CDXMemoryManager__Alloc` (`0x005490e0`, 0x18 bytes)
4. Creates a `CTriangulate` work mesh via `CTriangulate__ctor` (0x400 capacity)
5. Calculates scale/offset for coordinate mapping (offsets `0x48`–`0x54`)
6. Iterates through influence nodes in `INFLUENCEMAP` (`0x0067a748`, `CInfluenceMap*`), transforms positions, and adds them via `CTriangulate__AddPoint`
7. Stores triangle/vertex counts (`mNumTriangles` at `+0x1C`, `mNumPoints` at `+0x20`)
8. Creates dynamic vertex buffer `mVB` (`+0x70`) if null (`mNumPoints` vertices, stride `0x20`, FVF `0x204`)
9. Allocates `mPoints` (`+0x18`, `FVector2[mNumPoints]`, 8 bytes per vertex) and copies vertex coordinates
10. Creates index buffer `mIB` (`+0x74`) via `CIBuffer__ctor` (`0x00488210`) and `CIBuffer__Create` (`mNumTriangles * 3`)
11. Copies indices with triangle winding reordering (`mA, mC, mB`)

CTriangulate calls:

- `0x0053a712` calls `CTriangulate__ctor`.
- `0x0053a7a4` calls `CTriangulate__AddPoint`.
- `0x0053a7c0` calls `CTriangulate__Relax`.
- These calls operate on the CTriangulate work object returned by `CTriangulate__ctor`; runtime overlay mesh behavior and rebuild parity remain unproven.

**Called from:** CDXBattleLine__PostLoadProcess (0x0053a280)

**Line references in debug:** 0x145, 0x161, 0x165, 0x170

---

### CDXBattleLine__InitMipLevels (0x0053a930)

**Interface:** Receiver in ECX; no stack arguments; returns nothing

Initializes mip levels for `mInfluenceTexture` (`+0x04`) with A4R4G4B4 influence-colour data.

**Key Operations:**
1. Gets the texture from `CDXTexture__GetTexture` (`0x00558690`) and reads its mip-level count
2. For each mip level:
   - Locks texture surface (`D3DLOCK_NOSYSLOCK`)
   - Fills unsigned 16-bit A4R4G4B4 texels across `half = desc.Width >> 1`:
     - Left half (`x < half`): `0xfc00` (opaque red)
     - Center column (`x == half`): `0xf090` (opaque green)
     - Right half (`x > half`): `0xf00c` (opaque blue)
3. Unlocks texture

**Called from:** CDXBattleLine__Init (0x0053a050)

---

### CDXBattleLine__UpdateVertexBuffer (0x0053aa40)

**Interface:** Member with the receiver in ECX; takes `y` (float), `colours` (bool); returns nothing

Updates the battle-line mesh vertex buffer `mVB` (`+0x70`) with current radar coordinates and influence U coordinates.

**Key Operations:**
1. Locks vertex buffer `mVB` at offset `0x70`
2. Iterates 8 times over the border points with neutral `u = 0.50390625f`, calling `SetupVertex`
3. Iterates through `INFLUENCEMAP->mNodes` (`0x0067a748`, `CInfluenceMap*`)
4. For each influence node, computes `u = ip->mInfluence * 0.49f + 0.50390625f` and calls `SetupVertex`
5. Unlocks vertex buffer

`RET 0x8` and the two `CDXBattleLine__Render` callsites prove the `y` / `colours` stack pair.

**Called from:** CDXBattleLine__Render (0x0053abe0)

---

### SetupVertex (0x0053ab40)

**Interface:** `__cdecl`; takes `out_vertex` (float pointer), `screen_base_y` (float), `screen_offset_x` (float), `screen_offset_y` (float), `source_xy` (float pointer), `intensity` (float), `colours` (bool); returns nothing

Sets up a single 0x20-byte `SBattleLineVertex` with position and two texture coordinate pairs. Two `UpdateVertexBuffer` callsites push seven arguments and then add `ESP,0x1c`, confirming the cdecl shape.

**Key Operations:**
1. Calculates HUD screen position from input position and offsets
2. Sets Z=0.9, RHW=0.5 for pre-transformed clip space
3. If `colours == false`:
   - Sets `(U0, V0) = (p->X / 128, p->Y / 128)` for `mHeightTexture`
   - Sets `(U1, V1) = (u, 0)` for `mInfluenceTexture`
4. If `colours == true`:
   - Sets `(U0, V0) = (u, 0)` and `(U1, V1) = (0, 0)` for the method-0 fallback pass

**Called from:** CDXBattleLine__UpdateVertexBuffer (0x0053aa40)

---

### CDXBattleLine__Render (0x0053abe0)

**Interface:** Receiver in ECX; no stack arguments; returns nothing

Main render function that draws the battle-line radar disc via one of three mutually exclusive `BATTLELINE_METHOD` fallback paths, then renders dynamic overlay markers and player Battle Engine sprites.

**Key Operations:**
1. Returns early if `INFLUENCEMAP` (`0x0067a748`, `CInfluenceMap*`) is null
2. Disables fog and saves/disables `D3DRS_ZENABLE`
3. Calculates HUD Y position based on split-screen mode (`GAME.IsMultiplayer()`)
4. Calls `UpdateVertexBuffer(y, false)`
5. Selects one of three **mutually exclusive** render-method fallbacks via `BATTLELINE_METHOD.Try(2/1/0)` (`0x00527cc0`), with **no stencil test**:
   - Method 2 (`Try(2)`): single two-stage multitexture draw (`mHeightTexture` on stage 0, `mInfluenceTexture` on stage 1 with `D3DTOP_MODULATEALPHA_ADDCOLOR`)
   - Method 1 (`Try(1)`): two-draw single-stage fallback using Z-buffer masking (`mHeightTexture` with `ZFUNC=ALWAYS`, then `mInfluenceTexture` via `TEXCOORDINDEX=1` with `ZFUNC=LESSEQUAL`)
   - Method 0 (`Try(0)`): two-draw fallback without stage-1/texcoord-1 switching (rebuilds `mVB` with `UpdateVertexBuffer(y, true)` so `mInfluenceTexture` reads UV0 with `MIPFILTER=NONE`)
6. Restores texture stages (`PCLTShell__STS` `0x00513820`), sampler states (`PCLTShell__SSS_NoCache` `0x00513930`), and blend states (`PCLTShell__SRS` `0x00513bc0`)
7. Calls `CDXBattleLine__RenderOverlay` (`0x0053b470`) when no message box is active
8. After `RenderOverlay()`, iterates players `0..MAX_PLAYERS-1` (`GAME.GetPlayer(i)` from `CGame` at `0x008a9a98+0x2a4`) and renders each player's Battle Engine marker (`mEngineMarkerTexture`) via `CDXSpriteRenderer__DrawSprite` (`0x00555be0`) rotated by heading azimuth

**Called from:** CHud__RenderBattleline (0x00487d10)

---

### CDXBattleLine__RenderOverlay (0x0053b470)

**Interface:** Receiver in ECX; no stack arguments; returns nothing

Render helper called from `CDXBattleLine__Render` after the base battleline passes. The body unlocks the dynamic overlay buffer if `this+0x5c` says it is still locked, binds the marker texture at `this+0x0c`, configures two overlay draw passes, and submits `this+0x60` vertices from the buffer at `this+0x78` when the count is nonzero.

**Called from:** CDXBattleLine__Render (0x0053abe0)

---

### CDXBattleLine__AddOverlayPoint (0x0053b5f0)

**Interface:** Member with the receiver in ECX; takes `world_x` (float), `world_y` (float), `color_rgb` (unsigned int); returns nothing

Appends one dynamic overlay marker vertex. `RET 0xc` and the two `CDXBattleLine__Update` callsites prove ECX plus three stack arguments: `world_x`, `world_y`, and the color constants `0xffff00` / `0xff0808`. The body lazily locks the dynamic buffer, computes a pulsing color boost at `this+0x58`, projects the point into HUD space, writes a 0x14-byte overlay vertex, and increments the count at `this+0x60` up to 500.

**Called from:** CDXBattleLine__Update (0x00414cb0)

---

### CDXBattleLine__Update (0x00414cb0)

**Interface:** Member with the receiver in ECX; no stack arguments; returns nothing

Earlier analysis assigned this helper to `CExplosionInitThing`; it is a `CDXBattleLine` overlay helper.

**Key Operations:**
1. Resets the dynamic overlay vertex count at offset `+0x60`
2. Walks the battle-line source list at `0x00855140`
3. Appends yellow overlay vertices through `CDXBattleLine__AddOverlayPoint`
4. Walks the influence/source list at `0x008550a0`
5. Filters the second list through `CSquad__Unknown4e6610` (`0x004e6610`)
6. Appends red overlay vertices through `CDXBattleLine__AddOverlayPoint`

**Called from:** `CHud__RenderBattleline` (0x00487d10)

**Boundary:** static evidence only. Runtime overlay rendering, the concrete list layouts and source identity beyond the checked caller and body remain unproven.

---

## Related Strings

| Address | String | Usage |
|---------|--------|-------|
| 0x00650324 | debug source path of `DXBattleLine.cpp` | Debug path |
| 0x00650348 | "hud\V2\BattleEngineMarker.tga" | BE marker texture |
| 0x00650368 | "hud\marker.tga" | Generic marker texture |
| 0x00650378 | "battleline_method" | `CRenderMethod` name (`BATTLELINE_METHOD` at `0x0089c810`) |
| 0x0062d1b8 | "hud\v2\BattleLineOutline.tga" | Outline texture (used in CHud) |

## Related Globals

| Address | Type | Name | Notes |
|---------|------|------|-------|
| 0x0067a748 | `CInfluenceMap*` | `INFLUENCEMAP` | Global influence map (`mNodes` provides battle-line mesh points and influence values) |
| 0x00889010 | int | `LT.m_bTextureCompressionDisabled` | Texture compression disable flag saved/restored around resource creation |
| 0x00888a90 | int | `LT.m_d3dCaps.TextureCaps` | D3D texture capability flags (`0x20` = `D3DPTEXTURECAPS_SQUAREONLY`) |
| 0x0089c924 | int | `SQUARE_TEXTURES_ONLY.mValue` | Square-textures-only tweak value (`SQUARE_TEXTURES_ONLY` at `0x0089c918`) |
| 0x008a9d84 | `CMESSAGEBOX*` | `GAME.mMessageBox` | `GAME` (`0x008a9a98`) `+0x2ec`; read via `GAME.GetMessageBox()->mCurrent` to suppress radar draws and overlay points while a message box is active |
| 0x008a9a98 | `CGame` | `GAME` | Global game instance (`mPlayers` `int` at `+0x29c`, `mCurrentlyRunningLevel` `int` at `+0x2a0`, `mPlayer[MAX_PLAYERS]` `CPlayer*` array at `+0x2a4`, `mMessageBox` `CMESSAGEBOX*` at `+0x2ec`) |
| 0x009c68ac | `bool` | `RENDERINFO.mFogEnabled` | `CRenderInfo` (`0x009c65c0`) `+0x2ec`; cleared/restored via `RENDERINFO.SetFogEnabled(false/true)` |
| 0x009c690d | `bool` | `RENDERINFO.mFogChanged` | `CRenderInfo` (`0x009c65c0`) `+0x34d`; marked `true` by `RENDERINFO.SetFogEnabled(...)` |

## Related Functions (External)

| Address | Name | Purpose |
|---------|------|---------|
| 0x0047ef20 | CHeightField__GetExtents | Heightfield-owned grid extent / height range helper consumed by battle-line mesh and heightmap updates (earlier analysis assigned it to `CDXBattleLine`). |
| 0x0047eb80 | CHeightField__Collide | Sample terrain height |
| 0x0047ec60 | CHeightField__Normal | Sample terrain surface normal (used in `CDXBattleLine__UpdateHeightmap`) |
| 0x004f7170 | CTriangulate__ctor | Allocates and seeds the BattleLine CTriangulate work mesh. |
| 0x004f7460 | CTriangulate__AddPoint | Inserts/appends BattleLine mesh points into the CTriangulate work object. |
| 0x004f74b0 | CTriangulate__SplitTriangle | Splits a containing triangle and legalizes new shared edges. |
| 0x004f7660 | CTriangulate__CheckEdge | Flips shared edges when static geometric quality tests improve. |
| 0x004f78c0 | CTriangulate__FindEdge | Finds or rotates triangle triplets by directed edge. |
| 0x004f7940 | CTriangulate__Relax | Performs dirty-flagged edge-flip relaxation passes. |
| 0x00558690 | CDXTexture__GetTexture | Returns the texture pointer (the existing GetTexture implementation; see mesh-resource-render-static-contract.md) |
| 0x00555be0 | CDXSpriteRenderer__DrawSprite | Render sprite with rotation |
| 0x00513bc0 | PCLTShell__SRS | Cached render-state setter |
| 0x00513820 | PCLTShell__STS | Set texture stage state |
| 0x00513930 | PCLTShell__SSS_NoCache | Set sampler state |
| 0x00513a50 | PCLTShell__D3D_SetTexture | Set texture |
| 0x00513c70 | PCLTShell__D3D_DrawIndexedPrimitive | Draw indexed primitives |
| 0x00527cc0 | CRenderMethod__Try | Returns true when the stored method index equals the requested index and logs the attempt if the method is still unaccepted. [`src/RenderMethod.cpp:24–32`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/RenderMethod.cpp#L24-L32) |
| 0x00527d20 | CRenderMethod__Validate | Validates the Direct3D device for an unaccepted method. Failure steps down a nonzero method and returns false. Method zero logs failure and returns true. [`src/RenderMethod.cpp:42–65`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/RenderMethod.cpp#L42-L65) |
| 0x00527da0 | CRenderMethod__Accept | Logs the first acceptance and marks the method accepted. [`src/RenderMethod.cpp:68–73`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/RenderMethod.cpp#L68-L73) |

## Inheritance

```
DeviceObject (+0x00)   CTexture (+0x08)
        \                 /
         +-- CDXTexture (0x158 bytes)
               |
               +-- CBLTexture (0x158 bytes, vtable 0x005e4f64; owned by CDXBattleLine+0x04)

CDXBattleLine (0x80 bytes, non-virtual; owns mInfluenceTexture -> CBLTexture*)
```

Per `onslaught-decomp` (`config/classes.tsv` and `src/BattleLine.h`), `CBLTexture` (vtable `0x005e4f64`, bases `CDXTexture@0x0; CTexture@0x8; DeviceObject@0x0`) is the `0x158`-byte influence texture object, while `CDXBattleLine` is a separate non-virtual `0x80`-byte class owned by `CHud` (`+0x30`) that holds `mInfluenceTexture` at `+0x04`.

## Notes

1. The battle line is a tactical HUD element showing territorial control
2. Uses triangulated mesh for terrain-following visualization
3. Three mutually exclusive fallback render methods (`battleline_method` 2, 1, 0), followed by dynamic overlay markers (`RenderOverlay`) and player Battle Engine sprites
4. Supports split-screen multiplayer (position calculations)
5. Battle Engine markers rendered with rotation based on facing azimuth
6. Hardware capability flags affect influence texture dimensions (128×128 vs 128×1)
