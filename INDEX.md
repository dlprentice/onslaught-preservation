# Index

Status: active — the front door to this repository's findings
Last updated: 2026-11-28 (aligned CONTROL_BINDINGS__init name per onslaught-decomp; updated Toolkit and retired Companion wording to match the 2026-11-21 repurposing)
Summary: where each kind of finding about *Battle Engine Aquila* lives in this repository, the evidence rules
every claim meets, and the patch analyses, per-subsystem contracts and machine-readable tables.

This repository documents *Battle Engine Aquila* as prose and tables: file formats, save and options layouts,
mechanics, levels and mission scripts, engine systems, the PC, demo and console builds, documented executable
patches, and notes on Stuart Gillam's published source (GitHub `stuart73/Onslaught`). Function names follow the
byte-matching decompilation of the retail executable, [onslaught-decomp](https://github.com/dlprentice/onslaught-decomp), which is the
naming authority; its per-function notes are not published. A document that cites one says "(in the decompilation notes, not yet published)", and a citation
of the project's private research history says "(archived research record, not published)". Dated notes quote the
counts and names of their own time; read them as history. Behaviour, format and mechanics documentation lives here;
function identity, naming and matching go to onslaught-decomp.

## Evidence rules

- Static names, types, strings and call relationships prove only the structures they directly show.
- Stuart's source release (`references/Onslaught`) and his AYA extractor are references, not proof of how the
  Steam executable is implemented or of complete format support.
- A controlled runtime observation establishes only the measured behaviour on the measured specimen.
- Agreement with a rebuild does not re-prove retail behaviour.
- This repository holds no executables, copies of the game's data files, saves, debugger logs or decompiler output;
  short quoted strings appear only where a finding needs them. Retail inputs stay with whoever owns the game.
- Three terms recur in the notes: a *copied runtime* is a
  controlled run of a copy of the game, not of the installed files; a *pinned v2 collector* is the version-2 tool that reads
  a run's trace into the rows a note compares, pinned to that version so that a replay repeats; a *receipt* is the record of
  a run (a capture, probe output or readback), held privately under a `<maintainer evidence>/…` placeholder when it holds
  retail data or machine detail (README).

Evidence labels: `MEASURED`, `SOURCE`, `INFERRED` and `UNKNOWN` are defined in [How to read a finding](README.md#how-to-read-a-finding).
`RETAIL-STATIC` marks a claim read independently from the unpatched baseline executable, its function inventory, RTTI, and
shipped strings or tables; the grade is defined in the source synthesis's [evidence vocabulary](engine/source/stuart-source-synthesis.md#evidence-vocabulary).
`WITHDRAWN` marks a claim that a dated correction struck out and withdrew; read the correction before relying on the text.

## Terms

- **Core**: `OnslaughtRebuild.Core`, the earlier fixed-point rebuild in [onslaught-godot](https://github.com/dlprentice/onslaught-godot) (**PAUSED / FROZEN FOR LATER**; preserved at tag [`archive/pre-freeze-reference-projects-20261206`](https://github.com/dlprentice/onslaught-godot/tree/archive/pre-freeze-reference-projects-20261206/rebuild/OnslaughtRebuild.Core)), kept as historical reference only. Pages that say Core mean this unless they say otherwise.

## Start here

| Area | Entry point |
| --- | --- |
| File and asset formats | [Formats](formats/README.md) and the [game-assets index](formats/game-assets-index.md) |
| Saves and options | [Save-file index](saves/README.md) |
| Measured mechanics | [Game-mechanics index](mechanics/README.md) |
| Levels and mission scripts | [Levels](levels/README.md) and [mission scripting](levels/scripting/README.md) |
| Engine architecture | [Engine](engine/README.md) and the [mapped-systems routing table](engine/mapped-systems.md) |
| Real time and replay determinism | [Where the retail game depends on real time](engine/runtime-time-dependence.md) |
| Retail binary findings | [Static findings index](engine/static-findings-index.md) and the [retail specimen baseline](platforms/pc/retail-specimen-baseline.md) |
| PC demo versus retail | [Build comparison](platforms/demo/demo-vs-retail.md) |
| Stuart's source | [Source-code index](engine/source/README.md) and the [source synthesis](engine/source/stuart-source-synthesis.md) |
| Cheat codes | [Cheat codes](mechanics/cheats/cheat-codes.md) and [God mode](mechanics/cheats/god-mode.md) |
| Development history and credits | [History](history/README.md) and the [development source index](history/development-sources.md) |
| Reported bugs in the original game | [Known bugs and reports](history/known-bugs.md) |
| Compact lookups | [Quick reference](QUICK-REFERENCE.md) |

## Patch analyses — not write authorisation

These documents record where a byte lives, which function owns it, what the clean bytes are, and what was observed
when a copied executable carried the change. An observation covers only the copy it was made on. Applying a patch
to an installed game is the player's own choice and needs a verified backup first; the pristine
`BEA.exe.original.backup` is never a target. These notes are historical analyses: no maintained
tool applies them. The patch catalogue of the retired AppCore editor (Onslaught-Career-Editor
[`4ac3c9ae`](https://github.com/dlprentice/Onslaught-Career-Editor/tree/4ac3c9ae32d97c1293858c49bf9cc485eb814f28), `patches/`) was removed; neither the retired Companion app nor the current Modding & Content Toolkit patches executables.

**Two documents carry a withdrawn claim.** The 2026-07-28 guard-byte correction struck a hex-edit recipe out of both
the windowed-mode and the widescreen analyses. Each page keeps a one-sentence record of the withdrawn claim under a struck-through heading and does not repeat the recipe. Read the
correction before acting on either.

### The widescreen patch

| Document | What it settles |
| --- | --- |
| [Widescreen patch analysis](platforms/patches/widescreen-patch-analysis.md) | The `BEA_Widescreen.exe` diff: **191 changed bytes across 28 regions**, file length unchanged, code-cave-plus-trampoline technique, both SHA-256s recorded. A historical analysis of an external patch; its guard-byte normalisation section is **withdrawn (2026-07-28)**. |
| [28-region diff table](platforms/patches/widescreen-diff-regions-28.tsv) | File offsets, addresses, before/after bytes, owning function, evidence and behaviour class for each region. All 28 regions are accounted for: 14 functional and 14 supporting. |

### Per-feature patch notes

| Document | Anchor, and how far the claim reaches |
| --- | --- |
| [CLI defaults and complete parser](platforms/command-line/CLIParams__ParseCommandLine.md) | Initializer ownership (CLIParams, not Unit AI); four defaulting controls, 47 isolated original-parser cases and the 25-option static map. Actual startup and downstream acceptance remain open. |
| [Windowed mode](platforms/display/windowed-mode-analysis.md) | **Partially superseded 2026-07-28.** `-forcewindowed` is real and reachable, but its parser gate is BSS, zero at load, and is set only by `-testeur` earlier on the same command line. There is no file byte to edit. The two-gate model and the startup-flow patch stand; the document gives the addresses and their specimen. |
| [Extra-graphics feature gate](platforms/patches/extra-graphics-feature-gate-patch.md) | `GEFORCE_FX_POWER` registers with default `0`; the patch site and its bytes are in the document, with the companion row that ignores `cardid.txt` vendor/device matching. |
| [Version overlay](platforms/patches/version-overlay-patch.md) | The opt-in `V1.00 - PATCHED` marker as a pair: a visible pointer row and a hidden cave-string row. One copied-game title/menu run confirmed the marker. |
| [Frontend clear-screen colour](platforms/patches/frontend-clear-screen-color-patch.md) | Three mutually exclusive immediates in `CDXFrontEnd__RenderStart`; source anchor `references/Onslaught/DXFrontend.cpp`. |
| [Goodies gallery display unlock](platforms/patches/goodies-gallery-display-unlock-patch.md) | Forces the existing display flag inside `CFEPGoodies__Process`. **Display only — it does not alter save progression.** |
| [Free-camera Aurore-gate bypass](platforms/patches/free-camera-aurore-gate-bypass-patch.md) | NOPs the `IsCheatActive(4)` gate on `BUTTON_TOGGLE_FREE_CAMERA` in `CGame__ReceiveButtonAction`, plus eight keyboard cave variants. **Experimental.** |
| [Pause-key default row](platforms/patches/pause-key-default-row-patch.md) | One immediate in `CONTROL_BINDINGS__init` (`0x00514210`, earlier `OptionsEntries__InitDefaultSingleBindingsTable`); the patch site and its bytes are in the document. **Experimental.** |

## Static contracts by subsystem

Bounded static maps, one subsystem each. They establish addresses, call relationships, constants and structures in
the analysed specimen, not runtime behaviour, exact layouts or source-body identity.
[Mapped systems](engine/mapped-systems.md) names the current owner document for each system.
The terms the render contracts use, such as the x87 precision settings and relocations, are
explained in the [render glossary](engine/render/README.md#glossary).

| Subsystem | Contract |
| --- | --- |
| MissionScript / IScript | [missionscript-iscript-static-contract.md](levels/scripting/missionscript-iscript-static-contract.md) |
| Mission script runtime: native calls, events and waits | [script-runtime-events-and-waits.md](levels/scripting/script-runtime-events-and-waits.md) |
| Mission-script natives: what each one does | [native-behaviour.md](levels/scripting/native-behaviour.md), with [the HUD natives](levels/scripting/native-hud-and-objectives.md) and [the segment-health natives](levels/scripting/native-segment-health.md) |
| Path-following commands | [follow-waypoint-commands.md](levels/scripting/follow-waypoint-commands.md) |
| Mission script commands: declared signatures and the behaviour of selected commands | [mission-script-registry-corrections.md](levels/scripting/mission-script-registry-corrections.md) |
| PhysicsScript | [physics-script-static-contract.md](formats/physics-script-static-contract.md) |
| Meshes and resources | [mesh-resource-render-static-contract.md](engine/render/mesh-resource-render-static-contract.md) |
| Render/resource bridge | [render-resource-bridge-static-contract.md](engine/render/render-resource-bridge-static-contract.md) |
| Texture decode | [texture-resource-decode-static-contract.md](formats/texture-resource-decode-static-contract.md) |
| HUD and frontend overlay | [hud-frontend-overlay-static-contract.md](engine/frontend/hud-frontend-overlay-static-contract.md) |
| Destroyable segments | [destroyable-segments-static-contract.md](mechanics/destroyable-segments-static-contract.md) |
| Destroyable segments: damage, thresholds and the core cascade | [destroyable-segments-damage-and-thresholds.md](mechanics/destroyable-segments-damage-and-thresholds.md) |
| Units, movement, weapons | [unit-battleengine-gameplay-static-contract.md](mechanics/unit-battleengine-gameplay-static-contract.md) |
| Unit and Battle Engine damage, repair, shields, invulnerability and contact | [unit-damage-and-contact.md](mechanics/unit-damage-and-contact.md) |
| Unit destruction: the death sequence and removal | [unit-destruction.md](mechanics/unit-destruction.md) |
| Local multiplayer | [local-multiplayer-static-runtime-contract.md](platforms/local-multiplayer-static-runtime-contract.md) |
| Career progression bridge | [career-progression-static-bridge-contract.md](saves/career-progression-static-bridge-contract.md) |
| Level 100 final wave: turrets, Missile Pod locks, crosshair refresh, seeking rounds and RNG-drawing owners | [level100-final-drone-wave.md](levels/level100-final-drone-wave.md) |
| Battle Engine weapon stores, charge law and firing state | [battle-engine-weapon-stores.md](mechanics/battleengine/battle-engine-weapon-stores.md) |
| Battle Engine auto-aim, launch position and cockpit Gun emitters | [battle-engine-aiming.md](mechanics/battleengine/battle-engine-aiming.md) |
| Level 100 construction order: shared draws, queued events and the first event flush | [level100-construction-order.md](levels/level100-construction-order.md) |
| World 110 construction order, the Level 100 to World 110 transition, first flush and player start | [world-110-construction-order.md](levels/world-110-construction-order.md) |
| Named waypoint paths: loading, start node, following and the Level 100 and World 110 routes | [waypoint-paths.md](mechanics/waypoint-paths.md) |
| Dropship flight: per-tick move, guide steering, turning and move orders | [dropship-flight.md](mechanics/dropship-flight.md) |
| Dropship landing: landing states, `Land()`, unloading, withdrawal, turret and AI schedule | [dropship-landing.md](mechanics/dropship-landing.md) |
| Walker dash: the retail timing window, its float32 frame table and the strafe roll | [walker-dash.md](mechanics/battleengine/walker-dash.md) |
| CMSH `CPOS`/`CORI` identity | [cmsh-cpos-cori-identity.md](formats/cmsh-cpos-cori-identity.md) |

Per-function contracts sit beside their subsystem: [Battle Engine](mechanics/battleengine/contracts/README.md),
[world](engine/world/contracts/README.md), [unit AI](mechanics/ai/README.md), [career](mechanics/career/README.md)
and [save functions](saves/by-function/README.md). Function-level notes that were mostly records of the research
process were removed from this repository; the decompilation's own per-function notes are not published, and earlier copies of most remain in the Toolkit's Git history (at pinned commit [`51129bab`](https://github.com/dlprentice/Onslaught-Career-Editor/tree/51129bab45489e5e45ee1c047cbcd8072bf4cc50), `reverse-engineering/`). [DECOMP-BOUND.md](DECOMP-BOUND.md) lists them.

Machine-readable tables:

- [MissionScript VM datatype/opcode schema](levels/scripting/missionscript-vm-datatype-opcode-schema.v1.json)
- [Mission script-command registry](levels/scripting/mission-script-command-registry.tsv)
- [Mission script-command declared signatures](levels/scripting/mission-script-command-signatures.tsv)
- [Battle Engine target-acquisition contract](mechanics/battleengine/battleengine-target-acquisition-static-contract-v1.json)
- [Walker transform/morph timing](mechanics/battleengine/walker-transform-morph-timing-v1.json)

## Reference and routing

| Document | Use it for |
| --- | --- |
| [Mapped systems](engine/mapped-systems.md) | From a system to its current smallest evidence owner. Start here when you know the subsystem but not the document. |
| [High-impact call chains](engine/high-impact-call-chain-appendix.md) | Static chains with their consequence spelled out, for example that loading a retail save can rewrite the boot-time options snapshot, and that resume or exit can persist both the career and `defaultoptions.bea`. |
| [Executable analysis](platforms/pc/executable-analysis.md) | PE identity, hashes, size, DLL imports, the D3D9 confirmation, and the Lost Toys/Encore branding. |
| [Controlled runtime observations](engine/controlled-runtime-observations.md) | What controlled runs of copied retail builds have measured, and their limits. |

## Boundaries for modders

- [Save/options boundary](saves/public-save-options.md)
- [Assets and modding boundary](formats/public-assets-and-modding.md)

The Modding & Content Toolkit (Content Catalogue, Content Inventory, format/modding tools and lore) is [onslaught-toolkit](https://github.com/dlprentice/onslaught-toolkit) (formerly `Onslaught-Career-Editor`); it does not patch executables. Its former standalone Companion GUI was retired on 2026-11-21 now that player-facing career, backup, audio/lore, mod and map-editor features live natively in [onslaught-ce](https://github.com/dlprentice/onslaught-ce) ([the Toolkit's PROGRAM.md](https://github.com/dlprentice/onslaught-toolkit/blob/main/docs/PROGRAM.md)). The
archived Godot rebuild (**PAUSED / FROZEN FOR LATER**) is [onslaught-godot](https://github.com/dlprentice/onslaught-godot).
