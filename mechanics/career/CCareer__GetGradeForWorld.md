# CCareer__GetGradeForWorld

Status: active function note
Last updated: 2026-11-28 (corrected caller attribution to Career.cpp Goodie unlock checks rather than mission select, and expanded GetGradeFromRanking citation from Career.cpp:1178-1195 to 1178-1202; earlier: aligned CCareer__GetNodeFromWorldNo 0x0041b8f0 per onslaught-decomp; 2026-11-06 Specimen line added, band table made half-open to match the source, placeholder named, pasted code described in words; earlier: removed private-evidence references)
Summary: `GRADE` (earlier `CCareer__GetGradeForWorld`) at `0x0041c330`: the letter grade for one world.
Specimen: `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

> Address: 0x0041c330 | Source: `references/Onslaught/Career.cpp`
>
> **This function is `GRADE`** (2026-09-29: the byte-matching decompilation compiles Stuart's `GRADE` in Career.cpp to this body). Earlier analysis called it `CCareer_T3_0041c330`.
> This page keeps its old title so existing references still resolve.

## Name demotion — 2026-08-17

The 2026-08-17 anchor audit
(`name-cohort-promotion-manifest-2026-08-17.tsv` (archived research record, not published))
found no `CCareer` type descriptor anywhere in the shipped image and no vtable
owning this VA, so the descriptive name lost its structural support and was
replaced by a neutral placeholder, `CCareer_T3_0041c330`, rather than by a second invented label.

Read that for exactly what it is. The audit graded *names* against RTTI and
vtable anchors; it did not open the body and it did not look at
`references/Onslaught/Career.cpp`. What it withdraws is the claim that the
image proves this address belongs to a class called `CCareer` and to a method
called `GetGradeForWorld`. What it leaves untouched is everything below, which
rests on the source correspondence and on the byte-level reading — a different
axis of evidence that this audit did not measure. `CCareer` has never had an
RTTI anchor here.

## Status
- **Verified vs Source:** Yes (source-equivalent helper; retail ABI differs) —
  unaffected by the demotion above, which measured RTTI anchors and not source
  correspondence

## Purpose
Get letter grade (S/A/B/C/D/E) for one world. Retrieves the mRanking value from a node and converts it to a display grade.

## Signature

Retail takes a pointer to an output grade byte and the world number, writes the grade into the
output byte and returns that pointer. Stuart's source declares the same helper as
`CGrade GRADE(int world_num)`, returning the grade by value.

## Grade Calculation
From the source (`references/Onslaught/Career.cpp:1178-1202`, `CCareer::GetGradeFromRanking`): a ranking of exactly 1 gives S; zero or less gives E; any other ranking gives D minus the rounded-down value of four times the ranking, so the letters run D, C, B and A as the ranking rises from zero to just below 1.

| Grade | Float Range |
|-------|-------------|
| S | 1.0 exactly |
| A | 0.75 ≤ f < 1.0 |
| B | 0.5 ≤ f < 0.75 |
| C | 0.25 ≤ f < 0.5 |
| D | 0 < f < 0.25 |
| E | f ≤ 0 |

## Notes
- Retail helper writes one grade byte into `out_grade` and returns `out_grade`
- Source-equivalent role matches `GRADE(int world_num)` (returns `CGrade` by value; when the world is not complete it passes `-9999` to `GetGradeFromRanking`, yielding `'E'`, `onslaught-decomp` `src/Career.cpp:689-705`)
- Called exclusively inside `Career.cpp` (directly and via `GRADE_OR_EVO`) by `CCareer::UpdateGoodieStates` to evaluate Goodie grade requirements; the mission select screen (`CFEPLevelSelect::Render`, `onslaught-decomp` `src/FEPLevelSelect.cpp:372-382`) reads `node->mRanking` directly and calls `CCareer::GetGradeFromRanking` instead

## Related Functions
- [CCareer__GetGradeFromRanking](CCareer__GetGradeFromRanking.md) - Core conversion logic
- `CCareer__GetNodeFromWorldNo` (`0x0041b8f0`, earlier `CCareer__GetNodeFromWorld`; in the decompilation notes, not yet published) - Gets node to read ranking from
