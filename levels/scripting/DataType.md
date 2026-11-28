# DataType.cpp - Function Mappings

Status: active static function map
Last updated: 2026-11-28 (corrected thing-reader ownership and datatype vtable accessor names and slots; earlier: aligned datatype, destructor, opcode-spawn and allocator names and 0x0064cc58 string to onslaught-decomp; earlier: 2026-11-06 Interface column reduced to function names, with parameter lists and calling conventions removed; Evidence, Specimen and Terms added; earlier: 2026-10-22 decompiler-style signatures and research-campaign records removed)
Summary: the mission-script datatype classes (int, float, bool, string, position, thing pointer): factory,
vtables, operator slots, layouts and the GETTOP reassign rule.
Evidence: MEASURED — static reads of the pristine specimen's vtables, slot targets, debug strings and the factory's type-id mapping. Exact source identity, runtime MissionScript behaviour, layouts beyond the observed fields and rebuild parity are not established, as each section states.
Specimen: `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

> Source file: `MissionScript/DataType.cpp`. Debug source path strings: `DataType.cpp` at `0x0064cc80`,
> `DataType.h` at `0x0064c628`.

## Terms

- **GETTOP**: opcode 21 in the [opcode schema](missionscript-vm-datatype-opcode-schema.v1.json). The table below lists the slot its reassign path calls; the schema records its runtime effect as open.
- **POP**: opcode 6 in the same schema. The note below the GETTOP table says it deletes and replaces the value.
- **`symbol+8`**: the pointer at byte offset 8 of a script symbol, to the symbol's datatype object. The GETTOP note treats it as null before the first write.
- **Virtual slot `+0xNN`**: the entry at byte offset `0xNN` of an object's vtable, called through the object's vtable pointer. `+0x14` is the sixth vtable dword.
- **HIGH**: the confidence label on the GETTOP table's Body column. It marks a body that was independently re-read from the specimen on 2026-08-18 (the re-read is noted under the GETTOP heading). It grades that static reading, not runtime behaviour, which stays open.

## GETTOP assign slots — 2026-08-18

Independently re-read from specimen `74154bfa…` (file offset VA − 0x400000).
`CInstructionOP_GETTOP` (`0x0052e9c0`) calls virtual slot `+0x14` of the existing value, passing the peeked value,
when `[symbol+8]` is already live. Slot `+0x14` is the sixth vtable dword.

| Vtable | Class | `+0x14` | Table name | Body (HIGH) |
| --- | --- | --- | --- | --- |
| `0x005e4af8` | CInt | `0x0052d2a0` | `CIntDataType__Assign` | reads rhs through slot `+0x30`, stores EAX at `this+4` |
| `0x005e4ea4` | CFloat | `0x0052f170` | `CFloatDataType__Assign` | reads rhs through slot `+0x34`, stores the float at `this+4` |
| `0x005e4d50` | CBool | `0x0052e460` | `CBoolDataType__Assign` | reads rhs through slot `+0x3c`, stores AL at `this+4` |
| `0x005e4df8` | CThingPtr | `0x0052f430` | `CThingPtrDataType__Assign` | reads rhs through slot `+0x40`, then sets the reader at `this+4` (earlier notes labelled it `CThingPtrDataType__Print`) |
| `0x005e4da4` | CPosition | `0x0052f5d0` | `CPositionDataType__Assign` | reads rhs through slot `+0x44`, then copies four dwords onto `this+4..+0x10` (earlier `CPositionDataType__VFunc_5_0052f5d0`) |
| `0x005e4e4c` | CString | `0x004014c0` | `CThing__SampleFinishedPlaying` | COMDAT-folded `ret 4` no-op (earlier `SharedVFunc__NoOpOneArg_004014c0`) — a live string is **not** rewritten by GETTOP |

First write of a null `symbol+8` still clones through virtual slot `+0x48` (CString
clone is `0x0052f2c0`). POP still deletes and replaces. Only the GETTOP
*reassign* path is a no-op for strings. Authored reason open.

---

## Name corrections — 2026-07-28

Superseded in place against the 2026-07-27 function-name table, then aligned to
`onslaught-decomp`. The evidence grade, and the limits of what a corrected name
does and does not establish, are stated once at the area index (in the
decompilation notes, not yet published). Old cell text is quoted below rather
than deleted, so a reader who remembers the withdrawn label can tell it was
corrected and not lost.

| Address | Superseded label | Current name | Correction |
| --- | --- | --- | --- |
| `0x0052ea40` | `CAsmInstruction__ExecuteCall` | `CInstructionOP_CALL__Execute` | class prefix moved in the 2026-07-28 table (then `CInstructionOP_CALL__ExecuteCall`); suffix aligned to `onslaught-decomp` |
| `0x0052f430` | `CStringDataType__Print` | `CThingPtrDataType__Assign` | class prefix moved in the 2026-07-28 table (then `CThingPtrDataType__Print`); suffix corrected to `Assign` matching the 2026-08-18 body (assign via `CGenericActiveReader__SetReader` on `this+4`) |

---

## Overview

Debug strings in the retail binary name `DataType.cpp`. The classes below form the **mission script data type system**, a polymorphic class hierarchy for representing different data types (int, float, bool, string, position, thing pointer) used by the mission scripting engine.

The retained `missionscript-vm-datatype-opcode-schema.v1.json` accounts for the
six serialized datatype ids `1..6` (int, float, string, bool, thing pointer, and
position) created by `0x0052ec60 CDataType__Create`. Runtime datatype
behavior and exact layouts remain separate proof.

## String, thing-pointer and position slots

The `CStringDataType` and `CThingPtrDataType` tails, the shared `CDataType` scalar-deleting destructor wrapper and the
`CPositionDataType` arithmetic slots. This is static retail-binary evidence only; exact source identity, runtime MissionScript behavior, concrete layouts beyond observed fields, trailing CPosition dword semantics, and rebuild parity remain unproven.

| Address | Function | Evidence |
| --- | --- | --- |
| `0x0052f2c0` | `CStringDataType__Clone` | Allocates an 8-byte CString object, installs vtable `0x005e4e4c`, allocates/copies a heap string from `this+0x04`, and null-terminates the clone buffer. |
| `0x0052f360` | `CStringDataType__Equals` | Reads rhs through datatype vtable slot `+0x38` and compares the returned string against `this+0x04`. |
| `0x0052f430` | `CThingPtrDataType__Assign` | Reads the thing from rhs through slot `+0x40` and passes it to `CGenericActiveReader__SetReader` for the reader at `this+4` (earlier notes labelled it `CThingPtrDataType__Print`). Independently re-read 2026-08-18. |
| `0x0052f470` | `CThingPtrDataType__Clone` | Allocates an 8-byte thing-pointer datatype, copies `this+0x04`, registers the clone field with `GenericSPtrSet__Add` when needed, and installs vtable `0x005e4df8`. |
| `0x0052f550` | `CThingPtrDataType__scalar_deleting_dtor` | Calls `CThingPtrDataType__dtor` and frees `this` when `flags&1` is set. |
| `0x0052f570` | `CThingPtrDataType__dtor` | Removes `this+0x04` from the pointed object's `CSPtrSet` when present and restores base vtable pointer `0x005e4b4c`. |
| `0x0052f670` | `CPositionDataType__scalar_deleting_dtor` | COMDAT-folded scalar-deleting destructor wrapper reused by CInt/CFloat/CBool/CPosition vtable heads; calls `CPositionDataType__dtor` (`0x0052d390`) and frees `this` when `flags&1` is set. |
| `0x0052f690` | `CStringDataType__ctor` | String constructor from C string (earlier `CStringDataType__InitFromString`); installs CString vtable `0x005e4e4c`, allocates/copies `source_text`, null-terminates it, and returns `this`. |
| `0x0052f720` | `CStringDataType__scalar_deleting_dtor` | Calls `CStringDataType__dtor` and frees `this` when `flags&1` is set. |
| `0x0052f740` | `CStringDataType__dtor` | Frees the string buffer at `this+0x04` and restores base vtable pointer `0x005e4b4c`. |
| `0x0052f790` | `CStringDataType__ctor` | Stream constructor from `CDXMemBuffer` (earlier `CStringDataType__ReadFromBuffer`); reads a 4-byte length from the bytecode buffer, allocates `length+1`, reads string bytes, and appends a null terminator. |
| `0x0052f8a0` | `CPositionDataType__Subtract` | Reads rhs through datatype vtable slot `+0x44`, allocates a 0x14-byte CPosition object, installs vtable `0x005e4da4`, and stores observed x/y/z differences. |
| `0x0052f920` | `CPositionDataType__Multiply` | Reads rhs float through datatype vtable slot `+0x34`, allocates a 0x14-byte CPosition object, installs vtable `0x005e4da4`, and stores observed x/y/z scaled values. |

## Factory and float slots

`CDataType__Create` and the adjacent `CFloatDataType` arithmetic, comparison and assignment slots. This is static retail-binary evidence only; exact source identity, runtime MissionScript behavior, concrete layouts beyond observed fields, exact type enum names, and rebuild parity remain unproven.

| Address | Function | Evidence |
| --- | --- | --- |
| `0x0052ec60` | `CDataType__Create` | Factory called from `CSymbolTable__ctor` (`0x00539770`, inlining `CSymbol::CSymbol`); switches serialized `type_id` 1..6, installs observed datatype vtables, and reads initial payload bytes from `bytecode_reader`. Type 2 installs `CFloatDataType` vtable `0x005e4ea4`; type 4 installs the observed `CBoolDataType` vtable region `0x005e4d50`. |
| `0x0052ef50` | `CFloatDataType__Add` | Float add slot at data pointer `0x005e4ea8`; reads rhs through datatype vtable slot `+0x34`, allocates an 8-byte `CFloatDataType`, installs vtable `0x005e4ea4`, and stores the sum. |
| `0x0052efc0` | `CFloatDataType__Subtract` | Float subtract slot at data pointer `0x005e4eac`; reads rhs through slot `+0x34`, allocates an 8-byte `CFloatDataType`, and stores `this+0x04 - rhs`. |
| `0x0052f030` | `CFloatDataType__Multiply` | Float multiply slot at data pointer `0x005e4eb0`; reads rhs through slot `+0x34`, allocates an 8-byte `CFloatDataType`, and stores the product. |
| `0x0052f0a0` | `CFloatDataType__Divide` | Float divide slot at data pointer `0x005e4eb4`; reads rhs through slot `+0x34`, allocates an 8-byte `CFloatDataType`, and stores `this+0x04 / rhs`. |
| `0x0052f110` | `CFloatDataType__Equals` | Float equality slot at data pointer `0x005e4ebc`; reads rhs through slot `+0x34` and compares against `this+0x04`. |
| `0x0052f140` | `CFloatDataType__NotEquals` | Float inequality slot at data pointer `0x005e4ec0`; reads rhs through slot `+0x34` and compares against `this+0x04`. |
| `0x0052f170` | `CFloatDataType__Assign` | Float assignment slot at data pointer `0x005e4eb8`; reads rhs through slot `+0x34` and stores the returned float at `this+0x04`. |
| `0x0052f190` | `CFloatDataType__LessThan` | Float less-than slot at data pointer `0x005e4ec4`; returns whether `this+0x04 < rhs`. |
| `0x0052f1c0` | `CFloatDataType__GreaterThan` | Float greater-than slot at data pointer `0x005e4ec8`; returns whether `this+0x04 > rhs`. |
| `0x0052f1f0` | `CFloatDataType__LessOrEqual` | Float less-or-equal slot at data pointer `0x005e4ecc`; returns whether `this+0x04 <= rhs`. |
| `0x0052f220` | `CFloatDataType__GreaterOrEqual` | Float greater-or-equal slot at data pointer `0x005e4ed0`; returns whether `this+0x04 >= rhs`. |

## Int slots

The `CIntDataType` arithmetic and comparison head and the base destructor. This is retail-binary evidence only; exact source identity, runtime MissionScript behavior, concrete layouts beyond observed fields, and rebuild parity remain unproven.

| Address | Function | Evidence |
| --- | --- | --- |
| `0x0052d0a0` | `CIntDataType__Add` | Reads `rhs` through vtable slot `+0x30`, allocates an 8-byte CInt object, and stores the sum. |
| `0x0052d110` | `CIntDataType__Subtract` | Reads `rhs` through slot `+0x30`, allocates an 8-byte CInt object, and stores the difference. |
| `0x0052d180` | `CIntDataType__Multiply` | Reads `rhs` through slot `+0x30`, allocates an 8-byte CInt object, and stores the product. |
| `0x0052d1f0` | `CIntDataType__Divide` | Reads `rhs` through slot `+0x30`, allocates an 8-byte CInt object, and stores the integer quotient. |
| `0x0052d260` | `CIntDataType__Equals` | Returns `this+0x04 == rhs_value`. |
| `0x0052d280` | `CIntDataType__NotEquals` | Returns `this+0x04 != rhs_value`. |
| `0x0052d2a0` | `CIntDataType__Assign` | Stores the integer value returned by `rhs` at `this+0x04`. |
| `0x0052d2c0` | `CIntDataType__LessThan` | Returns `this+0x04 < rhs_value`. |
| `0x0052d2e0` | `CIntDataType__GreaterThan` | Returns `this+0x04 > rhs_value`. |
| `0x0052d300` | `CIntDataType__LessOrEqual` | Returns `this+0x04 <= rhs_value`. |
| `0x0052d320` | `CIntDataType__GreaterOrEqual` | Returns `this+0x04 >= rhs_value`. |
| `0x0052d390` | `CPositionDataType__dtor` | COMDAT-folded base/trivial destructor that restores the base `CDataType` vtable pointer (shared across `CDataType`/CInt/CFloat/CBool/CPosition). |

## Boolean datatype slots

Static evidence identifies three adjacent boolean datatype vtable slots.
The factory/type-id mapping installs `CFloatDataType` vtable `0x005e4ea4` for
type 2 and the observed `CBoolDataType` vtable region for type 4. Exact source
identity, concrete layouts, runtime MissionScript behavior, and rebuild parity
remain unproven.

| Address | Function | Evidence |
| --- | --- | --- |
| `0x0052e420` | `CBoolDataType__Equals` | Bool equality slot at data pointer `0x005e4d68`; `RET 0x4`, rhs read through datatype vtable slot `+0x3c`, compare against the byte at `this+0x04`. |
| `0x0052e440` | `CBoolDataType__NotEquals` | Bool inequality slot at data pointer `0x005e4d6c`; `RET 0x4`, rhs read through datatype vtable slot `+0x3c`, compare against the byte at `this+0x04`. |
| `0x0052e460` | `CBoolDataType__Assign` | Bool assignment slot at data pointer `0x005e4d64`; `RET 0x4`, rhs read through datatype vtable slot `+0x3c`, store returned byte at `this+0x04`. |

## Class Hierarchy (from RTTI)

```
CDataType                    (base class)
  +-- CIntDataType          (integer values)
  +-- CFloatDataType        (floating point; type-id 2 installs vtable 0x005e4ea4)
  +-- CBoolDataType         (boolean byte value; type-id 4 installs observed vtable region 0x005e4d50)
  +-- CStringDataType       (null-terminated strings)
  +-- CPositionDataType     (3D vector positions)
  +-- CThingPtrDataType     (deletion-monitored pointers to game things)
