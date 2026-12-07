# CCareer__UpdateThingsKilled

Status: active function note
Last updated: 2026-11-06
Summary: `CCareer__UpdateThingsKilled` at `0x0041c180`: adds each mission's kill counts to the career totals, except on the training level.
Specimen: pristine `BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

> Address: 0x0041c180 | Source: `references/Onslaught/Career.cpp`

## Status
- **Verified vs Source:** Yes (matches `CCareer::UpdateThingsKilled()` in `references/Onslaught/Career.cpp`)

## Purpose
Accumulate per-mission kill counts into the career totals (`mKilledThings[5]`). Called after a mission ends (except training).

## Signature
A `CCareer` member with no arguments and no return value (`CCareer::UpdateThingsKilled()` in the source).

## Algorithm (Source-Accurate)

The source function is `CCareer::UpdateThingsKilled()` in `references/Onslaught/Career.cpp`, described here in words. It returns at once when the finished world is 100, the training level. Otherwise it visits the five kill categories (`TK_TOTAL` is 5) in index order. For each category it adds the finished level's count to the career total in `mKilledThings`, then logs one message with the category name, the level's count and the new total.

## Kill Counter Layout (CCareer offset 0x23F4)
Retail/Steam nuance:
- In-memory counters are dwords at `this + 0x23F4 + i*4`.
- The **lower 24 bits** are the integer kill payload.
- The **top byte** is metadata stored with a `0x80` bias (clamped on load for the first two counters).

This function adds per-level kills to the full dword, which preserves the top byte as long as the payload does not overflow `0x00FFFFFF`.

| Index | Category | CCareer Offset | Typical Unlock Thresholds |
|-------|----------|----------------|---------------------------|
| 0 | TK_AIRCRAFT | 0x23F4 | 25/50/75/100 |
| 1 | TK_VEHICLES | 0x23F8 | 100/200/300/400 |
| 2 | TK_EMPLACEMENTS | 0x23FC | 25/50 (75 only appears in combined unlocks) |
| 3 | TK_INFANTY | 0x2400 | 40/80/160 |
| 4 | TK_MECHS | 0x2404 | 20/40/80 (40 is used by 2 goodies) |

See also:
- The top-byte get and set accessors of the aircraft and vehicle counters; this document gives them no name
- [`kill-tracking.md`](../kill-tracking.md)

## File Encoding Note (Aligned vs True Dword View)
Retail `.bes` files include a 16-bit version word and CCareer is bulk-copied from `source + 2`. As a result, the **true on-disk dword boundaries** for these counters are at `fileOffset = CCareerOffset + 2` (e.g. aircraft at `0x23F6`).

The binary’s comparisons use: `kills_payload = (dword & 0x00FFFFFF)`.
See [`kill-tracking.md`](../kill-tracking.md) for the detailed reconciliation.

## Notes
- Critical for goodie unlocks based on kill thresholds
- Kill count offset was corrected Dec 2025 (was wrongly documented at 0x23A4)

## Related Functions
- [CCareer__UpdateGoodieStates](CCareer__UpdateGoodieStates.md) - Checks kill thresholds for unlocks
- [CCareer__Update](../../mechanics/career/CCareer__Update.md) - Calls this after mission
