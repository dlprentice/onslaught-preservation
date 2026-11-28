# DXFrontEndVideo.cpp - Function Mappings

Status: active — static function map
Last updated: 2026-11-28 (corrected CWaitingThread caller list to CBinkOpenThread/COggLoader/CXBOXAsyncCache instead of Bink voice queue pumping or mission object-code async loading; corrected BinkOpenDirectSound parameter to IDirectSound* cast to U32; corrected CDXFrontEndVideo::Open preload/sound_track parameter labels, InitVideo MaxTextureWidth/MaxTextureHeight cap, and ENGINE.GetDefaultTexture()->GetTexture() fallback; fixed USE_32_BIT_FMV address 0x0089ca54, sBinkOpenThread char[260] fields, CDXGame primary vtable wording, RTTI-confirmed DeviceObject/CFrontEndVideo bases, CWaitingThread base methods, and pre-decomp function names; fixed 0x005e5084/0x005e5078 vtable overruns per onslaught-decomp; earlier: 2026-11-06 names follow the published function table; return values, fade-alpha field and base-class label corrected; earlier: reconstructed code and research-campaign records removed)
Summary: front-end Bink video playback: the `CDXFrontEndVideo` object, its double-buffered textures, open,
update and render, and the neighbouring `CDXGame` and `CBinkOpenThread` entries that used to be mistaken for
its base class.
Evidence: MEASURED — static decode of the named specimen's instructions and RTTI (`onslaught-decomp` `config/classes.tsv` confirms `DeviceObject@0x0` and `CFrontEndVideo@0x8` bases) for addresses, offsets, vtable slots and call sites; complete runtime Bink, scheduling and Direct3D behaviour remain UNKNOWN.
Specimen: pristine `BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750` (the default named in the [README](../../README.md#how-to-read-a-finding); this page names no binary of its own).

> DirectX front-end video playback using the Bink library. Debug source path string for
> `DXFrontEndVideo.cpp`: `0x00650744`.

## Overview

This file implements video playback for the front-end/menu system using the RAD Game Tools Bink video library. It handles FMV (Full Motion Video) playback for cutscenes and intro videos displayed during menus.

**Class Hierarchy (RTTI-confirmed in `onslaught-decomp` `config/classes.tsv`):**
```
DeviceObject (+0x00)   CFrontEndVideo (+0x08)
        \                    /
         +-- CDXFrontEndVideo (DirectX implementation, 0x30 bytes)
```

## Class Structure

### CDXFrontEndVideo

**Vtable:** 0x005e5084

| Offset | Member | Type | Description |
|--------|--------|------|-------------|
| 0x00 | vtable | ptr | Virtual function table (`DeviceObject` base at `+0x00`) |
| 0x04 | mNext | DeviceObject* | Next `DeviceObject` in the shell's device-object list |
| 0x08 | mBink | HBINK | Bink video handle (`CFrontEndVideo` subobject begins at `+0x08`) |
| 0x0C | mTextures[0] | CUMTexture* | Double-buffered texture 0 |
| 0x10 | mTextures[1] | CUMTexture* | Double-buffered texture 1 |
| 0x14 | mCurrentTexture | int | Current texture index (0 or 1) |
| 0x18 | mFrameDecoded | BOOL | Frame decoded (`BinkDoFrame`) and ready |
| 0x1C | mFrameCopied | BOOL | Frame copied to texture |
| 0x20 | mWidth | int | Video/texture width |
| 0x24 | mHeight | int | Video/texture height |
| 0x28 | mSoundTrack | int | Bink sound track index |
| 0x2C | mFadeAlpha | int | Fade-in alpha (0-255) |

### CFrontEndVideo (Base Class)

Earlier notes overclaimed the base-class constructor and destructor. RTTI resolves vtable `0x005e5078` to
`CBinkOpenThread`, not `CFrontEndVideo`, and `0x005e509c` to `CDXGame`. The `CFrontEndVideo` base lifecycle
is still unrecovered; do not use `0x00541f10`, `0x00541f30` or `0x00541120` as evidence about it.

Slot 2 of `CDXGame`'s separate vtable at `0x005e509c` is `CGame__Shutdown` (`0x0046c990`), matching `CGame::Shutdown` in the source (earlier notes mistook `0x005e509c` as a continuation of `CDXFrontEndVideo`'s vtable).

---

## How the FMV wrapper embeds it

`CDXFMV__ctor` (`0x0053f0f0`) constructs an embedded `CDXFrontEndVideo` at `this+0x10` after installing
the base `CFMV` vtable and before installing the `CDXFMV` vtable; `CDXFMV__dtor` (`0x0053f0a0`) tears that object
down before `CMonitor__Shutdown(this)`. This links the `DXFMV.CPP` wrapper to this file's video object
statically only.

## The CDXFrontEndVideo cluster (0x00541200-0x00541d30)

Vtable `0x005e5084` slot 0 is `CDXFrontEndVideo__scalar_deleting_dtor`, a `RET 0x4` delete-flag wrapper that
conditionally frees the object and returns it. The cluster covers construction, the default-size fallback,
open, init and close, the width and height accessors, render and update. Its callers include
`CFrontEnd__ctor`/`Init`/`Shutdown`/`Process`, `CDXFMV__ctor`, `CFEPCommon__Init`/`StartVideo`/`StopVideo`/`Shutdown`/`RenderVideoBackground`,
`CFEPBriefing` and the `CDXFMV` call sites.

`CDXFrontEndVideo__Render` uses two byte-flag helpers: `CWarnOnce__ctor` (`0x00441e20`)
writes zero to the byte at ECX, and `CWarnOnce__Warn` (`0x00441e30`) reads the old
low byte at `[ECX]`, writes `1` and returns the old value in `AL`.

Runtime Bink playback, asynchronous scheduling, Direct3D texture upload, the visible front-end video and the
complete class layouts remain open.

---

## Functions

Function names follow onslaught-decomp's published function table (`config/functions.tsv` at 76e277d) where that table carries the cited address. Names the table does not carry are not checked against it here; they are cited from the decompilation notes, which are not yet published.

### CDXFrontEndVideo::ctor (Constructor)
| Property | Value |
|----------|-------|
| Address | 0x00541200 |
| Name | `CDXFrontEndVideo__ctor` |
| Interface | Receiver in ECX; no stack arguments; returns nothing |
| Returns | void |

**Purpose:** Initializes a CDXFrontEndVideo instance. Sets up vtable and zeroes member variables.

**Key Operations:**
- Sets vtable to 0x005e5084
- Clears Bink handle (this+0x08 = 0)
- Clears texture pointers (this+0x0C, this+0x10 = 0)
- Initializes the fade alpha (this+0x2C = 0)

---

### CDXFrontEndVideo Scalar Deleting Destructor
| Property | Value |
|----------|-------|
| Address | 0x00541220 |
| Name | `CDXFrontEndVideo__scalar_deleting_dtor` |
| Interface | Member with the receiver in ECX; takes `delete_flags` (byte); returns a pointer |
| Returns | this |

**Purpose:** Scalar deleting destructor wrapper. Vtable `0x005e5084` slot 0 points here; `RET 0x4` proves one stack argument after `this`, and the body conditionally frees memory when `delete_flags & 1` is set.

---

### CDXFrontEndVideo::Init
| Property | Value |
|----------|-------|
| Address | 0x00541240 |
| Name | `CDXFrontEndVideo__Init` |
| Interface | Receiver in ECX; no stack arguments; returns an int |
| Returns | 1 (always) |

**Purpose:** Sets default video dimensions to 512x512.

**Key Operations:** stores 512 (`0x200`) in both the width and the height field and returns 1.

---

### CDXFrontEndVideo::Shutdown
| Property | Value |
|----------|-------|
| Address | 0x00541260 |
| Name | `CDXFrontEndVideo__Shutdown` |
| Interface | Receiver in ECX; no stack arguments; returns nothing |
| Returns | void |

**Purpose:** Closes the video and releases the Bink handle.

**Key Operations:**
- Calls CloseVideo() to release resources
- Clears Bink handle (this+0x08 = 0)

---

### CDXFrontEndVideo::Open
| Property | Value |
|----------|-------|
| Address | 0x005412e0 |
| Name | `CDXFrontEndVideo__Open` |
| Interface | Member with the receiver in ECX; takes `video_path` (string), `fallback_width` (int), `fallback_height` (int), `preload` (BOOL), `async_open` (BOOL), `sound_track` (int); returns nothing |
| Returns | void |

**Purpose:** Opens a video file for playback using the Bink library.

**Key Operations:**
- Calls `RADSetMemory` to configure memory allocation
- Stores dimensions (`this+0x20`, `this+0x24`) and sound track (`mSoundTrack` at `this+0x28`)
- If async and the worker thread is already busy, queues `sPendingName`, `sPendingPreload`, and `sPendingSoundTrack` and returns
- Copies filename to `sBinkOpenThread.mFileName` / `mName` and sets `mPreload` and `mSoundTrack` before starting async or sync open
- Calls `InitVideo()` for synchronous loading

**Related Strings:**
- Uses global filename buffer at 0x008a9834
- Uses backup filename buffer at 0x008a9938

---

### CDXFrontEndVideo::InitVideo
| Property | Value |
|----------|-------|
| Address | 0x00541430 |
| Name | `CDXFrontEndVideo__InitVideo` |
| Interface | Receiver in ECX; no stack arguments; returns nothing |
| Returns | void |

**Purpose:** Initializes video playback after file is opened. Creates textures and prepares first frame.

**Key Operations:**
- Gets Bink handle from global (0x008a9830)
- On failure: prints "failed to find file", triggers error handling
- Calls BinkDoFrame, BinkNextFrame to prepare first frame
- Allocates 2 `CUMTexture` objects for double buffering (via `CDXMemoryManager__Alloc` `0x005490e0` and `CUMTexture__ctor` `0x004f79d0`)
- Calculates power-of-2 texture dimensions (min 128, doubled to cover the Bink frame, then halved until within `LT.m_d3dCaps.MaxTextureWidth` and `MaxTextureHeight`)
- Configures each texture through `CUMTexture__Init` (`0x004f7ab0`) with the selected size, mode 4 when `USE_32_BIT_FMV.mValue` (`0x0089ca54`, field `+0x0c` of `USE_32_BIT_FMV` at `0x0089ca48`) is nonzero or 5 when zero, and 1 mip level
- Sets `mFrameDecoded = TRUE`, `mFrameCopied = FALSE`

The `CUMTexture` allocation and configuration evidence is static; it does not prove runtime Bink texture upload or GPU behaviour.

**Bink API Calls:**
- `_BinkDoFrame_4(hBink)` - Decode current frame
- `_BinkNextFrame_4(hBink)` - Advance to next frame

**Error Strings:**
- "failed to find file" (0x0065076c)
- "couldn't create UMTex %d" (0x00650728)

---

### CDXFrontEndVideo::CloseVideo
| Property | Value |
|----------|-------|
| Address | 0x00541650 |
| Name | `CDXFrontEndVideo__CloseVideo` |
| Interface | Receiver in ECX; no stack arguments; returns nothing |
| Returns | void |

**Purpose:** Closes video and releases all resources.

**Key Operations:**
- Prints "Closing FMV\n"
- Waits for async open thread if running ("Waiting for open thread")
- Releases both texture objects
- Gets playback summary via BinkGetSummary
- Prints stats: "%i frames played, %i frames skipped (%i%%)"
- Calls BinkClose to release handle
- Clears Bink handle (this+0x08 = 0)
- Prints "done."

**Bink API Calls:**
- `_BinkGetSummary_8(hBink, summary)` - Get playback statistics
- `_BinkClose_4(hBink)` - Close video handle

---

### CDXFrontEndVideo::GetWidth
| Property | Value |
|----------|-------|
| Address | 0x00541770 |
| Name | `CDXFrontEndVideo__GetWidth` |
| Interface | Receiver in ECX; no stack arguments; returns an int |
| Returns | Video width |

**Purpose:** Returns the video width: the Bink handle's width field (offset `0x00`) when a handle is open,
otherwise the cached width.

---

### CDXFrontEndVideo::GetHeight
| Property | Value |
|----------|-------|
| Address | 0x00541780 |
| Name | `CDXFrontEndVideo__GetHeight` |
| Interface | Receiver in ECX; no stack arguments; returns an int |
| Returns | Video height |

**Purpose:** Returns the video height: the Bink handle's height field (offset `0x04`) when a handle is open,
otherwise the cached height.

---

### CDXFrontEndVideo::Render
| Property | Value |
|----------|-------|
| Address | 0x00541790 |
| Name | `CDXFrontEndVideo__Render` |
| Interface | Member with the receiver in ECX; takes `x` (float), `y` (float), `z` (float), `scale_x` (float), `scale_y` (float), `packed_argb` (unsigned int), `centered` (int); returns an int |
| Returns | 1 (always) |

**Purpose:** Renders the current video frame as a textured quad.

**Key Operations:**
- Handles async file loading completion
- Decodes next frame via BinkDoFrame/BinkNextFrame
- Double-buffer texture management (toggles between textures 0 and 1)
- Locks texture, copies frame via BinkCopyToBuffer
- Handles fade-in animation (m_nFadeAlpha increments by 0x11 per frame)
- Applies color modulation based on fade alpha
- Sets up D3D render states and draws quad primitive

**Bink API Calls:**
- `_BinkDoFrame_4(hBink)` - Decode frame
- `_BinkNextFrame_4(hBink)` - Advance frame
- `_BinkCopyToBuffer_28(hBink, dest, pitch, height, x, y, flags)` - Copy to texture

**Error Strings:**
- "Failed lock" (0x0065080c)
- "DXFEV: LockRect failed: %s" (0x006507f0)

---

### CDXFrontEndVideo::NextFrame
| Property | Value |
|----------|-------|
| Address | 0x00541d30 |
| Name | `CDXFrontEndVideo__NextFrame` |
| Interface | Member with the receiver in ECX; takes `wait_for_frame` (byte); returns an int |
| Returns | 0 when playing or when no video is loaded; 1 when finished; -1 when waiting |

**Purpose:** Updates video playback state, checks for completion.

**Key Operations:**
- Returns 0 if no video loaded
- Calls BinkWait to check if frame ready
- If waitForFrame and not ready, returns -1
- Advances frame if needed via BinkDoFrame/BinkNextFrame
- Checks completion by comparing current frame to total frames
- Returns 1 when video is complete

**Bink API Calls:**
- `_BinkWait_4(hBink)` - Check if ready for next frame
- `_BinkDoFrame_4(hBink)` - Decode frame
- `_BinkNextFrame_4(hBink)` - Advance frame

**Completion check:** returns 1 when the Bink handle's current-frame and total-frame fields (offsets
`0x08` and `0x0C`) are equal, otherwise 0.

