# Key Function Signatures

Status: active — quick reference for key source function signatures
Last updated: 2026-11-28 (named the active-reader accessor ToRead; earlier: corrected CPlayer::KilledEnemyThing, CCareer::SetSlot/GetSlot, GetGradeFromRanking, and IsCheatActive signatures against pinned references/Onslaught; earlier: 2026-11-06 raw stamp bytes removed; struct-layouts.md linked at its commit; the active-reader protocol marked as intended; the save-layout implication corrected; earlier: retired tools no longer described as current)
Source: function excerpts from Stuart Gillam's published Onslaught source (pin c3d8ac4, see engine/source/README.md), with the corrections noted below.
Summary: Key source function signature lookup.

## Grade Calculation (Career.cpp:1178)

```cpp
// references/Onslaught/Career.h:150, Career.cpp:1178
WCHAR CCareer::GetGradeFromRanking(float f) {
    char c;
    if (f == 1.f) c = 'S';
    else if (f <= 0.f) c = 'E';
    else c = 'D' - SINT(floorf(f * 4.f));  // A: [0.75,1), B: [0.5,0.75), C: [0.25,0.5), D: (0,0.25)
    // converted to WCHAR via ToWCHAR(...)
}
```

## Tech Slot Access (NO shift-16!)

```cpp
// references/Onslaught/Career.h:158-159, Career.cpp:1357-1408 (retail SetSlot at 0x004214e0)
BOOL CCareer::GetSlot(int num) {
    return (mSlots[num >> 5] & (1 << (num & 31))) != 0;
}
void CCareer::SetSlot(int num, BOOL val) {
    int i = num >> 5;
    int m = 1 << (num & 31);
    if (val == TRUE)
        mSlots[i] |= m;
    else
        mSlots[i] &= ~m;
}
```

## Cheat Detection (FEPSaveGame.cpp)

```cpp
// references/Onslaught/FEPSaveGame.cpp:545-565
BOOL CFEPSaveGame::IsCheatActive(int cheatno) {
    // strstr = substring match ANYWHERE in mSaveGameName (converted via FromWCHAR)
    return strstr(mungedname, cheatname[cheatno]) != NULL;
}
```

## Kill Tracking (Player.cpp)

```cpp
// references/Onslaught/Player.h:69, Player.cpp:270-278
void CPlayer::KilledEnemyThing(CUnit* thing) {
    if (thing->IsA(THING_TYPE_AIR_UNIT))    mThingsKilled[TK_AIRCRAFT]++;
    if (thing->IsA(THING_TYPE_VEHICLE))     mThingsKilled[TK_VEHICLES]++;
    if (thing->IsA(THING_TYPE_EMPLACEMENT)) mThingsKilled[TK_EMPLACEMENTS]++;
    if (thing->IsA(THING_TYPE_INFANTRY))    mThingsKilled[TK_INFANTY]++;
    if (thing->IsA(THING_TYPE_MECH))        mThingsKilled[TK_MECHS]++;
}
```

## Version Stamp

```cpp
// references/Onslaught/Career.cpp:1086-1089
static SWORD current_version_stamp() {
    return SWORD(CAREER_VERSION + (sizeof(CCareer) << 4));
}
```

**CORRECTED 2026-07-28 — the derivation was wrong; the value it named is right.**

This snippet previously carried the trailing line `// = 0x00004BD1` inside the
code block, attributing the retail stamp to the formula exactly as pinned. That
attribution is false. The old line is quoted here rather than deleted so a reader
who remembers it can tell it was corrected, not lost.

- **MEASURED** — the retail stamp is `0x4BD1`, measured from the fixture's first word
  in `tests_shared/fixtures/gold_career_save.bin` (10,004 bytes).
- **SOURCE** — `references/Onslaught/Career.cpp:22` declares
  `int CAREER_VERSION = 9 ;`, and nothing in the pinned corpus reassigns it. The
  only other occurrences are reads or comments: `Career.cpp:1049`, `:1075`,
  `:1085` (comment), `:1088`, and `Career.h:19` (`extern`).
- The formula **cannot** produce `0x4BD1` with that constant, for any integer
  `sizeof(CCareer)`. `0x4BD1 - 9 = 19400` and `19400 % 16 = 8`, while
  `(sizeof << 4)` is always a multiple of 16 — and stays one under the `SWORD`
  truncation, because 65536 is itself a multiple of 16.
- With the retail career block size `0x24BC` (9,404 bytes) the pinned constant
  yields `SWORD(9 + 150464) = 19401 = 0x4BC9`, eight short of the shipped stamp.

**INFERRED** — `0x4BD1` falls out of the same formula with `BASE_VERSION = 17`,
which is the derivation that
[`struct-layouts.md`](https://github.com/dlprentice/Onslaught-Career-Editor/blob/51129bab45489e5e45ee1c047cbcd8072bf4cc50/reverse-engineering/save-file/struct-layouts.md)
in Onslaught-Career-Editor at `51129bab` (a map its header marks superseded in part)
already records under "Version Stamp Calculation": "The console port uses
BASE_VERSION=17. The internal PC build used 9." That inference holds only if
`sizeof(CCareer)` is
`0x24BC` in the shipping build; it has not been measured against a retail binary
here, and this document does not assert it as measured.

So the snippet above is the **internal build's** version stamp, not retail's.
The [save format](../../saves/save-format.md) is the authority for the shipped stamp, which is
the field a save editor validates before touching a save.

## CSArray Template

```cpp
template <class T, int size>
class CSArray {
    T mItems[size];  // Raw array, no metadata
};
```

Implication: the CCareer core is a contiguous struct dump, with no length prefix or padding. A retail `.bes` adds a version word, an options block and a tail snapshot around that core ([save format](../../saves/save-format.md)).

## CActiveReader Smart Pointer

The comments below give the intended protocol, as the pinned declarations and the synthesis read it. They are not an observed sequence, and the delivery code that would run it is absent from the drop.

```cpp
CActiveReader<CUnit> mTarget;
// When target destroyed (intended protocol):
// 1. the reader's ToReadDied() is called
// 2. mToRead = NULL
// 3. ToRead() returns NULL
```

`ToReadDied()` is declared on `CGenericActiveReader` (`references/Onslaught/activereader.h:19`), which `CActiveReader<T>` derives from (`activereader.h:29`). `ToRead()` returns the stored pointer ([`references/Onslaught/activereader.h:40`](https://github.com/dlprentice/Onslaught/blob/c3d8ac464259942b83fa8aa7f867c856e77b734d/activereader.h#L40)). The generic `HandleEvent` that would deliver the deletion event is declared at `activereader.h:15` and never defined in the pinned drop. `Monitor.h`, the header that would define `CMonitor`, is absent ([synthesis](stuart-source-synthesis.md#active-readers-and-scheduled-deletion-safety)).
