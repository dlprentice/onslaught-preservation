# Walker dash: the retail timing window

Status: active — static contract for the [C# Godot rebuild](https://github.com/dlprentice/onslaught-godot)'s walker movement
Last updated: 2026-11-06 (archived Core column labelled and the live Parity owner cited; 2026-10-19 comparison cited; years added; source paths and glossary links added; earlier: neutral evidence wording)
Summary: a walker dash needs the opposite hard press to have started more than half of
`mDashTime` and less than `mDashTime` before (0.1 to 0.2 s). The pinned source has only the
0.2 s bound. The frame calculation assumes float32 event times and x87 single precision. At 20 event
frames per second it always admits an opposite press 3 frames earlier and never one 1 frame
earlier; one 2 or 4 frames earlier passes only on some frames, decided by rounding.
Evidence: MEASURED — instruction reads of the pristine specimen; SOURCE —
`references/Onslaught/BattleEngineWalkerPart.cpp`; EXECUTED — bounded native directional bodies below;
COMPUTED — the frame table below, from the byte-level predicate.
An earlier pass found the extra bound; a second review re-derived it from the bytes.
There is no runtime capture of a dash, and this pass has not measured the runtime
x87 control word.
Specimen: pristine `<maintainer evidence>/safe-copy-bea-pristine/BEA.exe.original.backup`, SHA-256
`74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

## The four gestures

`CPlayer::ReceiveButtonAction` calls one walker-part function per stick direction with the
stick value (`references/Onslaught/Player.cpp:421-441`). Each function works in two steps:

1. When the stick crosses `mDashStart` in its own direction, it records the event time.
2. When the stick crosses `mDashEnd`, it dashes if the opposite direction's recorded time is
   inside the window.

The event time is copied as a raw float32 dword from `0x00672fd0` (`EVENT_MANAGER` time).

| Function | Body | Call site | Records its time in | Window reads | Source window line |
| --- | --- | --- | --- | --- | --- |
| `Forward` | `0x00412d80-0x00412f66` | `0x004d3317` | `+0x34` (`0x00412de7`) | `+0x38` (`0x00412e1f`) | 140 |
| `Backward` | `0x00412f70-0x00413156` | `0x004d332c` | `+0x38` (`0x00412fd5`) | `+0x34` (`0x00413009`) | 186 |
| `StrafeLeft` | `0x00413160-0x0041335f` | `0x004d3341` | `+0x30` (`0x004131cb`) | `+0x2c` (`0x00413203`) | 236 |
| `StrafeRight` | `0x00413360-0x004135c1` | `0x004d3366` | `+0x2c` (`0x004133c9`) | `+0x30` (`0x004133fd`) | 290 |

The tuning statics keep the source's initial values (`references/Onslaught/BattleEngineWalkerPart.cpp:30-35`). In
the pristine `.data` they are:

| Static | Address | Value |
| --- | --- | --- |
| `mDashTime` | `0x006236ac` | 0.2f |
| `mDashStart` | `0x006236b0` | 0.9f |
| `mDashEnd` | `0x006236b4` | 0.8f |
| `mDashLength` | `0x006236b8` | 15 |
| `mDashFriction` | `0x006236bc` | 5 |
| `mDashVelocity` | `0x006236c0` | 25.0f |

## The window

All four functions compile the window the same way. In `StrafeLeft`:

```
0x00413203  fld   [esi+0x2c]          ; last = opposite hard-press time
0x00413206  fld   [0x00672fd0]        ; now
0x0041320c  fsub  [0x006236ac]        ; now - mDashTime
0x00413212  fld   st(1)
0x00413214  fcompp                    ; last against now - mDashTime
0x0041321b  jne   0x004132c8          ; last <= now - mDashTime: no dash
0x00413221  fld   [0x006236ac]
0x00413227  fmul  [0x005d85ec]        ; 0.5f
0x0041322d  fsubr [0x00672fd0]        ; now - 0.5 * mDashTime
0x00413233  fxch  st(1)
0x00413235  fcompp
0x0041323c  je    0x004132ca          ; last >= now - 0.5 * mDashTime: no dash
```

The same pair of tests appears in the other three functions:

| Function | First test | Second test |
| --- | --- | --- |
| `Forward` | `0x00412e1f-0x00412e37` | `0x00412e3d-0x00412e58` |
| `Backward` | `0x00413009-0x00413021` | `0x00413027-0x00413042` |
| `StrafeRight` | `0x004133fd-0x00413415` | `0x0041341b-0x00413436` |

So a dash needs:

    now - mDashTime  <  last  <  now - 0.5 * mDashTime

The source has only the left inequality (the test that the last hard-press time is later than the current event time less `mDashTime`, in `references/Onslaught/BattleEngineWalkerPart.cpp` lines 140, 186, 236 and 290). The right inequality is retail-only.

**Precision assumption.** With x87 single precision, the two differences are rounded to
float32 before the comparison. The retail control word at input dispatch has not been
captured; the expected precision below is an inference from device setup. Direct3D sets
the x87 to single precision on `CreateDevice` unless `D3DCREATE_FPU_PRESERVE` (`0x2`) is passed.
Retail never passes it:

- The device is created at `0x0052b2d6` (`IDirect3D9` vtable `+0x40`). Its flags are
  `[esi+0xc]`, optionally ORed with `0x100`.
- The behaviour table the device enumeration builds (`0x00529c21`, `0x00529cf8`,
  `0x00529dd2`, `0x00529ea9`) holds only `0x50`, `0x40`, `0x80` and `0x20`. None of them has
  bit `0x2`.
- The source adds `FPU_PRESERVE` only under `_DEBUG` (`references/Onslaught/d3dapp.cpp:338-341`).

The event time itself is `fl32(frame × 0.05f)` (`CEventManager.cpp.md` (in the decompilation notes, not yet published), `0x0044b600`) and does
not depend on the precision mode: the product fits in 48 bits, so it is rounded once. As a C#
predicate, with explicit casts to keep each difference in float32:

```csharp
static float EventTime(int frame) => (float)(frame * (double)0.05f);
static bool DashWindow(int nowFrame, int lastFrame)
{
    float now = EventTime(nowFrame), last = EventTime(lastFrame);
    return last > (float)(now - 0.2f) && last < (float)(now - 0.1f);   // 0.5f * 0.2f == 0.1f
}
```

## What that means per frame

Let `k` be the number of event frames between the opposite hard press and the dash press. This
counts one input sample per event frame.

| `k` | Retail, single precision | Pinned source | Archived Core rebuild, 2026-09-26 (`Simulation.cs:2366`, `hardMoveTick > tick - 4`; superseded) |
| --- | --- | --- | --- |
| 0, 1 | never | always | always (k = 1) |
| 2 | some frames: 10.5 % of the first 10 minutes, 12.1 % of the first hour; the first are 3, 6, 9, 21 and 42 | always | always |
| 3 | always | always | always |
| 4 | some frames: 22.3 % of the first 10 minutes, 6.1 % of the first hour; the first are 5, 7, 25, 28 and 30 | the same frames as retail | never |
| 5+ | never | never | never |

The Core column is superseded and cannot be checked against current source: its `hardMoveTick` check is in no current C# file in onslaught-godot or Onslaught-Career-Editor. The live simulation owner, OnslaughtRebuild.Parity, tests the window in `DashWindow` (`rebuild/OnslaughtRebuild.Parity/Things/BattleEngineWalkerPart.cs` in onslaught-godot): the last hard-press time must lie strictly between `now - DashTime` and `now - 0.5 * DashTime`, the same inequalities as above. The table does not tabulate that check per `k`.

The numbers are computed by applying the predicate to every frame `n` (the dash press) with
`last = EventTime(n - k)`:

```python
import numpy as np
f32 = np.float32
n = np.arange(72000); t = (n * np.float64(f32(0.05))).astype(f32)
def dash(k):
    now = t[k:].astype(np.float64); last = t[:-k]
    return (last > (now - np.float64(f32(0.2))).astype(f32)) & \
           (last < (now - np.float64(f32(0.1))).astype(f32))
```

If the difference were not rounded (extended precision), k = 2 would pass on 46 % of the first
hour and k = 4 on 62 %. The precision mode decides only those two rows.

## Roll on a strafe dash

The two strafe dashes are asymmetric, as in the source:

- `StrafeLeft` stores the roll value +0.08 with a single immediate store at `0x004132b4`; source line 246
  assigns the dash-boost roll constant to `mRollvel`.
- `StrafeRight` subtracts the same 0.08 from the roll field: a load, a subtraction and a store, at
  `0x004134ae-0x004134ba` (source line 300).

The 2026-09-26 review reported this in the rebuild (`Simulation.cs:2349-2359`, in the archived Core snapshot, which is not in the current public source tree);
that implementation was not rerun by the 2026-09-27 RE pass.

## September 27 complete-body recheck

All four complete bodies and the Player caller were freshly decoded on 2026-09-27 from the
pristine specimen above. They retain the two-sided timing window and asymmetric
roll writes. Constructor `00412bc0` binds the six `g_dash_*` registrations, while
the main initializer calls it at `00404faa` and stores its result at main `+0x578`.
This establishes the walker receiver independently of the saved names.

The three bodies Forward, Backward and StrafeLeft test main `+0x588` and multiply
all final movement-vector components by float `0.25` when nonzero. Their scaling
blocks start at `00412f22`, `00413112` and `0041331b`. The complete StrafeRight body
has **no corresponding flag read or scaling**; it reaches AddVelocity at
`004135b8` directly after forming the vector. This agrees with pinned source
lines 310–313: that branch changes the earlier scalar after constructing `move`,
then submits the unchanged vector. Preserve the asymmetry in a faithful rebuild.

Body SHA-256 values, in table order above:
`a1700e98ef7cac1fb13a7a2542e144dc2a0f2016d6a9f2670a91ca56c38312d2`,
`09f9c5709ff76e8956626a77c120dd906efb4e22aef93934b4efcbaabd75296e`,
`f73bf900aff3f6b19d141656b8432f72a385d3fc58b2e7c3cd2305058deaf206`,
`9872c30a8763e6aef8c5975c0055e934fe7ec4afeaab61e94da468ad9e1d918e`.
Private bodies/constants and complete caller witnesses are in
`<maintainer evidence>/test-runs/re-audit-20260926/walker/identity-leads-v2.json` and
`callers-v1.json`. The packet's candidate labels alone are not identity proof.
These are static findings, not a new dash/input experiment. The frame percentages in the per-frame table above were not recomputed by this 2026-09-27 recheck.

## Native slow-movement recheck — October 1

On 2026-10-01 the maintainer ran all four complete original directional bodies and their freshly compiled
candidates in native i386 probes. The primary vtable at `0x005d89c4` identifies
CBattleEngine through its RTTI; its ground-query and AddVelocity slots select the
actual `0x00401f70` and `0x00404170` helpers. Those execute, along with the original
Euler-matrix constructor at `0x004062d0`; no provider substitutes for their behavior.

The 408 cases cover finite inputs and yaws, zero initial velocity, [PC24](../README.md#shorthand-used-in-these-notes)/53/64, paired slow flags,
grounded/no-dash movement and airborne/active-dash early returns. Original and
candidate agree on receiver/configuration state and x87 flags in every case.
All 135 paired Forward/Backward/StrafeLeft cases quarter the velocity increment
when main `+0x588` is nonzero; all 45 right-strafe pairs retain the same increment.
Changing only the quarter-scale constant to one-half alters exactly those 135
slow cases. A bad virtual table and truncated input are refused. Full object/input
bytes, nonvolatile registers, stack canaries and x87 control/stack state are checked.

This executes the earlier static asymmetry; it does not measure a player's charging
state, physical input, dash activation, audio, subsequent world movement or live
precision. Right strafe has ten differing positions in its 624-byte candidate
section (the October 1 comparison). The later 2026-10-19 Parity run compared recorded output words for 1,864 dash cases and found them all equal ([onslaught-godot's parity record](https://github.com/dlprentice/onslaught-godot/blob/main/rebuild/PARITY.md), walker entry dated 2026-10-19); the two checks measure different things, so neither supersedes the other. Sampled agreement does not make right strafe an exact match. The other three
directional sections already match completely, and 42 focused exact controls remain.
The cheapest remaining player-level falsifier records the slow flag and resulting
velocity during the same charging action in all four directions on a retail copy.

Maintainer evidence:
`<maintainer evidence>/walker-strafe-root-20261001/slow-input/`.
`native-v01/receipt.json` SHA-256:
`309272f1a4bc382fb1100567e8ba6b50d645ac76467b351906b37bdc2a538f09`.

## Rotation and pitch use the yaw-right binding

Fresh complete-body inspection also identifies `00413660` and `004136e0` as
the source's Rotate and Pitch (`references/Onslaught/BattleEngineWalkerPart.cpp:347–356`), called
through the walker receiver at `004d337b` and `004d3390`. Their stack arguments
are consumed as floating-point operands, not converted from integers.

Both read the category at `0x008892f8 + 0x0c + 0x0c * (playerNumber - 1)`.
This is the selected player's slot in the **yaw-right action binding**, not
a weapon class. Initializer `00514233` supplies action 27 and default category
13 to receiver `008892f8`; `0042d271` stores the category at `+0x0c`.
The separate binding writer `004565f7` confirms the 12-byte slot stride.
Player construction stores its incoming number at `004d27b6`; assignment
publishes the player through the engine's `+0x574` monitored reference.

Categories 11 and 12 select float bits `3fd9999a` (approximately 1.7); every
other category selects `3f800000` (1.0). The input mapper's table at `0042e340`
sends categories 11/12 to `0042e04b`, which consumes mouse coordinates written
by the `0x200` message handler at `00523548/0052355c`. Categories 13/14 reach
that coordinate path through an extra gate, but **do not** select the 1.7
multiplier. Exact retail enum symbols are absent from the pinned header.
Pitch also reads this same yaw-right record; substituting its own pitch binding
would change the retail rule. The partial source lacks the multiplier.
The resulting writes are yaw velocity at main `+0x278` and pitch velocity at
main `+0x280`, rather than direct orientation-angle changes. The action and
category numbers in this section are decimal.

An independent re-decode, in the private evidence packet
`<maintainer evidence>/test-runs/re-audit-20260926/walker/control-binding-bodies-v1.json`,
checked all nine bodies; SHA-256
`43f43da67b4e7073634c3de610a4b1aa61ec2c475451607c1d52c929fc43e9f5`.
This establishes static ownership and selection, not the category chosen by
current user settings or actual input sensitivity in a running game.

## Open questions

| Question | Cheapest falsifier |
| --- | --- |
| Whether the game thread runs at single precision during play | In a copied runtime, break at `0x00413235` and read the x87 control word: precision bits 8-9 should be `00` |
| Whether one input sample reaches the walker per event frame | Count `CPlayer::ReceiveButtonAction` calls per `CEventManager::AdvanceTime` in a copied runtime, holding the stick steady; more than one per frame adds a `k = 0` case, which retail rejects |
| Whether a dash two frames after the opposite press follows the frame table | A two-frame left-right flick ending on a frame the table admits (for example frame 21) and on one it rejects (frame 20), with the walker's `+0x44` dash count logged |
| Player-level effect of slow movement on all four directions | The bounded native recheck above establishes the directional asymmetry; record the slow flag and velocity during an actual charging action to establish live reachability |
| Effect of the yaw-right binding category on rotation and pitch | Execute both original bodies on copied valid receivers with identical finite input, varying that binding between categories 11, 12, 13 and 14; compare the yaw/pitch velocity writes while preserving x87 state |