---

### CDXGame::ctor (Owner Correction)
| Property | Value |
|----------|-------|
| Address | 0x00541f10 |
| Name | CDXGame__ctor |
| Interface | Receiver in ECX; no stack arguments; returns a pointer |
| Returns | this |

**Purpose:** Earlier notes called this the `CFrontEndVideo` constructor. The function calls `CGame__ctor`, then installs `CDXGame`'s primary vtable at `0x005e509c` (`subobjectOffset` `0x0` in `onslaught-decomp` `config/classes.tsv`; `CDXGame` has no secondary vtable); RTTI resolves that vtable to `CDXGame`, and Stuart source defines `CDXGame : CGame`.

---

### CBinkOpenThread::ctor (Owner Correction)
| Property | Value |
|----------|-------|
| Address | 0x00541120 |
| Name | CBinkOpenThread__ctor |
| Interface | Receiver in ECX; no stack arguments; returns a pointer |
| Returns | this |

**Purpose:** Earlier notes called this the `CFrontEndVideo` destructor. The function calls the waiting-thread constructor at `0x00528bc0`, installs vtable `0x005e5078`, and RTTI for that vtable resolves to `CBinkOpenThread`. Its sole virtual slot at `0x00541140` is `CBinkOpenThread__Run` (177 bytes in `onslaught-decomp`).

