# Source File Organization

Status: active — quick reference for how Stuart's source files are organized
Last updated: 2026-11-06 (provenance line replaced; counts dated to the commit each was read at, with the c3d8ac4 count added; the not-provided heading and sub-counts corrected; the audit link made to the public Toolkit path; the Goodie wording corrected)
Source: the file layout of Stuart Gillam's published Onslaught source (pin c3d8ac4, see engine/source/README.md); counts below are dated to the commit each was read at.
Summary: Stuart source file organization lookup.

## Core Systems (52 files provided)

| File | Purpose |
|------|---------|
| Career.cpp/h | Save system, progression |
| Player.cpp/h | Kill tracking, state |
| thing.cpp/h | Base game object |
| actor.cpp/h | Movement, physics |
| engine.cpp/h | Render pipeline |
| game.cpp/h | Main loop, cheats |

## Frontend (FEP prefix)

| File | Purpose |
|------|---------|
| FEPGoodies.cpp | 232 Goodie descriptor initializers |
| FEPLoadGame.cpp | Console save loading |
| FEPSaveGame.cpp | Saving, cheat codes |
| PCFEPLoadGame.cpp | **EMPTY STUB** |
| PCFEPSaveGame.cpp | **EMPTY STUB** |

## Battle Engine

| File | Purpose |
|------|---------|
| BattleEngine.cpp/h | Player mech, god mode |
| BattleEngineJetPart.cpp/h | Flight physics |
| BattleEngineWalkerPart.cpp/h | Ground movement |

## Platform

| File | Purpose |
|------|---------|
| Platform.cpp/h | Base routing |
| PCPlatform.cpp/h | Win32 impl |
| PCController.cpp/h | DirectInput |

## Storage (PC is STUBBED!)

| File | Purpose |
|------|---------|
| MemoryCard.cpp/h | Abstract interface |
| PCMemoryCard.cpp/h | **STUB** |
| XBoxMemoryCard.cpp/h | Full impl |

## Not provided (total unknown)

**High Priority:**
- Unit.cpp, Mech.cpp, Cannon.cpp, Missile.cpp

**MissionScript (7 files in an archived note, unverified):**
- AsmInstruction.cpp (27 opcodes in that note, unverified)
- ScriptObjectCode.cpp

**Rendering (19 DX*.cpp in that note, unverified):**
- DXLandscape.cpp, DXShadows.cpp

**CITATION REPAIRED 2026-07-28 — and the figure it backed is now marked UNKNOWN.**
This line previously read, in full:

> See stuart-request-list.md for full inventory.

`stuart-request-list.md` **does not exist anywhere in this repository**
(`find . -iname 'stuart-request-list*'` outside `.git` returns nothing), so the
"117 of 169" figures and the missing-file list under the heading had no resolvable
backing at all.

- **UNKNOWN** — the total original file count (169) and the 117 not provided are
  inherited from an archived note that is not in this repository. Nothing here
  can confirm or refute them. What would settle it: the archived request list
  itself, or a statement from Stuart of the original project's file count.
- **MEASURED** — the pinned drop's own inventory, read on 2026-07-28 at commit `5352a81` from
  `git -C references/Onslaught ls-tree -r HEAD --name-only`: **108 entries — 52
  `.cpp`, 54 headers (53 `.h` + 1 `.H`), 1 `.md`, 1 `LICENSE`.** That confirms
  the "52 files provided" heading at the top of this document for that commit, and 52 + 117 = 169
  is internally consistent — but consistency is not evidence. At the current pin,
  `c3d8ac4`, the same listing (read 2026-11-06) has **131 entries — 62 `.cpp`,
  64 `.h` + 1 `.H`, 3 `.md`, 1 `LICENSE`**; its 23 extra files are mesh sources and two Markdown
  files added after `5352a81`.
- The current inventory posture is owned by
  [`reference-submodule-audit-2026-07-12.md`](https://github.com/dlprentice/Onslaught-Career-Editor/blob/51129bab45489e5e45ee1c047cbcd8072bf4cc50/reverse-engineering/source-code/reference-submodule-audit-2026-07-12.md),
  which is the place to look.

This matters more than a normal dead link: a missing-corpus inventory is what
decides whether a reimplementation ports from source or recovers from bytes.
