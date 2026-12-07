# View distance, cull, and LOD constants — recovered from the retail binary

Status: active dated finding
Last updated: 2026-11-28 (corrected OIDs 18/21/27/37 RTTI identities, sizes, and non-shared case bodies to CWaypoint, CShell, CLevelScriptThing, and CSafeSide, and corrected the version-50 world tail's 11 leading dwords plus trailing 0x008a9bb0 GAME.mLevelStartTime per onslaught-decomp; earlier: clarified that CLIPARAMS.mHiDetailMode is initialized FALSE and never parsed/set on retail PC because -hidetail is source-only; corrected CRTMesh__SetQualityLevel outputs TRAIL_DETAIL, SHADOWS.mBlobShadowFadeDist, and LANDSCAPE_LOWRES_GEOM, and CRenderInfo fog ownership; aligned CRenderInfo__SetProjection, CDXLandscape__CalcLODs, CWorld__InitOccupancy, COccupancyGrid__ctor, CMessageBox__TryAdvance, PCLTShell__SRS, and SpawnThing to onslaught-decomp; earlier: 2026-11-06 Evidence and Specimen lines added; far-plane, capability-branch, PS2 and tail-dword wording corrected)
Summary: the world far plane (700), object, mesh and tree cull distances, fog defaults and LOD constants read from the retail binary.
Evidence: MEASURED — read from the specimen's `.data` and instructions and cross-checked against the byte-matching decompilation; the reference-source matches are SOURCE; the CHFD magnitude reading is INFERRED.
Specimen: pristine `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

Date: 2026-07-25. Values read from the pristine specimen named in the `Specimen:` line
above: its `.data` and its instructions. Cross-checked against the pinned reference source
where the file exists in the snapshot.

## The far plane: 700, and `DEFAULT_Z_FAR` is a red herring

`engine.h:14` defines `DEFAULT_Z_FAR = 256.0f` and `engine.cpp:44` assigns it to
`mFarZ` — **which the render path never reads**. The actual world far clip is a
local `float howfar = 700;` in `DXEngine.cpp:649` and again at `:788`, and the
retail binary agrees: `CDXEngine__Render` calls
`CRenderInfo__SetProjection` (`0x00550b10`) with a far plane of 700.0.

**This corrects an earlier finding** that the Godot client's `Far = 700f` (in [`FirstFlightWorldView.cs`](https://github.com/dlprentice/onslaught-godot/blob/archive/pre-freeze-reference-projects-20261206/rebuild/OnslaughtRebuild.Godot/FirstFlightWorldView.cs) of onslaught-godot) was "2.73x the
reference and larger than the whole map". 700 *is* retail's value. The client is
right and `DEFAULT_Z_FAR` should not be used as a target.

Other far planes in retail, for completeness: sky pass uses
`sqrt(SKY_HEIGHT^2 + (SKY_CELL_SIZE*SKY_RAD)^2)`; frontend Goodies uses 700.0;
several frontend renders use 7000.0; HUD overlays use 100.0. Gamut/visibility grid
depth is **2048.0** on PC (the 256 for a PS2 variant is not sourced here: the pinned `PCEngine.cpp` has no PS2 branch).

## Object, mesh and tree cull — CVar defaults from `.data`

| CVar | Global | Default |
| --- | --- | ---: |
| `cg_imposterfadestart` | `0x00631e94` | **39.0** |
| `cg_imposterfadeend` | `0x00631e98` | **40.0** |
| `cg_meshlodmedthreshold` | `0x00631e8c` | **10.0** |
| `cg_meshlodlowthreshold` | `0x00631e90` | **20.0** |
| `cg_meshlodbias` | `0x00631e88` | 1.0 |
| `cg_meshtexturelodbias` | `0x00631e9c` | 100.0 |
| `cg_meshsurfacelodbias` | `0x00631ea0` | 400.0 |
| `cg_debrisarea` | `0x006282fc` | 20.0 |
| `cg_debrisfadestart` | `0x00628300` | 15.0 |
| `cg_debrisfadeend` | `0x00628304` | 20.0 |

**`g_MeshQualityDistance` (`TREE_MESH_DISTANCE` at `0x006321a0`) is the object/tree draw-cull distance.**
Default in `.data` is **30.0**. `CRTMesh__SetQualityLevel` (`0x004dd6b0`) rewrites five
quality-level globals/tweaks: `TREE_MESH_DISTANCE` (`0x006321a0`), `MESH_LOD_BIAS`
(`cg_meshlodbias`, `0x00631e88`), `TRAIL_DETAIL` (`0x00630e0c`), `SHADOWS.mBlobShadowFadeDist`
(`cg_BlobShadowFadeDist`, `0x009c7558`, blob-shadow fadeout distance — not a LOD table),
and `LANDSCAPE_LOWRES_GEOM` (`0x008aa990`):

| level | `TREE_MESH_DISTANCE` (`0x006321a0`) | `MESH_LOD_BIAS` (`0x00631e88`) | `TRAIL_DETAIL` (`0x00630e0c`) | `SHADOWS.mBlobShadowFadeDist` (`0x009c7558`) | `LANDSCAPE_LOWRES_GEOM` (`0x008aa990`) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | **10.0** | 3.0 | 0.1 | 15.0 | 1.0 |
| 1 | **30.0** | 1.0 | 1.0 | 30.0 | 0 |
| 2 | **70.0** | 0.3 | 2.0 | 40.0 | 0 |

`CRTTree__Init` (`0x004dd7b0`) contains a branch that overrides `TREE_MESH_DISTANCE` (`g_MeshQualityDistance`) to `45.0` when `CLIPARAMS.mHiDetailMode` (`0x00662f10`) is nonzero, but on retail PC `CCLIParams__ctor` initializes `mHiDetailMode` to `FALSE` and `CCLIParams__GetParams` never parses or sets it (`-hidetail` exists only in Stuart's published source, and retail `BEA.exe` has zero writers to `0x00662f10`; see [cli-parameters.md](../../platforms/command-line/cli-parameters.md#sourceretail-boundary)). Trees cull with
`dist^2 - g_MeshQualityDistance^2 <= 0`; dynamic unit passes use
`(g_MeshQualityDistance + 10.0)^2`. The value is persisted to the options tail.

Level 2's **70.0** is the same constant independently measured as the tree
mesh-to-imposter swap distance from `defaultoptions.bea` offset `0x26CA`.

## Terrain LOD thresholds — already mirrored correctly

`CDXLandscape__CalcLODs` (`0x00546b40`) constants, resolved from the binary:

| value | role |
| ---: | --- |
| **16384.0** = 128^2 | root texture-cache radius^2 |
| **4096.0** = 64^2 | texture level 1 threshold^2 |
| **1024.0** = 32^2 | texture level 2 threshold^2 |
| **256.0** = 16^2 | texture level 3 threshold^2 |
| **60.0 / 28.0 / 12.0** | forward camera shift per ring |
| **0.03** | camera smoothing |
| **8.0 / 512.0** | tile size / map extent |

These are already reproduced in [`Level100HeightFieldAsset.cs`](https://github.com/dlprentice/onslaught-godot/blob/archive/pre-freeze-reference-projects-20261206/rebuild/OnslaughtRebuild.Godot/Level100HeightFieldAsset.cs) (onslaught-godot, `rebuild/OnslaughtRebuild.Godot/`) — camera smoothing
0.03, finest geometry radius 32^2 (the rebuild's geometry cut; the table above has the same value as the texture level 2 threshold, a separate use), root texture radius 128^2, thresholds 64/32/16
with shifts 60/28/12. No divergence found.

## Fog render states

`CRenderInfo` (`RENDERINFO` BSS singleton at `0x009c65c0`) fog fields: start `+0xe1c`, end `+0xe20`, enable
`+0x2ec`, density `+0x2f0`, flushed as `D3DRS_FOGENABLE/FOGSTART/FOGEND/FOGDENSITY`
(`0x1c/0x24/0x25/0x26`). Defaults set at init: **enable = 1, start = 0.0,
end = 10.0**. Density comes from `MAP.GetFogDensity()` at render time.

### A naming correction

`0x005513d0` was named `CDXEngine__SetVertexFormatDeferred` by earlier analysis. Its only
caller does `FLD float ptr [0x006fbe60]` — which is `MAP + 0x1098`, the fog density
field — and the member it writes (`this+0x2f0`, dirty byte `+0xe2d`) is flushed as
`PCLTShell__SRS` (`0x00513bc0`, earlier `RenderState_Set`, called with `0x26 /* D3DRS_FOGDENSITY */`). It is `CRenderInfo::SetFogDensity`,
matching `DXEngine.cpp:769`.

## CHFD fields `0x1050`-`0x1074` are dead on the PC build

A scan of the entire `.text` for the absolute addresses of each field returns
**zero references** for all of `0x1050, 54, 58, 5c, 60, 64, 68, 6c, 70, 74`, and
also for `0x1088`. By contrast the named fields resolve cleanly — fog colour
`0x1078` has 2 references, sun colour `0x107C` has 5, ambient `0x108C` has 5, fog
density `0x1098` has 2, sun vector `0x10A4/A8/AC` has 4/4/3.

Their magnitudes (18000, 12000, 30000, 10000, 2000, 900) sit far outside the
512-unit world and the 700-unit far plane, so they are most likely PS2- or
editor-era view-distance or fog-range fields in millimetres or an editor unit
scale. **Nothing in the retail PC executable names or consumes them.** The PC
binary cannot supply names; only the PS2/Xbox builds or the editor could.

The coverage bound is worth stating: 558 of 6,969 functions lack decompile
exports, but the raw `.text` absolute-address scan covers 100% of code bytes, so
the zero-reference result is not limited by that gap.

## Version-50 world record tail

`CWorld__LoadWorld` (`0x0050b9c0`) accepts versions `0x2b..0x32` (43-50). At
version 50 the tail is exactly: **11 dwords, then 3 x (4-byte plane version +
8192-byte plane), then 1 trailing dword.** Five extra dwords exist only for
versions 45-47.

The three 8,192-byte 256x256 bitmaps are **occupancy / pathfinding bitplanes**,
not imagery. `CWorld__InitOccupancy` (`0x0050d580`) allocates three `COccupancyGrid`
objects with slope thresholds **35.0 / 45.0 / 60.0**; `COccupancyGrid__ctor` (`0x004bc260`)
stores `max_slope_degrees * 0.01745329` (degrees to radians) at `bitplane_base + 0x2000`.

The class is **`CWorld`**, proven by the retail alloc debug string
naming `world.cpp`. There is no `CBaseWorld` or `CRealWorld` anywhere in
the pinned reference source (`references/Onslaught`).

All 11 leading dwords are accounted for in [onslaught-decomp](https://github.com/dlprentice/onslaught-decomp) (`src/world.cpp:815-848`, `src/game.h:270-275`): the first three are read and discarded on the retail path, and the remaining eight write `GAME` (`0x008a9a98`) timing and grade-scoring fields — `mPreRunTime` (`0x008a9b84`), `mPanTime` (`0x008a9b88`), `mSGradeScore` (`0x008a9b90`), `mDGradeScore` (`0x008a9b94`), `mTimeLimit` (`0x008a9b9c`), `mFullScoreTime` (`0x008a9ba0`), `mPercentageScoreTime` (`0x008a9ba4`), and `mScorePercentage` (`0x008a9ba8`). Seven of those eight are actively consumed by `CGame` (`PreRun`, `StartPanState`, and `FillOutEndLevelData`; an earlier raw absolute-address scan missed `this+offset` member reads and omitted `0x008a9b90`/`0x008a9b94`), leaving only `mTimeLimit` (`0x008a9b9c`) unread.

The 1 trailing dword read after the three occupancy grids (`version >= 49`, `src/world.cpp:873-879`) writes `GAME.mLevelStartTime` at `0x008a9bb0` (not one of the 11 leading dwords); `CMessageBox__TryAdvance` (`0x004b7b80`, `src/MessageBox.cpp:438`) adds `GAME.GetLevelStartTime()` to `EVENT_MANAGER.GetTime()` when stamping `CMessage::mEndTime` (not a message-display duration).

## OID ordinals, derived from `__LINE__` alloc arguments

Recovered by matching the `__LINE__` argument in retail's
`CDXMemoryManager__Alloc` calls whose debug string names `InitThing.cpp`
against the `new` statements in the pinned `InitThing.cpp`:

| OID | class |
| ---: | --- |
| 7 | `CTree` |
| 8 | `CUnit` |
| 15 | `CStart` |
| 19 | `CSpawnerThing` |
| 25 | `CBuilding` |
| 26 | `CCutscene` |
| 28 | `CSquad` |
| 33 | `CWall` |
| 35 | `CFeature` |
| 36 | `CSphereTrigger` |
| 39 | `CHazard` |
| 41 | `CSpawnPoint` |

Note `EThingType` is a **bitmask**, not an ordinal (`thing.h:174` tests
`type & mThingType`); these OID values are a separate ordinal space.

**18, 27, and 37 have no `InitThing` subclass** and fall through to plain
`CInitThing`, but all three — and OID 21 — exist in `SpawnThing` (`0x004bf090`) and
carry full MSVC RTTI vtable records in retail `BEA.exe` (verified in
[onslaught-decomp](https://github.com/dlprentice/onslaught-decomp) `config/classes.tsv`,
`src/oids.cpp:16-26,128-141`, `src/oids.h:37-38`, `src/waypoint.h`, `src/shell.h`,
`src/LevelScriptThing.h`, and `src/SafeSide.h`):

- OID 18 is **`CWaypoint`** (derives from `CThing`, allocates `0x40` bytes, adding `CActiveReader<CThing> mNext` at `+0x3c`; vtables `0x005dd2f0` / `0x005dd278`).
- OID 27 is **`CLevelScriptThing`** (derives from `CComplexThing`, allocates `0x7c` bytes; vtables `0x005dcfe8` / `0x005dcf70`). It does **not** share its `SpawnThing` case body with OID 21.
- OID 21 is **`CShell`** (derives from `CActor`, allocates `0x210` bytes; vtables `0x005ded48` / `0x005decd0`).
- OID 37 is **`CSafeSide`** (derives from `CComplexThing`, allocates `0x80` bytes, adding `SINT mAllegiance` at `+0x7c`; vtables `0x005dccdc` / `0x005dcc64`).

(An earlier version of this note mistakenly reported that OIDs 18, 27, and 37 lacked RTTI strings and that OID 27 shared OID 21's case body.)