`0x00528bc0` is `CWaitingThread__ctor`. The neighbouring base-class helpers in `WaitingThread.h` are `CWaitingThread__ThreadProc` (`0x00528b60`), `CWaitingThread__Init` (`0x00528c70`), `CWaitingThread__Acquire` (`0x00528d10`), `CWaitingThread__StartAsync` (`0x00528d50`), `CWaitingThread__RunSync` (`0x00528d70`), `CWaitingThread__IsBusy` (`0x00528d90`), `CWaitingThread__Lock` (`0x00528da0`), and `CWaitingThread__Unlock` (`0x00528dc0`). In `onslaught-decomp`, the three `CWaitingThread` subclasses and their callers are `CBinkOpenThread` (`CDXFrontEndVideo__Open`/`NextFrame`/`InitVideo`/`CloseVideo`/`Render`), `COggLoader` (`CMessageBox__StartMessage` and `CMessageBox__PlayPendingSamples` for asynchronous Ogg Vorbis radio-voice loading, not Bink), and `CXBOXAsyncCache` (`CXBOXAsyncCache__LoadFile` at `0x00539dc0` and `CFEPGoodies` Goodies async loading/polling). Runtime Bink, media and thread scheduling behaviour remain open.

---

### CDXGame Scalar Deleting Destructor (Owner Correction)
| Property | Value |
|----------|-------|
| Address | 0x00541f30 |
| Name | CDXGame__scalar_deleting_dtor |
| Interface | Member with the receiver in ECX; takes `flags` (byte); returns a pointer |
| Returns | this |

