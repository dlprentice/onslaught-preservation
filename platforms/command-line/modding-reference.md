# Modding Reference

Status: mixed — community modding notes and reference tables; launch options follow cli-parameters.md
Last updated: 2026-11-28 (verified cardid.txt parser syntax, tweak list, and CRenderMethod ranges/defaults against retail LoadCardId 0x005286e0 and onslaught-decomp; marked cardid_preset_manager.py as retired tooling pinned at commit 51129bab)
Summary: launch options from community testing and the retail parser, the cardid.txt graphics tweaks, the widescreen patch and developers' modding notes as reported.
Evidence: mixed — the two patch sites are MEASURED in [the patch document](../patches/extra-graphics-feature-gate-patch.md) and the `cardid.txt` parser/tweak surface is verified against byte-matched retail `BEA.exe` (`onslaught-decomp`); the community reports and recollections here are UNKNOWN and were not re-tested.
Specimen: pristine `BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

## Launch Options (PC Version)

From Dominating David (Discord #media, April 1, 2025):

### Confirmed Working

| Option | Effect |
|--------|--------|
| `-nomusic` | Disables background music ([runtime record](cli-parameters.md#supported-launch-surface)) |
| `-nosound` | Disables all audio ([runtime record](cli-parameters.md#supported-launch-surface)) |
| `-skipfmv` | Skips startup and level-intro FMV playback; click-to-start remains ([runtime record](cli-parameters.md#supported-launch-surface)) |

### Reported working (community note, April 2025; not reproduced here)

| Option | Effect (as reported) |
|--------|--------|
| `-playabledemo` | Launches game as playable demo with 1 mission |

### Discovered (April 2025 community table)

The table below is April 2025 community testing, kept as reported. Linked rows follow [`cli-parameters.md`](cli-parameters.md), the authority for what the shipped Steam parser accepts and what each option does; where any other row disagrees with that page, follow the page.

| Option | Purpose (suspected unless linked) |
|--------|-------------------|
| `-32bittextures` | Force 32-bit texture mode |
| `-autoconfigtest` | Auto-configuration testing |
| `-backbuffer2` | Alternate backbuffer config |
| `-cardid` | Graphics card ID override |
| `-defaultoptionsname` | Default options file |
| `-dxtntextures` | Already the default; undoes `-32bittextures` ([cli-parameters.md](cli-parameters.md)) |
| `-findbadwater` | Developer trap: freezes where the water check fails ([cli-parameters.md](cli-parameters.md)) |
| `-findgoodwater` | Developer trap: freezes the game on working hardware; do not use ([cli-parameters.md](cli-parameters.md)) |
| `-forcewindowed` | Force windowed mode (didn't work in testing; parsing the flag does not by itself give a windowed start, see [windowed-mode analysis](../display/windowed-mode-analysis.md)) |
| `-getversion` | Display version info |
| `-landscape0/1/2` | Landscape quality levels |
| `-level` | Jump directly to level (dev use); the retail parser accepts it ([cli-parameters.md](cli-parameters.md)) |
| `-showdebugtrace` | No effect found: stored; no reader found in a bounded search ([cli-parameters.md](cli-parameters.md)) |
| `-soundbuffers` | Sound buffer configuration |
| `-testeur` | Guard for `-forcewindowed` (see the [parser contract](CLIParams__ParseCommandLine.md#windowed-guard-and-logger-boundaries)) |
| `-timeout` | Inactivity timeout, only with `-e3` or `-playabledemo` ([cli-parameters.md](cli-parameters.md)) |
| `-traceconsole` | No effect found: stored; no reader found in a bounded search ([cli-parameters.md](cli-parameters.md)) |

Stuart noted: "These must of been used to help development. The --level one was important, because when you're coding and testing a particular level, you just want the game to start straight into the action and not keep going through the menus. I suspect many of these options won't work on the released version."

Historical context from preserved Discord extracts:
- `-forcewindowed` behavior discussions referenced a dev/release class split context (`CD3DApplication` vs `CEditorD3DApp`), which aligns with the two-gate startup behavior documented in [`../display/windowed-mode-analysis.md`](../display/windowed-mode-analysis.md).
- `cardid` handling in retail-era startup flow appears to post-date Stuart’s currently available source snapshot; treat retail binary evidence as authoritative when source and behavior differ.

---

## The cardid.txt Graphics Hack

**Location:** `game/cardid.txt` (18 KB)
**Authors:** Jan Svarovsky and Tom Forsyth (originally from StarTopia at Mucky Foot)
**Purpose:** Per-GPU graphics tweaks and compatibility fixes

### How It Works

The game reads `cardid.txt` on startup and applies tweaks based on your GPU's vendor/device ID ([extra graphics gate patch](../patches/extra-graphics-feature-gate-patch.md) describes the retail flow). Modern GPUs aren't in the database, so the game uses conservative defaults that disable advanced features. By adding your GPU with the right tweaks, you can unlock all graphical options.

### Finding Your GPU IDs

1. Run `dxdiag` on Windows
2. Go to the "Display" tab
3. Note the **Vendor ID** and **Device ID** (in hex, e.g., `10DE` for NVIDIA)

Or check `game/setuphistory.txt` after running the game once - it logs detected adapters.

### Syntax

`LoadCardId` (`0x005286e0`, `tweak.cpp` in [onslaught-decomp](https://github.com/dlprentice/onslaught-decomp)) parses only `Version:`, `Vendor:`, `Device:`, `Driver:`, and `Tweak:` lines (plus `//` comments and blank lines):

