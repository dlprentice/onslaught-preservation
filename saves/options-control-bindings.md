# Control Bindings (Options Entries)

Status: active bounded contract; complete remap/input acceptance pending
Last updated: 2026-11-28 (corrected 0x006290b4 to bool gKeytrapReleased = true with inverted polarity relative to earlier g_ControlRemapActive label, and aligned remap globals and control-binding/remap/CCareer__ReadOptions function names with onslaught-decomp; earlier: 2026-11-06 dead save-format pointer repaired; evidence and one label given for the notes)
Summary: original preset execution establishes initialized-table replacement and device fallback; separate reconstruction comparisons bound remapping and key capture on authored runtime bindings.
Source File: binary-derived contract; no exact partial-source body asserted. Binary: pristine `BEA.exe.original.backup`.
Evidence: MEASURED — selected pristine instructions, direct/composed preset controls and the separately dated remap/key-capture comparisons below; historical UI mappings retain their original limits.
Specimen: `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

This documents the **0x20-byte “options entries”** block in `.bes` / `defaultoptions.bea` and the BEA.exe code that reads/writes it.

The key finding is that these “options entries” are not generic settings blobs; they are **persisted control bindings** (two slots per action) plus a small remap state machine.

Related save-file doc: [`save-format.md`](save-format.md) ([Options entries](save-format.md#options-entries) and [Tail snapshot](save-format.md#tail-snapshot)).

## File Layout Summary

- Options entries start at file offset `0x24BE`.
- Steam build (retail) observed fixed **16 entries** (`N=16`) and a fixed file size of `0x2714` (10,004 bytes).
  - Internally the size logic is `0x2514 + 0x20*N`, but this project does **not** resize save files.
- Tail begins at `0x24BE + 0x20*16` (file offset `0x26BE`) and contains `g_ControlSchemeIndex` (tail + `0x08`).

## Independently rechecked preset behavior — September 19

`ApplyControlPreset` (`0x00453780`, formerly `Controls__ApplyPreset`) writes its full argument to `00677d70`,
then may replace binding records. It does not merely change how two immutable
saved slots are interpreted. The earlier description of distinct "scheme
layers" was insufficient for the actual initialized retail tables.

Original `00453460` creates one 16-record preset group at `00677af0` followed
by two sentinels. Original `00453630` creates a 16-record joystick fallback
table at `006778d0` followed by one sentinel; `006778d4` is its ID column,
not its record base. Original `00514210` creates 47 runtime records at
`008892d8`: 16 active and 31 inactive, then a sentinel. The initializers write
the active byte and leave padding bytes untouched; ordinary BSS supplies zero
padding. Neither table is recovered by reading these BSS addresses from disk.

| Scheme and initialized inputs | Rechecked result |
| --- | --- |
| `0` | Stores the scheme; preserves the runtime table and preset cursor. |
| `1` | Copies all 32 bytes of each preset row into the first matching runtime ID, including active/padding, ID and both slots. Ordinary matching rows already have a secondary slot, so enabled devices do not replace them on this path. |
| Positive `>=2`, no enabled detected device | Repeats the same group; the initialized table does not contain separate groups for schemes 2, 3 or 4. Selected cases 2 and 4 have the same final bindings as scheme 1. |
| Positive `>=2`, enabled detected devices | After the first group, substitutes fallback bindings using the first two enabled device indices and returns. Cases 2, 3 and 65535 have the same binding result with the same supplied hardware state. |
| Negative direct argument | Executes one group through the signed loop condition. This direct-call control is not a value produced by TailRead's zero-extended 16-bit field. |

The hardware predicate uses detected count `00888ff8` and nonzero **enable
flags** at `00889024 + index`. These bytes are user-toggleable: the rechecked
handler at `004d0420/004d0423` toggles one, clears eligible disabled-device
slots, then calls `ApplyControlPreset` at `004d0484`. They are not simply presence bits.
Counts in the isolated controls are explicitly bounded to `0..4`; `ApplyControlPreset`
itself has no such admission check.

The first enabled device replaces slot 0 (`+08..+13`) from the fallback row
and writes its index at `+08`. A second enabled device similarly replaces
slot 1 (`+14..+1f`). If only one exists, the original code writes **only
`+14 = -1` across all 47 runtime entries**, including inactive entries; the
remaining secondary-slot bytes survive. Disabled indices are skipped, and a
third enabled device is unused by this selection.

`FindControlBinding` ignores active status, chooses the first match and stops at ID `-1`.
Controlled missing, duplicate, inactive and early-sentinel IDs demonstrate
those effects and resulting size changes. A separate authored preset with
all secondary slots absent exercises the general secondary-slot fallback;
that is not the untouched shipped preset table.

The ordinary pause-menu selector has a count virtual returning 2
(`005de66c + 40 -> 004059c0`), with the generic selector clamping to `0..1`.
This is a freshly inspected static UI limit, not a file-format admission limit.
Older reports of real saves containing 3 or 4 remain inherited observations;
these controls derive higher scheme values privately from the real fixture.

The 20 direct controls retain nine unchanged bodies and have no intercepted
callees. They use original initializers and copy the real fixture's binding
rows into runtime memory with an explicitly authored setup; they **do not**
execute the career loader. Complete selected tables, guards and source
immutability are compared. A separate control populates all 31 inactive
secondary slots before execution and observes their field0 clearing while
the adjacent eight bytes remain intact. Commands and exact pins are in
[`VALIDATION.md`, "Original control preset behavior — September 19"](https://github.com/dlprentice/Onslaught-Career-Editor/blob/51129bab45489e5e45ee1c047cbcd8072bf4cc50/VALIDATION.md#original-control-preset-behavior--september-19).
The subsequent
[19-case Load/TailRead/ApplyPreset composition](save-options-startup-compatibility.md#original-loader-mutable-bindings-and-later-serialization)
executes actual positional binding loading and later original Save. An incoming
inactive row can reduce the next same-process load's consumed row count; an
incoming first sentinel truncates future table walks. Scheme 1 restores the
tested inactive row. These private negative controls show why the runtime table
is part of the load contract. They do not establish repeated drift across fresh
startups or authorize changing save length. Actual device enumeration, physical
input and complete player startup acceptance remain separate boundaries.

For tooling, custom scheme 0 preserves admitted manual bindings through this
preset helper. Selecting it is a deliberate settings change, not permission
to silently alter an unrelated saved scheme.

## Reconstructed RemapKey comparison — September 30

Fresh reads of the pristine specimen above show `004541e0..00454df1` contains
ten inline duplicate-binding scans (20 calls to the action-group helper at
`00454e00`) and 18 calls to `00454e90`. The reconstruction's former comment
claiming this retail body calls the clearing helper throughout was wrong.
The 1,968-byte reconstructed body is substantially shorter than retail's 3,089
bytes; it still receives no exact-match credit.

A frozen original-instruction comparison was independently inspected and rerun
by the maintainer. **120 cases agree** on the complete authored binding table,
capture/preset state and selected dispatch/callback/preset event order. Cases
exercise eight directional actions, six negative axis keys, both polarities,
fallback actions, both valid input slots and duplicate-clear admission controls
(immutable records, different devices/keys and already unbound slots).

Both images execute at `004541e0` in separate emulators. Six actual retail helpers
execute, with no function stubs or device calls. Candidate relocations are bound
to freshly read retail call/load operands; the 16 indirect dispatch sites admit
only callback `004540c0`. Data reads admit the authored records and six
instruction-bound switch tables. Stack accesses admit 120 bytes of initialized
scratch, with return-slot and surrounding canaries, completed return, stack
balance and preserved-register checks.

One deliberately wrong captured-polarity instruction changes an actual binding
record from `(device=0, type=5, key=-2, character=81)` to
`(-1, 4, -2, 81)`; the comparison detects the erroneous unbinding. Ten separate
refusal controls cover existing output paths, missing/wrong relocations,
unexpected/interior callbacks, escaped/incomplete execution, wrong BSS reads
and stack violations, including a write that preserves the canary's value.

This compares final state and the named event sequence, **not exact write order
or every helper-call order**. `ApplyControlPreset` executes only the preset-zero early
return; its nonzero behavior belongs to the earlier independent evidence.
`004565d0` is not executed here. Authored tables are not save files; this does not
establish persistence, physical input, UI behavior, RemapKeyTrap correctness,
complete equivalence or full branch coverage.

Private owner relative to `<maintainer evidence>`:
`<maintainer evidence>/build/fepcontrols-remap-20260930/frozen-v2/`.
Script SHA-256:
`b6fc88f060010dfb48584fb2d5c807cf7a4e3a007d38be19a3465b700de3a145`.
The script requires pinned source/COFF/parser inputs and records specimen-bound
relocations and helper/switch hashes. The maintainer's rerun is
`<maintainer evidence>/fepcontrols-remap-root-20260930/comparison.json`. Reproduce with the
existing `<maintainer evidence>/venv/bin/python -B`, the owner's `probe.py`, and `--out`
naming a new private directory whose parent already exists.

## Reconstructed key-capture comparison — October 1

The maintainer re-derived `00456190` from the pristine instructions and compared it with a fresh reconstruction
of `RemapKeyTrap`. **482 authored cases agree** on the complete binding/capture/preset state, release flag,
key-sink pointer, low-byte true return and selected callback/preset/key-sink/sound event order. The cases
include both valid input slots, mouse actions 58–77 with buttons 0–5, key-down admission, matched/unmatched
release, Escape, the ignored Windows keys, character capture with matching/mismatching scan codes, and
ignored/unknown event values. This does not claim every possible key, action, locale or device state.

Actual original helpers execute with no function stubs. The key-sink wrappers `005159c0`/`005135f0`
clear the pointer at `00889008`. The sound manager is explicitly disabled at `0089698c`, so the actual
`00468770` wrapper and `004e1910`/`004e1940` early-return paths execute without a device. Character conversion
executes the C-locale path of original `0055e673`, with `009d0998` explicitly zero. Nonzero sound/locale
fixture controls are refused on entry to unadmitted paths. Those fixture choices are not measurements of
current game initialization, audio behavior or non-C-locale behavior.

The two bodies run at the same address in separate emulator images. Retail's 1,056-byte code body has
switch data afterward; the candidate has 1,208 code bytes inside a 1,248-byte section. Its larger isolated
range overlaps the retail binding setter's location. The candidate inlines every setter and does not execute
that overwritten body; `004565d0..0045660e` is admitted only to the original run. This explicit boundary is
not a linked-replacement test. Code/table reads, initialized stack scratch (104 bytes), writes, return slot,
stack balance and saved registers are guarded.

Ten controls detect a changed captured type, enabled sound, non-C locale, incomplete execution, an
unadmitted BSS read, an uninitialized stack read, an out-of-bound stack write that preserves the canary value,
execution of jump-table data, a false return and an unexpected call. No instruction-order, every-write-order,
physical-input, whole-UI, serialized-file or full equivalence claim follows. The complete function remains
unmatched; all 31 existing exact FEPControls bodies are retained.

Private owner: `<maintainer evidence>/remap-keytrap-root-20261001/`.
`final-v04/comparison.json` SHA-256 is
`438898877c85728861117acd6ca5c7158bb99833b7ea302790fe6193e06ed545`;
its `probe.snapshot.py` SHA-256 is
`d0fb87d9fa965b9f808e7bdb5dd0ebc630a567372b3182ca6c4704f76e0d5bb4`.
The probe pins the source/COFF inputs, binds relocations to inspected retail operands and reuses the frozen
RemapKey memory/ABI guards. `probe.py --out NEW_DIRECTORY` runs with the existing private Unicorn Python;
existing output directories are refused. The initial exploratory run stopped at an overly short setter
extent; the corrected extent is independently visible through its `0045660d` return. The complete result
reproduced after tightening scratch admission to the observed bound.

## When these bindings apply in the selected retail body

This trips up testing if you only patch a `.bes` save:

- `CCareer::Load(source, flag)` at `0x00421200`:
  - Low flag byte zero (boot path for `defaultoptions.bea`): copies options entries (`0x24BE`) into the in-memory options table and calls `CCareer__ReadOptions` (`0x00420d70`, earlier `OptionsTail_Read`), which calls `ApplyControlPreset` after reading the tail scheme.
  - Low flag byte nonzero (career save load): **skips** options entries and the tail snapshot.
- The frontend load path `CFEPLoadGame__StartLoad` at `0x00461e20` calls `CCareer::Load(..., flag=1)` and may forward the original save buffer to `CFEPOptions__WriteDefaultOptionsFile(source, size)` when the post-page-call low byte at `0082b5b0` is zero.
  - Result: a patched `.bes` can update `defaultoptions.bea` for the **next boot**, but keybind changes generally won’t take effect until restart.

The independently executed [menu-to-startup handoff](save-options-startup-compatibility.md#original-menu-load-and-next-startup-composition)
demonstrates this distinction with supplied successful file operations. It does
not establish actual storage durability or real input remapping. The layout and
historical mapping sections below retain their earlier evidence; they are not
all newly reverified by these controls.

## Per-Entry Layout (0x20 bytes)

Each entry is 8 dwords:

| Offset | Type | Meaning |
|--------|------|---------|
| +0x00 | u32 | `active` flag in low byte (non-zero => entry is enabled/serialized) |
| +0x04 | s32 | `entry_id` (sentinel `-1` terminates in-memory table scanned by `FindControlBinding`) |
| +0x08 | u32 | slot0.field0 (often `0` for keyboard) |
| +0x0C | u32 | slot0.device_code (category enum used by UI formatting) |
| +0x10 | u32 | slot0.packed_key = `(vk<<16)\|scan` |
| +0x14 | u32 | slot1.field0 |
| +0x18 | u32 | slot1.device_code |
| +0x1C | u32 | slot1.packed_key |

Notes:
- In BEA.exe UI, `scan` (low-16) is used with `GetKeyNameTextA(scan<<16, ...)` to render key names.
- For letter keys, `vk` often matches ASCII/VK (e.g. `W` is `0x57`) and `scan` is a DIK/scan-like code (e.g. `0x11`).
- Arrow keys often appear as `vk=0`, `scan` set (e.g. `scan=0xCB` for left).

## Key Functions (BEA.exe)

| Address | Name | Notes |
|---------|------|------|
| 0x0042db10 | `FindControlBinding` | Returns pointer to 0x20-byte entry by `entry_id` (sentinel `-1`) |
| 0x00453460 | `sKeyPresets__init` | Initializes default dual-binding preset table at `0x00677af0` (+ two sentinels) |
| 0x00453630 | `sJoyBindings__init` | Rechecked initializer for joystick fallback records at `0x006778d0` (+ sentinel) |
| 0x00514210 | `CONTROL_BINDINGS__init` | Initializes 47-entry runtime binding table at `0x008892d8` (16 active, 31 inactive + sentinel) |
| 0x00453970 | `CControllerDefinition__ctor` | Initializes control-definition defaults/vtable for remap lifecycle helper object |
| 0x004539b0 | `CControllerDefinition__scalar_deleting_dtor` | Scalar deleting dtor wrapper for control-definition helper (`dtor` + optional free by flag) |
| 0x004539d0 | `CControllerDefinition__dtor` | Control-definition destructor body (key-sink reset gate + owned pointer cleanup) |
| 0x00453ac0 | `CControllerDefinition__ReceiveButtonAction` | Zero-body `RET 0x0c` vtable target (COMDAT-folded across unrelated script/datatype vtables) |
| 0x00453ad0 | `CControllerDefinition__Render` | Control-definition render/poll helper that calls `CControllerDefinition__RenderBindingsList` |
| 0x00453780 | `ApplyControlPreset` | Applies preset; updates `g_ControlSchemeIndex` and entry contents |
| 0x00453f50 | `ForEachFixedKey` | Maps `action_code` to `(entry_id, binding_type)` pairs and calls a callback |
| 0x004541e0 | `RemapKey` | High-level remap logic; sets globals used by callbacks |
| 0x00454e90 | `ClearDuplicateBinding` | Clears duplicates across entries/slots |
| 0x00455010 | `CControllerDefinition__RenderBindingsList` | Thiscall binding-list renderer; indexes persisted slots, formats key names, and triggers remap capture on click |
| 0x00456080 | `CControllerDefinition__BeginRemapCapture` | Begins input capture for a remap (snapshots baseline, schedules callback) |
| 0x00456060 | `RecordFixedKey` *(file-local callback)* | `ForEachFixedKey` callback: sets current `entry_id` / `binding_type` for UI rendering |
| 0x004565d0 | `SetControlBindingInput` | Writes one slot `(field0, device_code, scan, vk)` into an entry |
| 0x00456610 | `CControllerDefinition__GetWidth` | Control-definition getter on its receiver |
| 0x00456620 | `CControllerDefinition__GetHeight` | Control-definition row-height getter on its receiver |
| 0x00456630 | `CControllerDefinition__IsExpanded` | Reads the control-definition byte flag at `this+0x1c` |
| 0x00456640 | `CControllerDefinition__Refresh` | Clears the control-definition byte flag at `this+0x1c` |
| 0x004540c0 | `RemapFixedKey` *(file-local callback)* | `ForEachFixedKey` remap write-callback |
| 0x00456190 | `RemapKeyTrap` | Installed by `CControllerDefinition__BeginRemapCapture`; handles remap events, duplicate clearing, and binding writes. The October 1 isolated comparison bounds low-word key/event arguments, true low-byte return and selected paths; physical input, locale/audio behavior and general runtime acceptance remain open. The historical frontend trace covered 694 of 1,056 body bytes. |

## Remap helper interfaces (static, 2026-05-13)

These are static retail findings; they do not prove runtime remap input behaviour, the concrete
controller and control-definition layouts, or rebuild parity.

- `0x00453ac0` (`CControllerDefinition__ReceiveButtonAction`) is a COMDAT-folded zero-body `RET 0x0c` virtual
  target: unrelated script and datatype tables point at the same instruction sequence too.
- `CControllerDefinition__RenderBindingsList` (`0x00455010`) is a member (receiver in ECX) taking the column index,
  an unused row offset (float), the list's Y position (float) and an interactive flag.
- `CControllerDefinition__BeginRemapCapture` (`0x00456080`) takes the control-definition object in ECX.
- `SetControlBindingInput` (`0x004565d0`) is `__cdecl` and takes the slot index, entry id,
  field 0, device code, and 16-bit scan and VK codes.

## Controls__DispatchRemap Table

`ForEachFixedKey` (`0x00453f50`, formerly `Controls__DispatchRemap`; parameters `action_code, context, callback`) maps a UI-level `action_code` to one or more `(entry_id, binding_type)` pairs and calls:
`callback(context, entry_id, binding_type)`.

Observed mapping in BEA.exe:

| action_code | entry_id(s) | binding_type |
|------------:|-------------|-------------:|
| 0x3B | 0x1F | 9 |
| 0x3C | 0x20 | 9 |
| 0x3D | 0x1D | 9 |
| 0x3E | 0x1E | 9 |
| 0x40 | 0x1A | 9 |
| 0x41 | 0x1C | 9 |
| 0x42 | 0x19 | 9 |
| 0x43 | 0x1B | 9 |
| 0x45 | 0x10 | 9 |
| 0x46 | 0x11 | 9 |
| 0x48 | 0x12 and 0x13 | 10 and 9 |
| 0x49 | 0x14 | 10 |
| 0x4A | 0x21 | 8 |
| 0x4B | 0x15 | 9 |
| 0x4C | 0x3B | 8 |

## Remap Globals (BEA.exe)

The remap pipeline uses these globals:

| Address | Name | Notes |
|---------|------|------|
| 0x00677868 | `sRemapInput` *(earlier `g_ControlRemapSlotIndex`)* | Slot index `0/1` being edited |
| 0x0067786c | `sRemapAction` *(earlier `g_ControlRemapActionCode`)* | UI action code (drives dispatch table in remap callback) |
| 0x00677870 | `sRemapType` *(earlier `g_ControlRemapBindingType`)* | Binding type/category (4/5 etc) used to map device_code |
| 0x00677874 | `sRemapKey` *(earlier `g_ControlRemapVkScanPacked`)* | Captured key/character pair (`WORD mChar`, `WORD mKey`) used during capture/write-back |
| 0x00677878 | `sFixedType` *(earlier `g_ControlRemapCurrentBindingType`)* | UI renderer: binding type for the current row (set by `RecordFixedKey` at `0x00456060`) |
| 0x0067787c | `sFixedButton` *(earlier `g_ControlRemapCurrentEntryId`)* | Current entry ID used by the UI renderer |
| 0x00677d74 | `sKeyDown` *(earlier `g_ControlRemapArmed`)* | Key-down capture state flag (`bool`, initialized `false`; set `true` on `KEY_EVENT_DOWN` in `RemapKeyTrap`) |
| 0x006290b4 | `gKeytrapReleased` *(earlier misnamed `g_ControlRemapActive`)* | Inverted polarity (`bool`, initialized `true` = `1` when **not** remapping): `CControllerDefinition__Render` returns early when `gKeytrapReleased` is `true`; `CControllerDefinition__BeginRemapCapture` clears it to `false` (`0`) while remap key-capture is active, and completion/cancel/`~CControllerDefinition` restores it to `true` (`1`) and clears `PLATFORM.SetKeytrap(NULL)` |

## Notes

- Mapping `entry_id` to “semantic actions” is confirmed from the retail UI code path (the Key Functions rows above name both functions, and the dispatch table above is the observed mapping in the specimen named in the header): `CControllerDefinition__RenderBindingsList` (`0x00455010`) assigns `action_code = rowIndex + 0x37` and renders labels via `Localization_GetStringById(action_code)` (`0x00524830`), and `ForEachFixedKey` (`0x00453f50`) maps that `action_code` to the persisted `entry_id` values shown above.
- `RemapKeyTrap` (`0x00456190`, formerly `Controls__RemapCaptureKeySink`) is installed as a key-sink callback by `CControllerDefinition__BeginRemapCapture`.
