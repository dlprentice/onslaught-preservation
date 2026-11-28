# BES Struct Layouts (Retail/Steam)

Status: active — quick reference for BES and CCareer struct layouts
Last updated: 2026-11-28 (aligned unlock gate name to CFEPLevelSelect__IsWorldUnlocked and removed stale "patchers in this repo" wording)
Summary: BES/CCareer struct layout lookup.

This is a concise reference for the **retail/Steam** `.bes` layout used by save editors targeting this build.

**True dword view reminder:** `BEA.exe` copies `CCareer` bytes from/to `file + 2` after a 16-bit version word, so patch using `file_off = 0x0002 + career_off`.

## CCareerNode (64 bytes)

A node is 64 bytes. Its field offsets and sizes are in the [`CCareerNode` table](save-format.md#ccareernode-64-bytes) of save-format.md. The attempt-count field (`mNumAttempts`, `+0x38`) is zeroed by `Blank` and never incremented; every gold-save node holds 0.

**Ranking bits (true view):**
- S: `0x3F800000` (1.0)
- A: `0x3F4CCCCD` (0.8)
- B: `0x3F19999A` (0.6)
- C: `0x3EB33333` (0.35)
- D: `0x3E19999A` (0.15)
- E: `0x00000000` (0.0)
- NONE: `0xBF800000` (-1.0)

## CCareerNodeLink (8 bytes)

A link is 8 bytes. `+0x00` is the raw link type (0 NOT_COMPLETE, 1 COMPLETE, 2 COMPLETE_BROKEN; preserve unknown values), and `+0x04` is the destination node index (0xFFFFFFFF for unused).

A node whose parent links are **all** `COMPLETE_BROKEN (2)` reads as LOCKED at the
retail `CFEPLevelSelect__IsWorldUnlocked` gate, which unlocks only on a parent link equal to
`COMPLETE (1)`. See
`struct-layouts.md` (archived research record, not published) for the
downgrade rule and [`career-graph.md`](career-graph.md)
for the gate; those documents carry the retail address, and this quick reference
deliberately does not repeat it, because a byte claim belongs with the specimen
that backs it.

**SUPERSEDED 2026-07-28.** The comment on `mLinkType` previously read:

> `// Raw (0/1 observed; preserve unknown values)`

That was true when written (this document's `Last updated` was 2026-04-29) and
has since been overtaken. A third value is observed and is load-bearing for the
campaign graph: [`save-format.md`](save-format.md)
(last updated 2026-10-22) records `+0x00` as "the link type/state (`0`, `1`, or
observed alternate-parent value `2`)", and `struct-layouts.md` (archived research record, not published) names
it `COMPLETE_BROKEN`. The enum is source-backed —
`references/Onslaught/Career.h:58-63` declares `ECNLinkType` with
`CN_NOT_COMPLETE`, `CN_COMPLETE`, `CN_COMPLETE_BROKEN`, written at
`Career.cpp:508` inside `CCareer::ReCalcLinks` (`Career.cpp:423`).

**What changed is the semantics, not the safety rule.** The old comment already
said "preserve unknown values", so an editor obeying it would not have clobbered
a `2`. What it failed to say is that a `2` *means* something: writing `1` over a
`2`, or leaving a `2` where a `1` belongs, changes whether a world unlocks.

## CGoodie (4 bytes)

A Goodie entry is 4 bytes, and its `state` is the raw value 0, 1, 2 or 3 in the true dword view.

Goodie states (true view):
- 0 = UNKNOWN
- 1 = INSTRUCTIONS
- 2 = NEW (gold)
- 3 = OLD (blue)

## Kill Counters (5 dwords)

Each counter is packed:

`stored = (meta << 24) | (kills & 0x00FFFFFF)`

Preserve `meta` when patching.

## Tech Slots (mSlots[32])

CCareer offset: `0x2408` (file offset `0x240A` in true view)

Slot N is bit N modulo 32 of the `mSlots` word at index N divided by 32.

Known slot meanings (from Stuart Gillam’s published source, pinned as the [README](../README.md) describes):
- 61: `SLOT_500_ROCKET`
- 62: `SLOT_500_SUB`

## Constants

The campaign has 43 levels, which the graph uses as 43 nodes and 86 links ([career-graph.md](career-graph.md)). The save reserves 100 node slots, 200 link slots, 300 Goodie slots and 32 `mSlots` words.
