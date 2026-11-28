# Engine System

Status: active — source overview with a bounded retail initialization recheck
Last updated: 2026-11-28 (corrected attribution of N_RENDERSTATES, N_TEXTURESTAGESTATES, MAX_JOYPADS, and LT_DEBUG from EditorD3DApp.h to ltshell.h per pinned references/Onslaught and updated EditorD3DApp.h summary, plus aligned CAREER__init 0x0041b6a0 name; earlier: corrected PC/Xbox sound heap sizes to 30.53 MiB / 32,012,288 bytes and 6.45 MiB / 6,600 KiB per DXMemoryManager.cpp:94,96 and exact KiB/MiB thing-heap/write-buffer figures; earlier: corrected retail verification of CCareer+0x249C mInvertJetYAxis and +0x24A4 mInvertYAxis against onslaught-decomp: 0x00407540 CBattleEngine::UpdateMouseLookAngles reads +0x24A4, and 0x004d3110 CPlayer::ReceiveButtonAction reads +0x24A4 when IsWalkerOnGroundOrObject() is true and +0x249C otherwise; corrected mSoundVolume and mMusicVolume defaults from 1.0 to 0.8f and 0.9f per Career.cpp:173-174 and retail CAREER__init 0x0041b6a0; earlier: 2026-11-06 save-field statements reconciled with saves/, dated correction labels removed, snapshot pin relation stated; earlier: research-campaign records and decompiler-style code removed)
Summary: engine architecture references and re-derived Engine initialization,
resource and shutdown identities; remaining source descriptions are not retail acceptance.
Evidence: MEASURED — September 27 pristine instructions and RTTI; the older
architecture sections remain SOURCE evidence within their stated limits.
Specimen: pristine `BEA.exe.original.backup`, SHA-256
`74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

> Analysis from engine.cpp/h, DXEngine.cpp/h, PCEngine.cpp/h, Camera.cpp/h, and EditorD3DApp.cpp/h - December 2025

## Overview

The Engine system provides rendering and world management. This source overview
does not establish persistence boundaries for graphics settings; those also pass
through the career/options system. A rendering object's runtime lifetime does
not prove that every value configuring it is absent from a save.

## September 27 retail initialization recheck

The five complete bodies below were checked against pristine
`BEA.exe.original.backup`, SHA-256
`74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`,
and Stuart's source at `5352a81cdb838b145a57f7febc5d9fc4b0129ebb`.
Source names describe independently matched interfaces; source implementation
differences remain material. The source files this note names have the same Git blob IDs at `5352a81` and at
`c3d8ac4`, the commit the README pins for `references/Onslaught` citations, and `PS2Engine.h` is absent at both.

| Address / retained name | Corrected or bounded finding |
| --- | --- |
| `0x00449890`, `CEngine__Shutdown` | The final call is `CVBufTexture::ClearOut` at `0x005015c0`. Earlier generic VB/IB-capacity and HUD-resource descriptions are unproved. Camera, light, water, map texture and KempyCube cleanup are distinct operations. |
| `0x004499d0`, `CEngine__Init` | The allocation at `0x00449c20` through `0x00449c62` is the `CKEMPYCUBE` object corresponding to `engine.cpp:165`: 0xa14 bytes, constructor `0x00544040`, stored at receiver `+0x498`. It is not a HUD allocation. |
| `0x00449d50`, `CEngine__InitResources` | The three texture literals are `hilight.tga`, `hiteffect.tga` and `cloak.tga`. This review does not certify the previous interpretations of other callees as zoom/blob-shadow operations. |
| `0x0053d5f0`, `CDXEngine__Init` | Slot 1 of primary table `0x005e4fc4`; `0x005e4fc8` is a cell, not the table start. It calls base Init, registers gamma/reflection controls and initializes the global patch manager `0x009c64d8` with counts 800/300/90. |
| `0x0053d6d0`, `CDXEngine__InitResources` | Slot 2 of that table; cell `0x005e4fcc`. It loads `default.tga`, `outline.tga`, `EdArrow.tga` into `+0x4e4/+0x4e8/+0x4ec` and `default.msh` into `+0x28`, incrementing the mesh reference. |

`CGame` calls the two derived methods directly at `0x0046c39f` and
`0x0046e335`; those sites are not virtual dispatches. The complete derived Init
body omits the pinned PC source's screen-texture allocation, `InitCustom(1024,
512)` and capture setup. This local difference does not prove that all capture
facilities are absent elsewhere. Derived InitResources also omits the source's
`basicpanel.tga`/`mTexOpaque` operation. Its raw particle literal is `Sun Sprite`;
the source-corresponding `GetPD` result at `+0xc80` is a particle descriptor,
not established physics-node data.

Private body, source/RTTI and preservation evidence is under
`<maintainer evidence>/…/re-audit-20260926/controller-engine-verified/`.
The five names are kept. This does not
validate every existing prototype, resource lifetime or runtime behavior. The
rest of this document retains its dated source-analysis scope.

---

## Purpose

`CEngine` provides the rendering pipeline, camera management, and platform
abstraction layer. The `_DIRECTX` arm selects `CDXEngine`. The PS2 arm declares
an external `CPS2Engine`, but the absent `PS2Engine.h` means its implementation
and base class are not established by this source drop.

---

## Class Hierarchy

```
CEngine (base - abstract interface)
    ├── CDXEngine (DirectX 8 implementation - PC/Xbox)   -- DXEngine.h:22
    └── CPCEngine (parallel PC implementation)           -- PCEngine.h:19
