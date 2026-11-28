# Mapped systems

Status: active — routing table
Last updated: 2026-11-28 (updated related code paths after the 2026-11-21 Companion retirement and Toolkit repurposing)
Summary: the smallest current evidence owner for each system, and where related code lives in the public projects.

This page routes implementation work to the smallest current static evidence
owner. It is not a function-completion ledger and does not promote static
analysis to runtime proof.

Related code lives in the [onslaught-ce](https://github.com/dlprentice/onslaught-ce) native port (`port/`), the
[Onslaught-Career-Editor](https://github.com/dlprentice/Onslaught-Career-Editor) Modding & Content Toolkit (`tools/`), and
the [onslaught-godot](https://github.com/dlprentice/onslaught-godot) rebuild (`OnslaughtRebuild.Parity` is its simulation,
`OnslaughtRebuild.Host` its presentation). The standalone Companion (`companion/` in Onslaught-Career-Editor at commit
`51129bab`) was retired on 2026-11-21 after its player-facing features moved into Onslaught CE. A name in the last column
is where to look, not a statement that the code cites the page; "none" means the named repository has no such code.

## Canonical system owners

| System | Evidence owner | Related code |
| --- | --- | --- |
| Career save layout, grades, unlocks, kills | [`../saves/README.md`](../saves/README.md) | onslaught-ce `port/game/ce_career_view.cpp`, `ce_career_edit_page.cpp`, `ce_import_career_page.cpp` (the retired Companion's `CareerSave.cs` at `51129bab` and AppCore's `BesFilePatcher` at `4ac3c9ae` before them) |
| Options and control bindings | [`../saves/save-options-startup-compatibility.md`](../saves/save-options-startup-compatibility.md) | onslaught-ce `port/game/ce_video_options.cpp`, `ce_quality_options.cpp`, `ce_dodge_binding.cpp`, `ce_gamepad.cpp`, and Toolkit `tools/options_entries_decode.py` (the retired Companion's `OptionsFile.cs` at `51129bab` and AppCore's `ConfigurationEditorService` at `4ac3c9ae` before them) |
| Executable identity and patch regions | [`../platforms/pc/executable-analysis.md`](../platforms/pc/executable-analysis.md) and focused patch notes | none now; the retired AppCore patch catalogue and `BinaryPatchEngine` used it |
| BattleEngine movement, morph, weapons, units | [`../mechanics/unit-battleengine-gameplay-static-contract.md`](../mechanics/unit-battleengine-gameplay-static-contract.md) | onslaught-godot `OnslaughtRebuild.Parity` and onslaught-ce `port/` |
| Target acquisition | [`../mechanics/battleengine/battleengine-target-acquisition-static-contract-v1.md`](../mechanics/battleengine/battleengine-target-acquisition-static-contract-v1.md) | onslaught-godot `OnslaughtRebuild.Parity` and onslaught-ce `port/` |
| PhysicsScript | [`../formats/physics-script-static-contract.md`](../formats/physics-script-static-contract.md) | onslaught-godot `OnslaughtRebuild.Parity` (`Physics`) and Toolkit `tools/physics_values_decode.py` |
| MissionScript / IScript | [`../levels/scripting/missionscript-iscript-static-contract.md`](../levels/scripting/missionscript-iscript-static-contract.md) | onslaught-godot `OnslaughtRebuild.Parity` (`Script`) and Toolkit `tools/` (`msl_compile.py`, `mission_script_inspect.py`) |
| Frontend, input, HUD | [`frontend/hud-frontend-overlay-static-contract.md`](frontend/hud-frontend-overlay-static-contract.md) | onslaught-godot `OnslaughtRebuild.Host` (`HudView`, `FrontEndView`) and onslaught-ce `port/game/ce_frontend.cpp` |
| Meshes, resources, render bridge | [`render/mesh-resource-render-static-contract.md`](render/mesh-resource-render-static-contract.md) and [`render/render-resource-bridge-static-contract.md`](render/render-resource-bridge-static-contract.md) | onslaught-godot `OnslaughtRebuild.Parity` (`Mesh`, `Render`) and `OnslaughtRebuild.Host` (`MeshView`), plus Toolkit `tools/` (`cmsh_grammar_walk.py`, `cmsh_static_preview.py`) |
| Texture/resource decode | [`../formats/texture-resource-decode-static-contract.md`](../formats/texture-resource-decode-static-contract.md) | Toolkit `tools/` (`dds_census.py`, `aya_texture_fidelity_census.py`, `content_inventory.py`) (the retired Companion's `DdsTexture.cs` at `51129bab` before them) |
| Audio, media, cutscenes, camera | `audio-media-cutscene-static-review-2026-05-26.md` (archived research record, not published) | onslaught-ce `port/game/ce_music.cpp`, `ce_catalogue_sounds.cpp`, and Toolkit `tools/` (`export_video_manifest.py`, `xap_bank_walk.py`, `media_readers.py`) (the retired Companion's `GameAudio.cs` / `MusicPage.cs` at `51129bab` before them). Nothing here for the camera |
| Assets, AYA chunks, mission text | [`../formats/game-assets-index.md`](../formats/game-assets-index.md) | Toolkit `tools/` (`content_catalog.py`, `content_inventory.py`, `aya_archive_inventory.py`, `export_asset_catalog.py`, `export_language_corpus.py`, `language_dat_decode.py`) and onslaught-ce `port/game/ce_asset_catalog.cpp` (the retired Companion's `AyaContainer.cs` and `tools/export_game_assets.py` / `BeaAssetExportHarness` at `51129bab` before them) |
| Local multiplayer evidence | [`../platforms/local-multiplayer-static-runtime-contract.md`](../platforms/local-multiplayer-static-runtime-contract.md) | onslaught-ce handles two-player split-screen pads and menus in `port/game/ce_gamepad.cpp` and `port/game/ce_frontend.cpp` (see `port/controller-input.md`) |
| Replay determinism and real-time dependence | [`runtime-time-dependence.md`](runtime-time-dependence.md) | none cites it yet. The measurements came from the contributor's own test harness (linked on that page); onslaught-ce's present clock (`port/platform/common/clock.cpp`) is related work in the same area |
| Function-level identities | `_index.md` (in the decompilation notes, not yet published) | source/evidence lookup |

## Claim boundary

Static evidence can establish addresses, call relationships, constants,
formats, and bounded structures visible in the analyzed specimen. It does not
by itself establish runtime behavior, exact object layouts, source-body
identity, patch safety, visual parity, online play, or reconstruction parity.

Stuart's source (the pinned `references/Onslaught` tree, which this repository does not contain) informs names and
hypotheses but is not retail Steam proof. Controlled runtime observations must
use a verified copied target and record specimen identity; proprietary payloads
and bulky captures remain outside Git.

When a finding changes product behavior, update the owning port, toolkit, or rebuild
code and its consequential focused test in that project. Do not create a new progress ledger,
wave mirror, generated inventory, or readiness report merely to restate these
owners.