**Purpose:** Earlier notes called this the `CFrontEndVideo` scalar destructor. The function calls `CDXGame__dtor` (`0x00541f00`), checks the delete flag, optionally frees `this`, and returns `this`.

---

## Vtable Layout

### CDXFrontEndVideo vtable (0x005e5084)

Per `onslaught-decomp` (`config/classes.tsv`), `CDXFrontEndVideo` at `0x005e5084` has 5 slots (`+0x00`..`+0x10`, from `DeviceObject`):

| Index | Offset | Address | Function |
|-------|--------|---------|----------|
| 0 | 0x00 | 0x00541220 | CDXFrontEndVideo__scalar_deleting_dtor |
| 1 | 0x04 | 0x00405930 | CThing__GetRenderSelected (shared zero-returning stub) |
| 2 | 0x08 | 0x005019C0 | CDXFrontEndVideo__RestoreDeviceObjects |
| 3 | 0x0C | 0x00405930 | CThing__GetRenderSelected (shared zero-returning stub) |
| 4 | 0x10 | 0x00405930 | CThing__GetRenderSelected (shared zero-returning stub) |

Earlier notes overran this table into adjacent `.rdata`: `+0x14` (`0x005e5098`, value `0x00619AD0`) is `CDXGame`'s RTTI Complete Object Locator, and `+0x18..+0x2C` (`0x005e509c..0x005e50b0`) are `CDXGame`'s separate 6-slot vtable (`0x0046FF10` `CGame__HandleEvent`, `0x00541F30` `CDXGame__scalar_deleting_dtor`, `0x0046C990` `CGame__Shutdown`, `0x0046F7E0` `CGame__ReceiveButtonAction`, `0x004014A0` `CThing__GetRenderWithTransforms`, `0x004DB8C0` `CRound___GetClassID`).

