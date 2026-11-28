# Onslaught Engine Singletons Reference

Status: active — quick reference for engine singleton and subsystem ownership

Last updated: 2026-11-28 (corrected SYSTEM/CSystem header to absent System.h / onslaught-decomp src/System.h, window title expression to ToTCHAR("Battle Engine Aquila") per ltshell.cpp:786, and PCLTShell::MainLoop signature/guard to int PCLTShell::MainLoop() with if (SYSTEM.Init()) per ltshell.cpp:541-576; earlier: corrected CDXEngine render signatures/ownership, TREES.Render() line citation DXEngine.cpp:855, and removed fabricated singletons IMPOSTER, SKY, and WATER_REFLECTION against DXEngine.h/cpp; earlier: 2026-11-06 pin and clone command added to the 2026-07-28 correction; Source line removed)

Summary: Engine singleton and subsystem ownership lookup.

This document provides detailed reference for the global singleton instances used throughout the Onslaught engine.

## PLATFORM (CPCPlatform)

**Header:** `PCPlatform.h` (include via `Platform.h`)

The platform abstraction singleton. Provides unified interface for platform-specific functionality.

### Key Methods

**Rendering:**
- `BeginScene()` / `EndScene()` - Frame rendering brackets
- `DeviceFlip(BOOL in_game)` - Present backbuffer
- `ClearScreen(DWORD col)` - Clear render target
- `SetViewport(CViewport *vp)` - Set rendering viewport

**Display:**
- `GetScreenWidth()` / `GetScreenHeight()` - Render target dimensions
- `GetWindowWidth()` / `GetWindowHeight()` - Window dimensions
- `MakeD3DViewport(D3DVIEWPORT8 *out, CViewport *in)` - Convert viewport

**Input:**
- `UpdateJoystick(int joypad)` - Poll controller
- `KeyOn(SINT c)` - Key held down
- `KeyOnce(SINT c)` - Key just pressed
- `FlushInputBuffers()` - Clear input state
- `SetKeytrap(pKeyTrapper trap)` - Set key callback

**Timing:**
- `GetFPS()` - Current frame rate
- `GetSysTimeFloat()` - System time via QueryPerformanceCounter

**Fonts:**
- `Font()` - Normal font
- `DebugFont()` - Debug font
- `SmallFont()` - Small font
- `TitleFont()` - Title font

**Rumble:**
- `TriggerRumble(int pad)` - Trigger force feedback
- `SetRumbleEnabled(BOOL aRumble)` - Enable/disable rumble

**Settings:**
- `SetRegKey(char *keyname, char *value)` - Write registry
- `GetRegKey(char *keyname, char *value)` - Read registry

**GPU Detection:**
- `IsGeforce3()` - Check for GeForce 3 hardware
- `SetGeforce3(BOOL f)` - Set GPU flag
- `SetVertexShadersEnabled(BOOL aShaders)` - Toggle vertex shaders

---

## LT (PCLTShell)

**Header:** `ltshell.h`

The DirectX 8 shell singleton. Inherits from `CD3DApplication` (D3D8 framework class). Manages the D3D device and low-level rendering state.

### Key Members

**D3D Objects:**
- `m_pd3dDevice` - IDirect3DDevice8 pointer
- `m_pD3D` - IDirect3D8 pointer

**Render State Caching:**
```cpp
// references/Onslaught/ltshell.h:48-49, 59-60
#define N_RENDERSTATES        172
#define N_TEXTURESTAGESTATES   30

static DWORD mRenderStates[N_RENDERSTATES];
static DWORD mTextureStageStates[8][N_TEXTURESTAGESTATES];
```

### Key Methods

**Cached State Setters:**
- `SRS(D3DRENDERSTATETYPE state, DWORD value)` - Cached SetRenderState (`ltshell.h:175`)
- `STS(DWORD stage, D3DTEXTURESTAGESTATETYPE type, DWORD val)` - Cached SetTextureStageState (`ltshell.h:190`)
- `D3D_SetVertexShaderConstant(DWORD Register, CONST void* pConstantData, DWORD ConstantCount)` - Vertex shader constant wrapper (`ltshell.h:256`)

**Display:**
- `m_dwCreationWidth` / `m_dwCreationHeight` - Window dimensions (`d3dapp.h:175-176`)

**GPU:**
- `IsThisAGeForce3()` - Detect GeForce 3 hardware (declared `ltshell.h:331`, defined `ltshell.cpp:1742`)

**CORRECTED 2026-07-28 — six identifiers in this section did not exist.**

