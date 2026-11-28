# MissionScript / IScript static contract

Status: active — bounded static contract; not runtime script proof
Last updated: 2026-11-28 (linked published sibling 144-entry native registry and SScriptFunction descriptor/signature tables, replacing stale not-published and incomplete-descriptor wording; earlier: corrected script loading row: synchronous CWorld__LoadScripts -> CMissionScriptObjectCode__ctor instead of misattributed CXBOXAsyncCache async loader; earlier: 2026-11-11 pointers to the script-native and runtime pages; earlier: Summary, Evidence and Specimen lines added; function-level note labels aligned)
Summary: The implementation-facing static contract for the retail MissionScript and IScript interpreter, and what that evidence does not prove.
Evidence: MEASURED (static) for the registry table layout, names, handlers, and declared `SScriptFunction` signatures/arities/return flags, graded in [mission-script-command-registry.md](mission-script-command-registry.md) and [mission-script-registry-corrections.md](mission-script-registry-corrections.md); the Goodie save offsets are graded in [goodies-system.md](../../saves/goodies-system.md); UNKNOWN for runtime command effects (and the VM does not check the declared table metadata at call time).
Specimen: pristine PC retail `BEA.exe`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

What the natives do and how a script runs are described in [the natives overview](native-behaviour.md) and [the runtime page](script-runtime-events-and-waits.md); this contract keeps the interpreter's static evidence.

This document is the implementation-facing owner for retail MissionScript and
IScript static evidence. Historical fixture plans and command-effect rollups are
available in Git history; the retained schemas and corpus indexes below are the
current sources.

## Evidence owners

- The exact 144-entry native registry
  ([`mission-script-command-registry.md`](mission-script-command-registry.md) and
  [`mission-script-command-registry.tsv`](mission-script-command-registry.tsv))
  records the corrected `0x0064ce20` table base, `0x40` stride, name field at
  `+0x00`, handler field at `+0x30`, and all 144 distinct
  `FollowWaypoint`-through-`IsOverWater` names and handlers;
  [`mission-script-registry-corrections.md`](mission-script-registry-corrections.md)
  and [`mission-script-command-signatures.tsv`](mission-script-command-signatures.tsv)
  publish the complete `SScriptFunction` descriptor layout, declared arity,
  argument types, and return flags/types for all 144 commands.
- [`missionscript-vm-datatype-opcode-schema.v1.json`](missionscript-vm-datatype-opcode-schema.v1.json)
  records the bounded opcode, datatype, and VM inventory.
- The PC demo/retail opcode-factory lineage (archived research record, not published)
  independently fixes all 27 factory cases to paired strict RTTI instruction
  classes and slot-0 executors while keeping eight runtime effects open.
- `IScript.cpp.md` (in the decompilation notes, not yet published),
  `ScriptObjectCode.cpp.md` (in the decompilation notes, not yet published), and
  `EventFunction.cpp.md` (in the decompilation notes, not yet published) retain
  function-level identities and call relationships.
- [`msl-scripting.md`](msl-scripting.md) retains
  reusable syntax and representative corpus observations. Per-level counts and
  mappings are queried from the source corpus when needed instead of being
  tracked as generated inventories.

## Static surfaces

| Surface | Bounded static contract |
| --- | --- |
| Command registry | `gScriptFunctions__initbody` (`0x0052ff30`, earlier `ScriptCommandRegistry__InitBuiltins`) populates all 144 `SScriptFunction` descriptor slots at `0x0064ce20`. The complete descriptor layout (name, declared arity, return flag, seven declared argument-type slots, declared return type, and handler) for all 144 commands is published in [`mission-script-registry-corrections.md`](mission-script-registry-corrections.md#the-registry-against-the-decompilation) and [`mission-script-command-signatures.tsv`](mission-script-command-signatures.tsv); at runtime the VM uses the call instruction's own count and return flag rather than reading those declared table fields. |
| VM dispatch | `CAsmInstruction__Spawn` (`0x0052d3d0`) creates 27 exact strict-RTTI instruction families for serialized opcodes `0x00..0x1a`; `CDataType__Create` (`0x0052ec60`) creates datatype families; `CVM__Run` (`0x00539b00`) and `CInstructionOP_CALL__Execute` (`0x0052ea40`) form the interpreter/call spine. Eight executor effects remain open. |
| Event lifecycle | `IScript__PostEvent` → `CScriptEventNB__PostEvent` → `CEventFunction__Execute` → `CVM__CallFunction` is the static event path. |
| Script loading | `CWorld__LoadScripts` (`0x0050ac70`) synchronously constructs `CMissionScriptObjectCode` (`0x00538ec0`, via `new(MT_SCRIPT) CMissionScriptObjectCode(file)`) from a `CDXMemBuffer`; `CMissionScriptObjectCode` has only `scalar_deleting_dtor` (`0x00538ea0`), `ctor` (`0x00538ec0`), `Clone` (`0x00539040`), `dtor` (`0x005391a0`), and `LoadSpawnedMeshes` (`0x005392a0`). Earlier notes misattributed the adjacent `CWaitingThread` loader (`CXBOXAsyncCache__Run` `0x00539ca0`, `CXBOXAsyncCache__LoadFile` `0x00539dc0`, used by `CFEPGoodies`, not mission scripts) as `CMissionScriptObjectCode__StartLoadAsync` / `LoadAsync`. |
| Object bridge | `GetThingRef` and `SpawnThing` bridge scripts to world/thing/spawner systems; corpus name matches do not prove runtime object identity or spawning. |
| Save bridge | `SetGoodieState` / `GetGoodieState` use one-based script indices. For supported displayable entries, `save_index = script_index - 1` and the true-view dword offset is `0x1F46 + 4 * save_index`. Reserved Goodie rows remain preserve-only. |
| Player/HUD/audio commands | Static handler/name evidence exists for score, stealth, cockpit, objective, message, audio, HUD, variable, camera, vector/range, and thing-value families. It does not prove visible/audible effects. |

Representative descriptor families include slot operations, objective outcome,
message/audio, Goodie state, camera/position, vector/range helpers, thing-value
helpers, HUD/variable display, and player-state/score. The current exact
registry contains 144 distinct names and handlers; older generated schema
geometry that began at the first handler field is retained only in Git history.

## Corpus use

Copied mission inputs are allowed only as ignored local evidence. Public files
retain aggregate command/event/name usage and case-sensitive tokens. Corpus
presence establishes that a token occurs in a copied sample; it does not prove
which resource the retail runtime selects or what the command does at runtime.

## Claim boundary

This contract supports parsers, schema work, save-index disambiguation, and
scoped reconstruction planning. It does not prove runtime MissionScript
execution, command effects, event outcomes, mission win/loss behavior, visible
HUD/camera output, audio playback, live loose-script selection, exact concrete
layouts, source-body identity, executable patch behavior, or rebuild parity.