```
Version:version_string
Vendor:XXXX VendorName
Device:YYYY DeviceName
Driver:low_hi low_lo - high_hi high_lo driver_name    // 64-bit hex driver version range
Tweak:TWEAK_NAME value
```

`Opt:` lines present in the shipped `cardid.txt` are StarTopia leftovers ignored by retail `LoadCardId`.

### Key Tweaks for Maximum Quality

Historical preset tooling (in Onslaught-Career-Editor at pinned commit [`51129bab`](https://github.com/dlprentice/Onslaught-Career-Editor/blob/51129bab45489e5e45ee1c047cbcd8072bf4cc50/tools/cardid_preset_manager.py); removed from `main` when the standalone Companion was retired):

```bash
python3 tools/cardid_preset_manager.py --dry-run --input game/cardid.txt --preset modern
python3 tools/cardid_preset_manager.py --input game/cardid.txt --preset modern
python3 tools/cardid_preset_manager.py --input game/cardid.txt --restore
```

The equivalent executable patches (documented in [the patches folder](../patches/README.md)):
- `GEFORCE_FX_POWER` default-on patch (`0x0CDD40`)
- Optional cardid override-load bypass patch (`0x12AF3F`) to ignore `cardid.txt` tweak overrides entirely.

Back up `cardid.txt` before you edit it by hand. The retired preset manager (at commit `51129bab`, commands above) copied the file to `cardid.txt.original.backup` before its first write, and its `--restore` option copied that backup back.

Add this block to the END of `cardid.txt` for modern NVIDIA GPUs:

```
// Modern NVIDIA GPUs (GTX 10xx, RTX 20xx/30xx/40xx)
Vendor:10DE nVidia
Device:2504 RTX_4080
Device:2684 RTX_4090
Device:2782 RTX_4060
// Add your specific Device ID here

// Enable high-quality features
Tweak:GEFORCE_FX_POWER 1          // Unlock GeForce FX shader/extra features gate (default 0)
Tweak:SRT_ENABLE 1                // Shadow render targets enabled (default 1)
Tweak:LANDSCAPE_LIGHTING 1        // Full landscape lighting (default 1)
Tweak:DISABLE_SNOW 0              // Keep snow enabled (default 0; 1 disables snow)
Tweak:GEFORCE_PARTICLE_FOG 1      // Particle fog effects (default 1)
```

For AMD GPUs:
```
// Modern AMD GPUs (RX 5xxx/6xxx/7xxx)
Vendor:1002 ATI
Device:73DF RX_6700_XT
Device:744C RX_7900_XTX
// Add your specific Device ID here

Tweak:GEFORCE_FX_POWER 1
Tweak:SRT_ENABLE 1
Tweak:LANDSCAPE_LIGHTING 1
```

### All Available Tweaks

Retail `BEA.exe` registers **49** `CTweak`/`CRenderMethod` globals in total (verified in [onslaught-decomp](https://github.com/dlprentice/onslaught-decomp)); `LoadCardId` matches `Tweak:` names case-insensitively against that list. Each `CRenderMethod` is constructed with a method count `N` and starts at `mMethod = N - 1` (highest method), stepping down toward `0` on validation failure (`RenderMethod.cpp`).

The tables below list the key graphics and compatibility tweaks from that 49-entry retail registry. Six names that appeared in earlier community notes or StarTopia `cardid.txt` entries do **not** exist in retail `BEA.exe` and are ignored by `LoadCardId`: `IMPOSTOR_ENABLE`, `SNOW_ENABLE` (snow is controlled by `DISABLE_SNOW`, default `0`), `FASTER_INTERFACE`, `RENDERSTATE_TWEAK_CARD_CANT_DO_HWTNL`, `RENDERSTATE_TWEAK_CARD_CANT_DO_GLOSSMAP`, and `RENDERSTATE_DISALLOW_MULTITEXTURE`.

| Tweak | Values (default) | Effect |
|-------|------------------|--------|
| `GEFORCE_FX_POWER` | `0`/`1` (default `0`) | Unlock GeForce FX extra-features gate (`PauseMenu.cpp`) |
| `EXTRA_GEFORCE_FX_FEATURES` | `0`/`1` (default `1`, cleared to `0` at startup if `GEFORCE_FX_POWER == 0`) | Extra GeForce FX shader/particle features (`DXParticleTexture.cpp`, `System.cpp`) |
| `SRT_ENABLE` | `0`/`1` (default `1`) | Enable shadow render targets (`DXShadows.cpp`; `0` forces blob-shadow fallback) |
| `LANDSCAPE_LIGHTING` | `0`/`1` (default `1`) | Terrain lighting (`DXLandscape.cpp`) |
| `LANDSCAPE_METHOD` | `0`–`2` (3 methods, default `2`) | Terrain rendering method (`CRenderMethod("landscape_method", 3)`, `DXLandscape.cpp`) |
| `LANDSCAPE_MAXLEVELS` | `1`–`5` (default `5`) | Maximum terrain LOD levels (`DXLandscape.cpp`) |
| `SHADOW_METHOD` | `0`–`3` (4 methods, default `3`) | Shadow rendering method (`CRenderMethod("shadow_method", 4)`, `DXShadows.cpp`; `0` = blob fallback, `1`–`3` = 1/2/4 shadow stages) |
| `WATER_METHOD` | `0`–`2` (3 methods, default `2`) | Water rendering method (`CRenderMethod("water_method", 3)`, `DXWater.cpp`) |
| `SUN_METHOD` | `0`–`1` (2 methods, default `1`) | Sun reflection/lighting method on water (`CRenderMethod("sun_method", 2)`, `DXWater.cpp`) |
| `BATTLELINE_METHOD` | `0`–`2` (3 methods, default `2`) | Battle line rendering method (`CRenderMethod("battleline_method", 3)`, `DXBattleLine.cpp`) |
| `SURF_METHOD` | `0`–`1` (2 methods, default `1`) | Shoreline surf rendering method (`CRenderMethod("surf_method", 2)`, `DXSurf.cpp`) |
| `DISABLE_SNOW` | `0`/`1` (default `0`) | Disable snow weather effect when nonzero (`DXSnow.cpp`) |
| `GEFORCE_PARTICLE_FOG` | `0`/`1` (default `1`) | Particle fog effects (`DXParticleTexture.cpp`) |
| `MY_READABLE_Z_BUFFER` | `0`/`1` (default `0`) | Use readable depth/Z-buffer path on landscape (`DXLandscape.cpp`) |
| `DXSHADOWS_INVERSE` | `0`/`1` (default `0`) | Render shadows using depth-surface / inverse blend path (`DXShadows.cpp`) |
| `FORCE_VSYNC` | `0`/`1` (default `0`) | Force vertical sync (`d3dapp.cpp`, `PauseMenu.cpp`) |
| `NOSCROLL_BACKGROUND` | `0`/`1` (default `0`) | Static front-end background (`FEPCommon.cpp`) |

### Compatibility Tweaks (for old/problematic GPUs)

| Tweak | Values (default) | Effect |
|-------|------------------|--------|
| `RENDERSTATE_TWEAK_CARD_CANT_DO_TFACTOR` | `-1` unset, `0` disables (`-1`) | When explicitly set to `0`, disables the `TFACTOR` texture path (`DXTexture.cpp`) |
| `RENDERSTATE_DISALLOW_MIPMAPPING` | `0`/`1` (default `0`) | `0` = trilinear (`D3DTEXF_LINEAR`) mip filtering, nonzero = bilinear/point (`D3DTEXF_POINT`) (`renderinfo.cpp`, `PauseMenu.cpp`) |
| `SQUARE_TEXTURES_ONLY` | `0`/`1` (default `0`) | Force square textures (`DXCompass.cpp`, `DXBattleLine.cpp`) |
| `TEXTURE_RES_LOSS_SHIFT` | `-1` auto, `0`–`2` (`-1`) | Right-shift texture dimensions to reduce resolution; auto-selected from VRAM when `-1` (`DXTexture.cpp`, `ltshell.cpp`) |

### In-Game Options (Opt:)

`Opt:` lines in the shipped `cardid.txt` (such as `OPT_SAFE_MODE`, `OPT_SAFE_MODE_NEW`, `OPT_FOGGING`, and `OPT_MIPMAP_QUALITY`) are StarTopia leftovers. Retail `LoadCardId` (`0x005286e0`, `tweak.cpp`) does not parse `Opt:` directives, and none of those `OPT_*` identifiers exist in retail `BEA.exe`.

---

## Widescreen Patch

**Location:** not in this repository; `battleengineaqulawidescreenfix.zip` is a community download
**Source:** ModDB (2018). No URL or SHA-256 is recorded here, so this page cannot confirm the archive's contents.
**Effect:** Enables 1920x1080 and other widescreen resolutions

### Installation

1. Extract `battleengineaqulawidescreenfix.zip`
2. Before replacing `BEA.exe`, check your original with a SHA-256 tool against the Steam hash in the [retail specimen baseline](../pc/retail-specimen-baseline.md) and keep a copy of it. Then replace `BEA.exe` with the patched version; no hash is recorded here for the patched file.
3. Run the game - new resolutions appear in options

### Best Results: Widescreen + Binary Patch Gate Unlock

For the best visual experience on modern hardware:
1. Apply the widescreen patch (1080p support)
2. Apply the stable extra-graphics gate binary patch (`GEFORCE_FX_POWER` default-on)
3. Optionally layer `cardid.txt` tweaks for per-vendor experimentation

---

## Modding Possibilities (from Stuart, May 2024)

### What's theoretically possible
- Modify AYA files for larger maps/more units (challenging)
- Small changes to .exe file

### What would require full source rebuild
- Better AI pathfinding
- Any significant game logic changes

**Stuart's assessment:**
> "Mods required to do the things you mentioned would be 'challenging'. Something maybe possible by modifying the AYA files and/or doing small changes to the .exe file. As for things like better AI pathfinding, then a complete rebuild of the C++ source would have to be done."

**Recommended approach for spiritual successor:**
> "If I was making battle engine aquila 2 (bigger and louder). I would probably just work from an engine like unreal or unity, and maybe port over some code from the original into c#."

**Precedent for open-sourcing**: Stuart mentioned (June 21, 2022) that Muckyfoot, a company Lost Toys was close to, recently open-sourced **Urban Chaos** while it's still on Steam. This establishes precedent for similar games being open-sourced.

---

## Readable Script Files (Accidentally Released)

From Stuart (May 2023):
> "If you look at files in 'Battle Engine Aquila\data\MissionScripts', then if you open any of these files in a text editor you'll see it's our readable script code. Much of this script code was actually written by the level designers which shows how good they were."

**Location**: `Battle Engine Aquila\data\MissionScripts\`
**Format**: Text-readable custom scripting language
**Authors**: Level designers (not programmers)
**Note**: Modifying these files does nothing - they're compiled into the AYA files; the game does not read these folders ([level inventory](../../levels/level-inventory.md)).

---

## In-House Level Editor

From Stuart (May 2024):
> "There was an 'In-house' editor for creating the islands like 'Landscape', 'Tree placement' and placing down units and buildings. I'm not sure a build of that editor exists anymore, but I seem to still have some of it's source code (C++/MFC)"

**Features**: Landscape editing, tree placement, unit/building placement
**Tech**: C++/MFC
**Status**: Build may not exist; Stuart has partial source code

---

## Asset Pipeline Notes (desimbr, February 15, 2026)

From desimbr (Discord, February 15, 2026):

> "I have various bits and pieces of code from some of the tools we used, mostly the world editor (using MFC). It's incomplete ... The code I do have builds the Xbox version and possibly the in-house PC version ... 3D models were created in 3D Studio Max, then exported with a custom plugin to our .msh format ... loading many .msh files was too slow ... so multiple raw .msh C++ structures were dumped directly from memory into a binary file and loaded back ... essentially part of the .aya files. The .tga textures were handled similarly. During development, game code could read either .aya or original .msh/.tga files. My extractor reverses this and converts to .fbx/.png."

**Key implications for RE/modding**:
- `.aya` loading is, at least in part, a performance-oriented runtime dump/reload path for mesh/texture structures, not only a clean high-level authoring format.
- The historical source/tooling split is expected: editor/source fragments can target Xbox/internal PC workflows while retail Steam behavior differs.
- A custom 3ds Max exporter existed in the original pipeline and is currently unavailable; this remains a hard blocker for fully-native asset re-authoring.
- Crash behavior on some levels with unlock-all patching remains an open runtime-behavior question and is not explained by this pipeline note alone.

---

## Cross-platform resource packaging note (desimbr, August 8, 2026)

Stuart recalls that the console releases could retain much larger resource data
on DVD, while the later PC port had to fit on a CD and therefore kept media much
more heavily compressed after installation. He also expects PS2 textures to use
lower resolution and/or bit depth than Xbox because of the PS2 memory budget,
while recalling PC as the highest-resolution presentation. His extractor must
explicitly decompress the PC AYA resources.

This is a valuable format-oracle lead, not a corpus-wide quality result. A
read-only same-level check already corroborates the packaging distinction:
installed `612_res_PC.aya` is a 1,688,123-byte chunked-zlib envelope (SHA-256
`1d0e0da61d240ff8102494ea5d7528a54069e2ee82a1ad621f23ab11813dcf1f`)
that inflates to 4,094,457 bytes and 374 top-level chunks; the USA Xbox
`612_res_XBOX.aya` member is a 23,311,449-byte raw tagged stream (SHA-256
`61adffeac37c9f17548f6bfe980a7ef4236ef0565fd68db796878d1925cd73ec`)
with the same 374-tag sequence. Only 8 declared chunk sizes and 3 payload hashes
match. Most byte growth is in `TEXT`, `MESH`, and `IMPS`; this proves a
materially different representation for this pair, not that every archive
follows it or that one platform renders better.

The next useful instrument compares logical assets after each platform's
envelope is decoded: tag order, texture dimensions/format/mips, normalized pixel
content, mesh geometry, and precomputed shadows. Container hashes and filenames
remain separate from semantic asset identity.

---

## Dev-Build Precompute Pipeline Notes (Glenn, February 23, 2026)

From Glenn (Discord, February 23, 2026, paraphrased recollection):

> PC dev builds had at least some developer tooling built into the game runtime. Some heavy data was generated in-engine and then saved as files, while console/release PC loaded the precomputed outputs instead. The generation paths were conditionally compiled out of release builds.

Glenn called out three specific systems he remembers working on:

1. **Coastline generation**
   - Input: landscape heightmap.
   - Dev behavior: coastline mesh generated from heightmap relationship, then written out.
   - Release behavior: load previously saved coastline data file.
   - Build gating: generation code conditionally compiled out in release.

2. **Landscape LOD lookup-table generation**
   - Dev behavior: at least some landscape LOD lookup/precompute paths generated data and wrote it out.
   - Release behavior: precomputed tables loaded from file.
   - Build gating: same conditional-compilation pattern as coastline generation.

3. **Distance normal-mapped sprite (impostor-like) generation**
   - Dev behavior: create D3D render scenes, render meshes with normal-map color encoding, then save resulting sprites.
   - Release behavior: load saved sprite outputs.
   - Build gating: generation path likely disabled/removed from release build.

### Operational implications for current RE

- Expect a split between:
  - **authoring/precompute tooling paths** (likely present in internal/dev code),
  - and **runtime load-only paths** (dominant in retail Steam binary).
- This directly supports prior findings that many data formats in retail look like loaded cache artifacts rather than first-principles runtime generation.
- Missing CLI parameters likely existed for batch precompute/export runs (possibly all levels); exact flags remain unknown.
- Treat this as high-value historical guidance but still validate each claim against `BEA.exe` callsites/strings and any future source drops.

### Follow-up RE targets suggested by this note

- Search for file-write pathways adjacent to landscape/coastline/impostor systems in dev-path debug strings (`DXLandscape.cpp`, `DXPatchManager.cpp`, `imposter.cpp`, `bytesprite.cpp`, `rtmesh.cpp`).
- Trace command-line parsing paths for dormant precompute-style switches (particularly startup modes that iterate levels and emit files).
- Separate docs into:
  - `generation path (dev/internal, maybe stripped)`,
  - `consumption path (retail, confirmed)` for each subsystem.

---

## External Tools

### AYAResourceExtractor
- **Repo**: https://github.com/stuart73/AYAResourceExtractor
- **Author**: Stuart Gillam
- **Purpose**: Extract 3D models, textures from .aya files
- **Output**: FBX (binary and ASCII)
- **Note**: Animations not yet extractable
- **Blender import**: Turn off extra import options to avoid crash
- **Model scale**: Battle Engine is ~7.6m tall based on model calculations (April 2023)
- **Model quirks**: Models are asymmetrical - min473 noted "NOTHING is symmetrical in this model" when 3D printing
- **Use cases**: Gmod SNPCs, C&C Generals mods, 3D printing (thin parts break during support removal)
- **Pipeline context (2026-02-15)**: Extractor reverses an internal performance path where raw `.msh`-derived structures and `.tga` data were dumped/loaded via `.aya`-family binaries for faster startup.

### Onslaught Source Reference
- **Repo**: https://github.com/stuart73/Onslaught
- **Contents**: Career.cpp/h, d3dapp.cpp, FEPGoodies.cpp, etc.
- **Note**: Internal PC build, not console port

---

## Open Questions for Modding

1. ~~**EndLevelData structure**~~ - **SOLVED Dec 2025**: EndLevelData is runtime-only, never saved to file. It's consumed by `CCareer::Update()` after level completion and discarded ([game system notes](../../engine/source/gameplay/game-system.md): source analysis, not a retail measurement).
2. **Exact offset of objective mask bits** in mBaseThingsExists for S-rank requirements
3. **Tech slot bit mapping** - Which bits enable which features? (Known: slots 61-62 control Mission 500 path choice)
4. ~~**PC cheat codes**~~ - **SOLVED Dec 2025**: Cheats use `strstr()` substring matching on save NAME. See [`IsCheatActive`](../../mechanics/cheats/IsCheatActive.md) and [god mode](../../mechanics/cheats/god-mode.md).