```

`references/Onslaught/PCEngine.h:19` is `class CPCEngine : public CEngine`, the same abstract base `CDXEngine` derives from at `references/Onslaught/DXEngine.h:22`. So `CPCEngine` and `CDXEngine` are parallel implementations, not a base and an extension. `CPS2Engine` is INFERRED — it occurs only as `extern class CPS2Engine ENGINE;` at `engine.h:237`, and `PS2Engine.h` is not in the pinned drop.

Platform selection is compile-time via preprocessor:

```cpp
#ifdef _DIRECTX
    extern class CDXEngine ENGINE;
#elif TARGET == PS2
    extern class CPS2Engine ENGINE;
#endif
```

---

## Key Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `VIEWPOINTS` | 2 | Split-screen support (explains mIsGod array has 2 elements, one per player) |
| `DEFAULT_Z_FAR` | 256.0f | Default far clipping plane |
| `DEFAULT_Z_NEAR` | 0.1f | Default near clipping plane |
| `MAX_GLOBAL_MESHES` | 256 | Mesh pool size |

---

## Memory/Buffer Size Differences

| Buffer | PC | Xbox/Console |
|--------|-----|--------------|
| Write buffer (`DXMemBuffer.cpp:22-26`) | 2 MiB (`2 * 1024 * 1024`; retail allocates 1 MiB) | 10 KiB (`10 * 1024`) |
| Sound heap (`DXMemoryManager.cpp:94,96`) | 30.53 MiB (`30 * 1024 * 1025 + 512 * 1024` = 32,012,288 bytes / 32.01 MB decimal) | 6.45 MiB (`6600 * 1024` = 6,758,400 bytes / 6,600 KiB) |
| Thing heap, debug (`MemoryManager.h:18`) | 10,000 KiB (~9.77 MiB) | 10,000 KiB (~9.77 MiB) |
| Thing heap, release (`MemoryManager.h:20`) | 3,500 KiB (~3.42 MiB) | 3,500 KiB (~3.42 MiB) |

The PC version has significantly more memory available for buffered I/O and audio, while the console versions are constrained by hardware limits.

---

## Split-Screen Support

The engine supports 2-player split-screen via the `VIEWPOINTS` constant:

```cpp
mCamera[VIEWPOINTS]   // Camera per player
mViewport[VIEWPOINTS] // Viewport per player
mPlayer[VIEWPOINTS]   // Player per viewpoint
```

### Save File Implication

This explains why the **internal build** CCareer contains per-player arrays (e.g., `mIsGod[2]`) to support split-screen multiplayer. The retail save also keeps a god flag and an invert-Y entry for each player; the offsets are in the table under [What IS Saved](#what-is-saved-in-ccareer-not-engine) and in [saves/save-format.md](../../../saves/save-format.md).

```cpp
// From CCareer in Career.h
CSArray<BOOL, 2> mIsGod;  // One flag per player
```

---

## Render Pipeline (CDXEngine)

Fixed rendering order from `engine.cpp`:

1. **Gamut/frustum creation** - Determine visible region
2. **LOD calculation** - Level of detail for distant objects
3. **Shadow maps** - (Stencil shadows disabled - see Known Hacks)
4. **Sky** - Skybox rendering (KempyCube)
5. **Landscape** - Terrain with LOD
6. **World objects** - Units, structures, props
7. **Imposters, Trees** - Billboard vegetation
8. **Water** - Water surface plane
9. **Particles** - Effects, explosions
10. **Cockpit** - HUD interior overlays
11. **Screen FX** - Post-processing effects

This source pipeline description does not establish which graphics settings
persist through career/options files.

---

## PC Rendering Engine (CPCEngine)

> Parallel PC implementation of `CEngine`, sibling to `CDXEngine` — `PCEngine.h:19`

`references/Onslaught/PCEngine.h:19` is `class CPCEngine : public CEngine`, exactly as `CDXEngine` is at `DXEngine.h:22`.

This is not cosmetic. The table below lists `CPCEngine`'s own members over the abstract base, not features it adds on top of CDXEngine. A reader porting water reflections or the PatchManager LOD ladder must not go looking for CDXEngine behaviour underneath them. (Under `_DIRECTX` the pinned drop selects `CDXEngine`, not `CPCEngine` — `engine.h:229-232`.)

### PC-Specific Features (CPCEngine's own, not inherited from CDXEngine)

| Feature | Implementation |
|---------|----------------|
| **Water Reflections** | Camera mirroring, render-to-texture |
| **Screen Capture** | 1024x512 texture for blur effects (pause menu, transitions) |
| **Split-Screen** | 2 viewpoints supported for multiplayer |
| **Terrain LOD** | PatchManager with 4 detail levels: 33x33, 17x17, 9x9, 5x5 vertices |

Source only. The retail render path is CDXEngine ([player-camera-attach-and-mesh-hfov.md](../../render/player-camera-attach-and-mesh-hfov.md), section 1), and these features are not shown to ship in the retail executable. The retail patch pools (three, not four levels) are in [DXPatchManager.md](../../render/DXPatchManager.md).

### Debug Flags (Bitmask)

Debug visualization flags stored as a bitmask:

| Flag | Value | Purpose |
|------|-------|---------|
| `DRAW_MAP_WHO` | 1 | Unknown map debug display |
| `DRAW_PROFILE` | 2 | Performance profiler overlay |
| `DRAW_OBJECTS_AS_CUBOIDS` | 4 | Replace objects with bounding boxes |
| `DRAW_COCKPIT` | 8 | Draw cockpit interior |
| `DRAW_SKELETAL_ACCURATELY` | 16 | Precise skeletal rendering |
| `DRAW_OUTER_RADIUS` | 32 | Show object collision radii |
| `DRAW_MEM_MANAGER` | 64 | Memory manager visualization |

### Console Variables

Runtime configuration via console commands:

| CVar | Purpose |
|------|---------|
| `cg_renderreflections` | Enable/disable water reflections |
| `cg_texturereflections` | Use render-to-texture reflections (vs. simpler method) |
| `cg_battleenginevisible` | Toggle Battle Engine visibility |

### Rendering Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `DEFAULT_Z_FAR` | 256.0f | Default far clipping plane |
| `DEFAULT_Z_NEAR` | 0.1f | Default near clipping plane |
| Landscape far plane | 700 | Extended draw distance for terrain |
| Blur fade rate | 15/frame | Screen blur dissipation speed |

---

## Known Hacks and Issues

| Issue | Location | Notes |
|-------|----------|-------|
| **Hardcoded sun directions** | Per-skybox | Cubes 2-4, 7-9 have specific sun vectors; all others use default |
| **Stencil shadows disabled** | Commented out | Stencil shadow rendering code is present but disabled |
| **Index buffer bug** | `RenderArrow()` | Bug in arrow debug rendering function |
| **"Horible hack"** | DXEngine.cpp | Developer comment (typo preserved) |

### Hardcoded Sun Directions

The lighting system couldn't automatically determine sun position from skybox textures, requiring manual per-skybox configuration:

In outline: the sun direction is picked per skybox cube number, with one fixed vector shared by cubes 2-4,
another by cubes 7-9, and a default for the rest.

### Special Pan Camera Levels

8 levels have the player starting "on something" requiring a different intro camera:

```
221, 222, 231, 232, 331, 332, 523, 524
```

These correspond to carrier-based missions where the Battle Engine starts on a moving platform.

---

## What IS Saved (in CCareer, NOT Engine)

In the Steam build analyzed for this repo, these settings map to the CCareer-region offsets below (verified against [onslaught-decomp](https://github.com/dlprentice/onslaught-decomp) `src/Career.h:217-223`, `src/Career.cpp:221-225`, `src/BattleEngine.cpp:1117-1175`, and `src/Player.cpp:329-337`):

| Setting | CCareer offset (file offset = +2) | Type | Default |
|---------|--------|------|---------|
| `mSoundVolume` | 0x248C | float (raw IEEE-754) | 0.8f |
| `mMusicVolume` | 0x2490 | float (raw IEEE-754) | 0.9f |
| Player 1 god flag, `CCareer::mIsGod[0]` | 0x2494 | int/bool (raw 0/1 observed) | 0 |
| Player 2 god flag, `CCareer::mIsGod[1]` | 0x2498 | int/bool (0 in the tracked gold save) | 0 |
| Invert Y (Flight/Jet), players 1 and 2 (`mInvertJetYAxis[2]`) | 0x249C | int/bool array[2] (Steam: `0=Off`, non-zero=On; read in `CPlayer::ReceiveButtonAction` `0x004d3110` at `0x004d31d3` when `IsWalkerOnGroundOrObject()` is false) | 0 |
| Invert Y (Walker / mouse-look), players 1 and 2 (`mInvertYAxis[2]`) | 0x24A4 | int/bool array[2] (Steam: `0=Off`, non-zero=On; read in `CBattleEngine::UpdateMouseLookAngles` `0x00407540` and in `CPlayer::ReceiveButtonAction` `0x004d3110` at `0x004d31d3` when `IsWalkerOnGroundOrObject()` is true) | 0 |

**Note**: These are `CCareer` members, not `CEngine` members. In the retail `.bes` file, CCareer bytes begin at `file + 2` (true dword view), so file offsets are `file_off = 0x0002 + career_off`. The historical 4-byte-aligned view can make small ints *appear* shifted (`0x00010000`), but that is a misaligned view.

---

## What is NOT Saved (Runtime-Only)

The PC save layout in [saves/career-save-format-semantics.md](../../../saves/career-save-format-semantics.md) has no field for these engine values, and no save document describes one:

- Debug draw flags
- Camera positions/orientations
- Viewport configurations
- Screen blur state

Gamma settings, reflection toggles, water-reflection quality and terrain LOD are not on this list. No save document mentions gamma or reflection settings, and the options tail stores the landscape and mesh LOD values (see [the options tail](../../../saves/career-save-format-semantics.md#the-0x56-byte-options-tail)).

---

## Relevance to Save Editing

**Indirectly useful.** The engine/system view confirms:

1. **Visual/render option globals are serialized** in options entries + tail (`0x24BE..end`; see [the options tail](../../../saves/career-save-format-semantics.md#the-0x56-byte-options-tail)), but `.bes` load (`CCareer::Load(..., flag=1)`) does not apply that block immediately.
2. **VIEWPOINTS=2 explains per-player array shapes** in internal/source classes.
3. **Audio settings ARE saved** as `CCareer` members, not `CEngine` state.

### Architecture Insight

Understanding the engine helps explain:
- Where the graphics settings are: in the options tail (see [the options tail](../../../saves/career-save-format-semantics.md#the-0x56-byte-options-tail)), not in a separate graphics section
- Why audio volume IS saved (it's career progression metadata)
- Why god mode is per-player (split-screen multiplayer support)

The engine is important for understanding the game's architecture. Its own state is not a field of the `.bes` layout, although the graphics values that configure it are stored in the options tail.

---

## DirectX 8 Framework (internal source lineage)

The pinned internal source targets DirectX 8 (2000-era API). The **shipped retail
Steam `BEA.exe` does not** — it imports `d3d9.dll`. See
[`../../render/d3d-default-render-state-block.md`](../../render/d3d-default-render-state-block.md)
section 2.

- **MEASURED (retail):** `BEA.exe.original.backup`, SHA-256
  `74154bfa…7750`, 2,506,752 bytes
  (`<maintainer evidence>/safe-copy-bea-pristine/`, read-only) contains `d3d9.dll` ×2 and
  `d3d9d.dll` ×1 and **zero** occurrences of `d3d8.dll`. Re-read on 2026-07-28; the live installed `BEA.exe` was not read, because it
  is deliberately patched. The vtable displacement evidence
  (`SetRenderState` at +0x0E4, and a `SetSamplerState` at +0x114 that D3D8 does
  not have at all) is in the binary-analysis note cited above and indexed from
  [`static-findings-index.md`](../../static-findings-index.md).
- **SOURCE (pinned drop):** genuinely D3D8 — `ltshell.h:168-169`
  (`LPDIRECT3DDEVICE8`), `d3dapp.h:154-155` (`LPDIRECT3D8` /
  `LPDIRECT3DDEVICE8`).

The feature bullets below describe the pinned source's D3D8 usage. The
equivalent D3D8 statement in
[`../engine-singletons.md`](../engine-singletons.md)
is explicitly scoped to `ltshell.h`.

### Rendering Features (as written in the pinned D3D8 source)

- Fixed-function pipeline (pre-shader model 2.0)
- Optional vertex shader support (GeForce 3+)
- Stencil buffer for effects (shadows disabled)
- Render-to-texture for water reflections
- Screen capture for blur effects

### Hardware Requirements

**Target GPU**: GeForce 3 (first GPU with programmable vertex shaders)

From `PCPlatform.cpp`:
```cpp
if (!mGeforce3) {
    LT.ForceToWindow();  // Fallback to windowed mode
    if (!PLATFORM.Ask("This game only runs on GeForce 3 cards.\n"
                      "Press OK if you have a GeForce 3 card installed."))
        exit(1);
}
```

Non-GeForce 3 systems trigger a warning and may run in degraded mode.

---

## Camera System

8 camera types for different gameplay situations (from `Camera.cpp/h`):

| Camera Type | Purpose |
|-------------|---------|
| `CThingCamera` | Base thing-following camera |
| `CThing3rdPersonCamera` | Standard gameplay camera |
| `CViewPointCamera` | Fixed viewpoint |
| `CPanCamera` | Panning shots (carrier intros) |
| `CMovieCamera` | Cutscene camera |
| `CControllableCamera` | Player-controlled free camera (debug) |
| `CGenericCamera` | Generic purpose |
| `CInterpolatedCamera` | Smooth transitions |

### Split-Screen Aspect Ratios

- **Multiplayer**: 0.5 (half screen per player)
- **Single-player**: 0.75 (full screen with HUD)

### Spline Paths

Cameras can follow spline-based paths for cinematic sequences (mission intros, cutscenes).

---

## Developer Notes

**Developer Initials Found** (in Camera.cpp, DXEngine.cpp):
- **JCL** - Unknown developer (memory manager, floating-point concerns)
- **led** - Unknown developer (camera code)
- **kempy** - Unknown team member (skybox named "kempy cube")

**Typos Preserved**:
- "Horible hack" (should be "Horrible") - DXEngine.cpp
- `BUTTON_CAMERA_MOVE_FORAWRD` (should be FORWARD) - Controller.h

---

## Internal Editor Infrastructure (EditorD3DApp)

D3D8 application framework for internal editor tools. Based on Microsoft D3D8 SDK framework (copyright 1998-2000).

### Purpose

This class provides the application shell for Lost Toys internal development tools:
- Model Viewer
- Cutscene Editor
- Particle Editor

These tools were used during development but stripped from the retail build.

### Key Constants

`EditorD3DApp.h` and `EditorD3DApp.cpp` set the default creation window size (`m_dwCreationWidth = 640`, `m_dwCreationHeight = 480`, `EditorD3DApp.cpp:58-59`) and define the D3D8 sample error/message constants (`APPMSGTYPE` and `D3DAPPERR_*`, `EditorD3DApp.h:19-32`) plus adapter/device/mode array bounds (`10` adapters, `5` devices per adapter, `150` modes per device, `EditorD3DApp.h:68,92,119`).

The shell state-cache and joypad constants below are defined in **`ltshell.h`** (for `PCLTShell`, which derives from `CEditorD3DApp` under `EDITORBUILD2`; see [`engine-singletons.md`](../engine-singletons.md)), **not** in `EditorD3DApp.h` or `EditorD3DApp.cpp`:

| Constant | Value | Defined in | Purpose |
|----------|-------|------------|---------|
| `N_RENDERSTATES` | 172 | `ltshell.h:48` | Number of D3D render states tracked by `PCLTShell` |
| `N_TEXTURESTAGESTATES` | 30 | `ltshell.h:49` | Texture stage state count tracked by `PCLTShell` |
| `MAX_JOYPADS` | 4 | `ltshell.h:10` | Maximum gamepad support in `PCLTShell` |
| Default resolution | 640x480 | `EditorD3DApp.cpp:58-59` | Initial window size (`m_dwCreationWidth`/`m_dwCreationHeight`) |

### Internal Development Tools

**Guarded by `DEV_VERSION` define:**

| Tool | CLI Flag | Purpose |
|------|----------|---------|
| Model Viewer | `-modelviewer` | View and inspect 3D models |
| Cutscene Editor | `-cutsceneeditor` | Edit cinematic sequences |
| Particle Editor | (PARTICLE_ED define) | Particle effect authoring |

### Build Configuration Defines

| Define | Purpose |
|--------|---------|
| `EDITORBUILD` | MFC-based level editor build (checked in `ltshell.cpp:469`, etc.) |
| `EDITORBUILD2` | D3D-based editor tools build (`PCLTShell` inherits `CEditorD3DApp`, `ltshell.h:52-55`) |
| `DEV_VERSION` | Enable developer features |
| `LT_DEBUG` | Lost Toys debug mode (defined in `ltshell.h:13,16`) |

### Video Capture System

Built-in screen recording via `CCAPTURE` class:

| Menu Command | Purpose |
|--------------|---------|
| `IDM_CAPTURESTART` | Begin video capture |
| `IDM_STOPCAPTURE` | End video capture |

### Debug Features

| Feature | Description |
|---------|-------------|
| Exception handler | Source builds contain symbolic stack-reporting code; the measured retail handler only opens/truncates `OnslaughtException.txt` and returns, with no stack walk or symbols |
| Console command | `cg_whatami` - identity/debug info |
| Screen capture | Saves to `grabs\scrNNNN.tga` (sequential numbering) |

---

## Files Analyzed

| File | Purpose |
|------|---------|
| `engine.cpp` | Base engine implementation |
| `engine.h` | CEngine class definition, VIEWPOINTS constant |
| `DXEngine.cpp` | DirectX-specific rendering (PC/Xbox) |
| `DXEngine.h` | CDXEngine class definition |
| `PCEngine.cpp` | PC-specific rendering extensions |
| `PCEngine.h` | CPCEngine class definition, debug flags |
| `Camera.cpp` | Camera system implementation |
| `Camera.h` | Camera types, spline paths |
| `EditorD3DApp.cpp` | Editor application implementation |
| `EditorD3DApp.h` | `CEditorD3DApp` class definition, D3D8 adapter/device/mode structs, `APPMSGTYPE`, and `D3DAPPERR_*` codes (`N_RENDERSTATES`/`N_TEXTURESTAGESTATES`/`MAX_JOYPADS` are in `ltshell.h`) |

---

## See Also

- [platform-system.md](platform-system.md) - Platform abstraction layer
- [../gameplay/game-system.md](../gameplay/game-system.md) - Game loop integration
- [../../../saves/save-format.md](../../../saves/save-format.md) - Audio settings in save files