```

**RTTI Strings Found:**
- `.?AVCDataType@@` at 0x0064c598
- `.?AVCIntDataType@@` at 0x0064c5b0
- `.?AVCBoolDataType@@` at 0x0064cb20
- `.?AVCPositionDataType@@` at 0x0064cbe0
- `.?AVCFloatDataType@@` at 0x0064cc00
- `.?AVCThingPtrDataType@@` at 0x0064cc20
- `.?AVCStringDataType@@` at 0x0064cc40

## VTable Addresses

| Class | VTable Address | First Entry |
|-------|----------------|-------------|
| CIntDataType | 0x005e4af8 | CPositionDataType__scalar_deleting_dtor (COMDAT-folded at `0x0052f670`) |
| CFloatDataType | 0x005e4ea4 | CPositionDataType__scalar_deleting_dtor (COMDAT-folded at `0x0052f670`) |
| CStringDataType | 0x005e4e4c | CStringDataType__scalar_deleting_dtor |
| CBoolDataType / boolean result (observed vtable region) | 0x005e4d50 | CPositionDataType__scalar_deleting_dtor (COMDAT-folded at `0x0052f670`) |
| CThingPtrDataType | 0x005e4df8 | CThingPtrDataType__scalar_deleting_dtor |
| CPositionDataType | 0x005e4da4 | CPositionDataType__scalar_deleting_dtor |
| CDataType (base) | 0x005e4b4c | (abstract base) |

## Functions (37 in this section)

### Factory Functions

| Address | Name | Purpose |
|---------|------|---------|
| 0x0052ec60 | CDataType__Create | Factory - creates data type from type ID (1-6 switch) |

**Type IDs in CDataType__Create:**
- 1 = CIntDataType (size 8, vtable 0x005e4af8)
- 2 = CFloatDataType (size 8, vtable `0x005e4ea4`)
- 3 = CStringDataType (size 8, vtable 0x005e4e4c)
- 4 = CBoolDataType / boolean result (size 8, observed vtable region `0x005e4d50`; slots include `0x005e4d64`, `0x005e4d68`, and `0x005e4d6c`)
- 5 = CThingPtrDataType (size 8, vtable 0x005e4df8)
- 6 = CPositionDataType (size 0x14, vtable 0x005e4da4)

### CDataType (Base Class)

| Address | Name | Purpose |
|---------|------|---------|
| 0x0052d390 | CPositionDataType__dtor | COMDAT-folded base/trivial destructor - sets vtable to base `CDataType` |
| 0x0052f670 | CPositionDataType__scalar_deleting_dtor | COMDAT-folded scalar deleting destructor wrapper |

### CIntDataType (Integer Values)

| Address | Name | Purpose |
|---------|------|---------|
| 0x0052d0a0 | CIntDataType__Add | Returns new CIntDataType with sum |
| 0x0052d110 | CIntDataType__Subtract | Returns new CIntDataType with difference |
| 0x0052d180 | CIntDataType__Multiply | Returns new CIntDataType with product |
| 0x0052d1f0 | CIntDataType__Divide | Returns new CIntDataType with quotient |
| 0x0052d260 | CIntDataType__Equals | Returns bool (this == other) |
| 0x0052d280 | CIntDataType__NotEquals | Returns bool (this != other) |
| 0x0052d2a0 | CIntDataType__Assign | Assigns value from other |
| 0x0052d2c0 | CIntDataType__LessThan | Returns bool (this < other) |
| 0x0052d2e0 | CIntDataType__GreaterThan | Returns bool (this > other) |
| 0x0052d300 | CIntDataType__LessOrEqual | Returns bool (this <= other) |
| 0x0052d320 | CIntDataType__GreaterOrEqual | Returns bool (this >= other) |

### CFloatDataType (Floating Point)

| Address | Name | Purpose |
|---------|------|---------|
| 0x0052ef50 | CFloatDataType__Add | Returns new CFloatDataType with sum |
| 0x0052efc0 | CFloatDataType__Subtract | Returns new CFloatDataType with difference |
| 0x0052f030 | CFloatDataType__Multiply | Returns new CFloatDataType with product |
| 0x0052f0a0 | CFloatDataType__Divide | Returns new CFloatDataType with quotient |
| 0x0052f110 | CFloatDataType__Equals | Returns bool (this == other) |
| 0x0052f140 | CFloatDataType__NotEquals | Returns bool (this != other) |
| 0x0052f170 | CFloatDataType__Assign | Assigns value from other |
| 0x0052f190 | CFloatDataType__LessThan | Returns bool (this < other) |
| 0x0052f1c0 | CFloatDataType__GreaterThan | Returns bool (this > other) |
| 0x0052f1f0 | CFloatDataType__LessOrEqual | Returns bool (this <= other) |
| 0x0052f220 | CFloatDataType__GreaterOrEqual | Returns bool (this >= other) |

### CStringDataType (Strings)

| Address | Name | Purpose |
|---------|------|---------|
| 0x0052f2c0 | CStringDataType__Clone | Creates copy of string data type |
| 0x0052f360 | CStringDataType__Equals | String comparison (strcmp) |
| 0x0052f690 | CStringDataType__ctor | Initialize from C string (earlier `CStringDataType__InitFromString`) |
| 0x0052f720 | CStringDataType__scalar_deleting_dtor | Scalar deleting destructor |
| 0x0052f740 | CStringDataType__dtor | Frees string buffer |
| 0x0052f790 | CStringDataType__ctor | Read string from `CDXMemBuffer` (earlier `CStringDataType__ReadFromBuffer`) |

### CPositionDataType (3D Vectors)

| Address | Name | Purpose |
|---------|------|---------|
| 0x0052f8a0 | CPositionDataType__Subtract | Returns new position (this - other) |
| 0x0052f920 | CPositionDataType__Multiply | Returns new position (this * scalar) |

### CThingPtrDataType (Deletion-Monitored Pointers)

| Address | Name | Purpose |
|---------|------|---------|
| 0x0052f430 | CThingPtrDataType__Assign | Assign / rebind the thing slot at `this+4` via `CGenericActiveReader__SetReader` (earlier table label `CThingPtrDataType__Print`) |
| 0x0052f470 | CThingPtrDataType__Clone | Creates a new datatype with its own reader registration for the same thing, when present |
| 0x0052f550 | CThingPtrDataType__scalar_deleting_dtor | Scalar deleting destructor |
| 0x0052f570 | CThingPtrDataType__dtor | Unregisters the reader from the monitored thing when present |

The `mThing` member is a non-owning `CActiveReader<CThing>`. It registers with the thing's `CMonitor`,
which clears the reader on shutdown or destruction. See [`src/MissionScript/DataType.h:165–181`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/MissionScript/DataType.h#L165-L181), [`src/activereader.h:11–41`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/activereader.h#L11-L41), [`src/Monitor.h:21–34`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/Monitor.h#L21-L34), [`src/Monitor.cpp:9–30`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/Monitor.cpp#L9-L30).

The `0x0052f430` row's earlier labels (`CStringDataType__Print`, then `CThingPtrDataType__Print`) are recorded in the [Name corrections](#name-corrections--2026-07-28) table above.

## Layouts

| Class | Size | Fields |
| --- | --- | --- |
| `CDataType` (base) | 4 | `+0x00` vtable |
| `CIntDataType`, `CFloatDataType`, `CBoolDataType` | 8 | `+0x04` the integer, float or bool value |
| `CStringDataType` | 8 | `+0x04` pointer to the NUL-terminated string |
| `CPositionDataType` | `0x14` | `+0x04` x, `+0x08` y, `+0x0C` z, `+0x10` a fourth float (use unknown) |
| `CThingPtrDataType` | 8 | `+0x04` `CActiveReader<CThing> mThing` (non-owning, deletion-monitored) |

## Error Messages

| Address | String |
|---------|--------|
| 0x0064cc58 | "FATAL ERROR: unknown data type to spawn" |
| 0x005fdc28 | "ERROR_INVALID_DATATYPE" |
| 0x005fe7e4 | "ERROR_DATATYPE_MISMATCH" |

## Related Functions (Not in DataType.cpp)

These functions reference DataType.cpp path but are from other source files:

| Address | Name | Source File | Notes |
|---------|------|-------------|-------|
| 0x0052d040 | CAsmInstruction__GetAttributeValue | AsmInstruction.cpp | Gets attribute, returns CIntDataType on error |
| 0x0052d3d0 | CAsmInstruction__Spawn | AsmInstruction.cpp | Creates instruction from opcode |

## Memory Allocation

All data types use `CDXMemoryManager__Alloc` (`0x005490e0`) for allocation with:
- Pool ID: `0x18` (`MT_SCRIPT`, used by `DataType.cpp`) or `0x76` (`MEMTYPE_SCRIPT`, used by inline `DataType.h` operators/clones)
- Line number tracking for debugging

## Notes

1. **Factory type-id mapping in the retail binary** - type `2` installs `CFloatDataType` vtable `0x005e4ea4`, while type `4` installs the observed `CBoolDataType` region containing `CBoolDataType__Assign`, `CBoolDataType__Equals`, and `CBoolDataType__NotEquals`. Exact original enum spelling remains unproven.

2. **Virtual method dispatch** — Datatype operations use these vtable byte offsets to read or clone operands. See [`src/MissionScript/DataType.h:33–59`](https://github.com/dlprentice/onslaught-decomp/blob/a02e9cce5371bac8d512898b629310768a6583f3/src/MissionScript/DataType.h#L33-L59).

   - `+0x30` = `GetInt()`
   - `+0x34` = `GetFloat()`
   - `+0x38` = `GetString()`
   - `+0x3c` = `IsTrue()`
   - `+0x40` = `GetThing()`
   - `+0x44` = `GetPosition()`
   - `+0x48` = `Clone()`
   - `+0x4c` = `GetType()`

3. **Exception handling** - All functions set up SEH (Structured Exception Handling) via ExceptionList manipulation

4. **Unwind handlers** - 6 exception unwind handlers at 0x005d69c0-0x005d6a63 reference DataType.cpp for cleanup

## Discovery Method

Found via xrefs to debug path string at 0x0064cc80. 19 total references:
- 7 in `CDataType__Create` (factory cases)
- 6 in Unwind@ exception handlers
- 6 in other DataType class methods