### CBinkOpenThread vtable (0x005e5078, resolved by RTTI)

Per `onslaught-decomp` (`config/classes.tsv`), `CBinkOpenThread` (derived from `CWaitingThread`) has 1 virtual slot:

| Index | Offset | Address | Function |
|-------|--------|---------|----------|
| 0 | 0x00 | 0x00541140 | CBinkOpenThread__Run (177 bytes) |

Earlier notes overran past slot 0 into adjacent `.rdata`: `0x005e507c` (`0x00469C40`) is not a vtable slot of `CBinkOpenThread`, and `0x005e5080` (`0x00619A78`) is `CDXFrontEndVideo`'s RTTI Complete Object Locator.

---

## Bink Video Library Integration

The game uses RAD Game Tools' Bink video codec (binkw32.dll) for FMV playback.

**Imported Functions:**
| Function | Parameters | Purpose |
|----------|------------|---------|
| BinkOpen | (filename, flags) | Open video file |
| BinkClose | (hBink) | Close video |
| BinkDoFrame | (hBink) | Decode current frame |
| BinkNextFrame | (hBink) | Advance to next frame |
| BinkWait | (hBink) | Check timing |
| BinkCopyToBuffer | (hBink, dest, pitch, h, x, y, flags) | Copy frame to buffer |
| BinkGetSummary | (hBink, summary) | Get playback stats |
| BinkSetVolume | (hBink, track, volume) | Set audio volume |
| BinkSetSoundTrack | (tracks, trackIDs) | Configure audio |
| BinkSetSoundSystem | (open, param) | Set sound output |
| BinkOpenDirectSound | (param) | DirectSound output callback passed to `BinkSetSoundSystem`; takes an `IDirectSound*` cast to `U32` (`SOUND.GetDirectSound()`), or `0` |