`grep -rn 'mRenderStateCache\|mTextureStageStateCache\|CheckForGeforce3\|SVSS\|STSS' references/Onslaught/`
returns **zero hits**, and neither `GetWidth` nor `GetHeight` is declared in
`ltshell.h` or `d3dapp.h`.

That grep runs over Stuart Gillam's published source at commit `c3d8ac4` of the public reference fork [dlprentice/Onslaught](https://github.com/dlprentice/Onslaught), a fork of [stuart73/Onslaught](https://github.com/stuart73/Onslaught). This repository does not contain that source. To repeat the check, run `git clone https://github.com/dlprentice/Onslaught`, then `git -C Onslaught checkout c3d8ac4`, and run the grep over that clone.

The withdrawn text is quoted in full below so that a
reader who memorised any of it can tell it was corrected rather than lost, and so
that nobody wastes time grepping for a name this document invented:

| Withdrawn (did not exist) | Real declaration |
| --- | --- |
| `DWORD mRenderStateCache[256];` | `static DWORD mRenderStates[N_RENDERSTATES];` — `ltshell.h:59`, bound 172 not 256 |
| `DWORD mTextureStageStateCache[8][32];` | `static DWORD mTextureStageStates[8][N_TEXTURESTAGESTATES];` — `ltshell.h:60`, second bound 30 not 32 |
| `STSS(int s, D3DTEXTURESTAGESTATETYPE rs, DWORD v)` | `STS(DWORD stage, D3DTEXTURESTAGESTATETYPE type, DWORD val)` — `ltshell.h:190` |
| `SVSS(UINT reg, CONST void* data)` | `D3D_SetVertexShaderConstant(DWORD, CONST void*, DWORD)` — `ltshell.h:256`, three parameters not two |
| `CheckForGeforce3()` | `BOOL IsThisAGeForce3();` — `ltshell.h:331`, `ltshell.cpp:1742` |
| `GetWidth()` / `GetHeight()` | no such members; use `m_dwCreationWidth` / `m_dwCreationHeight` (`d3dapp.h:175-176`) |

**Unchanged:** `SRS` was and remains real (`ltshell.h:175`), as are
`m_pd3dDevice` / `m_pD3D` (`d3dapp.h:154-155`) and `m_dwCreationWidth` /
`m_dwCreationHeight` (`d3dapp.h:175-176`). Only the six rows above were wrong. Note
also that the "Inherits from `CD3DApplication`" line above is conditional in
source: `ltshell.h:52-56` selects `CD3DApplication` normally and
`CEditorD3DApp` under `EDITORBUILD2`.

### Window Title

The window title is set to `"Battle Engine Aquila"` (`ltshell.cpp:786`; `onslaught-decomp` `src/ltshell.cpp:937`):
```cpp
m_strWindowTitle = ToTCHAR("Battle Engine Aquila");
```

---

## ENGINE (CDXEngine)

**Header:** `DXEngine.h`

The rendering engine singleton. Handles per-viewpoint scene rendering (`DXEngine.h:75-78`, `DXEngine.cpp:375,637,1279`).

### Key Methods

**Rendering Pipeline:**
- `HRESULT PreRender(CViewport *viewport)` - Pre-render setup, imposter preparation (`CIMPOSTER::MakeReady`), and frame start (`DXEngine.h:76`, `DXEngine.cpp:375`)
- `HRESULT Render(int viewpoint)` - Main render for one split-screen player viewpoint (`viewpoint` is passed to `SelectViewpoint(viewpoint)`, not a reflection/main pass index; `DXEngine.h:77`, `DXEngine.cpp:637,672`)
- `HRESULT PostRender(CViewport *viewport)` - Post-render effects (including motion blur) and HUD/debug overlays (`DXEngine.h:78`, `DXEngine.cpp:1279`)

**Scene Elements and Subsystem Calls:**
- `HRESULT RenderLandscape()` - Declared on `CDXEngine` (`DXEngine.h:75`); `Render(int viewpoint)` dispatches terrain via `mLandscape->Render(mGamut, viewpoint)`, skybox via `mKempyCube->Render()`, world objects via `WORLD.Render(...)`, trees via `TREES.Render()`, imposters via static `CIMPOSTER::RenderAllImposters()` (`DXEngine.cpp:850`), water via `mWater`, and particles via `PARTICLE_MANAGER.RenderOther()` (`DXEngine.cpp:1080`)
- Shadow passes belong to `SHADOWS` (`SHADOWS.RenderTextures()`, `SHADOWS.RenderLandscapeShadows()`, `SHADOWS.DrawAllBlobShadows()`, and commented-out `SHADOWS.RenderObjectShadows()`; `DXEngine.cpp:720,798,888,895`), not `CDXEngine`
- `RenderParticles()` is a method of `CDXFrontEnd` / `CPCFrontEnd` (`DXFrontend.h:13`, `PCFrontend.h:15`), not `CDXEngine`

**Screen Effects:**
- `TriggerScreenCapture()` / `TriggerPartialScreenCapture(int top, int bottom)` - Flag the backbuffer grab into `mScreenTexture` (`DXEngine.h:61-62`; `mCaptureScreen` is consumed during `Render()`)
- `SetBlurAlpha(int a, bool thisframe)` - Controls motion blur applied in `PostRender()` (`DXEngine.h:63`)

---

## SYSTEM (CSystem)

**Header:** `System.h` (included at `ltshell.cpp:7`; absent from the pinned source drop — neither pinned `game.h` nor `onslaught-decomp` `src/game.h` declares `CSystem`/`SYSTEM`, and `onslaught-decomp` defines `class CSystem` and `extern CSystem SYSTEM;` in `src/System.h:7-17`)

The game system controller singleton. Manages the main game loop lifecycle.

### Key Methods

- `BOOL Init()` - Initialize game systems
- `SINT Run()` - Main game loop
- `void Shutdown()` - Clean up resources

### Main Loop Location

In `ltshell.cpp:541-576` (`PCLTShell::MainLoop` returns `int` and guards `Run()`/`Shutdown()` on `SYSTEM.Init()` at lines `545-554`):

```cpp
int PCLTShell::MainLoop()
{
    if (SYSTEM.Init())
    {
        // console command/heap setup omitted
        SYSTEM.Run();      // Contains the actual game loop
        SYSTEM.Shutdown();
        Cleanup3DEnvironment();
    }
    // ...
}
```

---

## MEM_MANAGER (CDXMemoryManager)

**Header:** `DXMemoryManager.h`

The memory management singleton. Provides typed heap allocation.

### Key Methods

**Allocation:**
- `Alloc(UINT size, EMemoryType type, char* file, UINT line)` - Allocate memory
- `ReAlloc(void* mem, UINT size)` - Reallocate
- `Free(void* mem)` - Deallocate
- `FreeAll(EMemoryType type)` - Free all of a type

**Heap Access:**
- `GetDefaultHeap()` - Main heap
- `GetThingHeap()` - Entity heap

**Thing Heap Status:**
- `IsThingHeapNearlyFull()` - Check < 200KB free
- `IsThingHeapFull()` - Check < 10KB free

**Statistics:**
- `GetDefaultHeapSize()` / `GetDefaultUsedSize()` / `GetDefaultPeakSize()`
- `OutputStats(char* filename)` - Write stats to file
- `PrintStats()` - Console output
- `LogDebugStats()` - Debug logging
- `CalcAndShowDeltas()` - Show allocation changes

**Validation:**
- `Validate()` - Check heap integrity
- `DoesExist(void* mem)` - Verify allocation

---

## Related Singletons (Referenced in Code)

These singletons appear in `DXEngine.cpp`'s rendering pipeline, though their headers are not all in the pinned source drop (note: imposters use static `CIMPOSTER::RenderAllImposters()` rather than a singleton, skybox rendering uses `mKempyCube->Render()`, and water reflections use `CDXEngine::mRenderReflections` / `mTextureReflections`):

| Singleton | Purpose |
|-----------|---------|
| `SHADOWS` | Shadow texture, landscape shadow, and blob-shadow rendering (`DXEngine.cpp:720,798,895`) |
| `WORLD` | World object rendering (`WORLD.Render(...)`, `DXEngine.cpp:837`) |
| `TREES` | Fast tree rendering (`TREES.Render()`, `DXEngine.cpp:855`) |
| `PARTICLE_MANAGER` | In-game particle system (`PARTICLE_MANAGER.RenderOther()`, `DXEngine.cpp:1080`) |
| `RENDERINFO` | World/view/projection matrix setup (`RENDERINFO.SetProjection(...)`, `DXEngine.cpp:779`) |

---

## Usage Pattern

Singletons are accessed directly by name throughout the codebase:

```cpp
// Platform operations
PLATFORM.BeginScene();
PLATFORM.ClearScreen(0x00000000);

// Memory allocation
void* ptr = MEM_MANAGER.Alloc(1024, MT_THING, __FILE__, __LINE__);

// Rendering (viewpoint 0 = player 1)
ENGINE.PreRender(viewport);
ENGINE.Render(0);
ENGINE.PostRender(viewport);

// D3D state
LT.SRS(D3DRS_ZENABLE, TRUE);
```