**BINK handle (partial):**

| Offset | Field |
| --- | --- |
| `0x00` | width |
| `0x04` | height |
| `0x08` | total frames or current frame |
| `0x0C` | the other of the two |

Earlier notes disagree on which of `0x08` and `0x0C` holds the total and which the current frame; the
completion test compares the two, so it does not decide.

---

## Related Strings

| Address | String | Usage |
|---------|--------|-------|
| 0x00650744 | debug source path of `DXFrontEndVideo.cpp` | Debug path |
| 0x0065076c | " failed to find file" | Error message |
| 0x00650728 | "couldn't create UMTex %d" | Texture allocation error |
| 0x00650784 | "Bink video closing. %i frames played, %i frames skipped (%i%%)\n" | Stats |
| 0x006507c4 | "Waiting for open thread" | Async loading |
| 0x006507e0 | "Closing FMV\n" | Close message |
| 0x0065080c | "Failed lock" | Texture lock error |
| 0x006507f0 | "DXFEV: LockRect failed: %s" | D3D error |

---

## Related Classes

- **CDXFMV** - FMV wrapper that embeds this object (RTTI at 0x00650620)
- **CFMV** - Base FMV class (RTTI at 0x00650638)
- **CBinkOpenThread** - Async video loading thread (RTTI at 0x006506D0)
- **CUMTexture** - Unmanaged texture class used for video frames (RTTI at 0x0062d8a8)

---

## Global Variables

| Address | Type | Description |
|---------|------|-------------|
| 0x008a9810 | CBinkOpenThread | `sBinkOpenThread` worker-thread object (fields below at `+0x1c..+0x230`) |
| 0x008a982c | bool | `sBinkOpenThread.mOpened` (`+0x1c`, set true when worker finishes opening) |
| 0x008a9830 | HBINK | `sBinkOpenThread.mBink` (`+0x20`, opened Bink handle) |
| 0x008a9834 | char[260] | `sBinkOpenThread.mFileName` (`+0x24`, cleared once opened) |
| 0x008a9938 | char[260] | `sBinkOpenThread.mName` (`+0x128`, retained for error messages) |
| 0x008a9a3c | BOOL | `sBinkOpenThread.mPreload` (`+0x22c`) |
| 0x008a9a40 | int | `sBinkOpenThread.mSoundTrack` (`+0x230`) |
| 0x008a97d0 | char[52] | `sPendingName` pending async-open filename buffer |
| 0x008a9804 | BOOL | `sPendingPreload` pending async-open preload flag |
| 0x008a9808 | int | `sPendingSoundTrack` pending async-open sound track |
| 0x0089ca48 | CTweakSLONG | `USE_32_BIT_FMV` tweak (`mValue` at `+0x0c` = `0x0089ca54`, 32-bit vs 16-bit FMV texture toggle) |

---

## Notes

1. **Double Buffering:** Uses two textures to avoid frame tearing during playback
2. **Power-of-2 Textures:** Texture dimensions are rounded up to nearest power of 2 (min 128)
3. **Async Loading:** Supports background file loading via thread
4. **Fade-In:** Videos fade in gradually (alpha increments by 17 per frame)
5. **Memory Management:** Uses RADSetMemory callback for custom allocator integration

---

## Cross-References

- Called from CFrontEnd during menu FMV playback
- Uses `ENGINE.GetDefaultTexture()->GetTexture()` (`CDXEngine`) for the fallback placeholder texture when no video is playing or video dimensions exceed texture bounds (does not call `CTexture::FindTexture`)
- Related to the `-skipfmv` command line parameter, which the [frontend system notes](../source/frontend/fep-systems.md) document; see also the [front-end index](README.md).
