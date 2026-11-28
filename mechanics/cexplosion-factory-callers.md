# `UPhysicsManager::SpawnExplosion` caller family

Status: active, bounded static contract
Last updated: 2026-11-28 (aligned factory and all 22 caller function names to onslaught-decomp; earlier: 2026-10-22 private evidence paths generalised for the onslaught-preservation layout)
Evidence: MEASURED — pristine direct-call xrefs, exact function bodies,
configuration-field adapters, and strict RTTI/vtable owners; UNKNOWN — runtime
reachability and downstream effects outside the bounded callers.
Verdict: `0x0050FF10` (`UPhysicsManager__SpawnExplosion`, earlier bounded label `CWorldPhysicsManager__CreateExplosion`) is the explosion factory, and all 24 direct calls are
accounted for without retaining the disproved pickup interpretation.
Specimen: pristine Steam `BEA.exe`, SHA-256
`74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`

## Result

The correction of `0x0050FF10` from the historical
`CWorldPhysicsManager__CreatePickup` label to the explosion factory
`UPhysicsManager__SpawnExplosion` (earlier bounded label `CWorldPhysicsManager__CreateExplosion`) has a larger semantic consequence:
every one of its direct callers is an explosion path, not a pickup path.

The exact xref census contains 24 direct calls. Two lie in the recovered
`CRound__Unknown4d9f30` (`0x004D9F30`, earlier `CRound::ProcessImpactExplosionAndEffects`) switch body at `0x004DA521` and
`0x004DA6EA`; the other 22 belong to bounded functions. Strict RTTI resolves
the virtual owners/slots, while three tiny configuration adapters identify the
shared `CUnit` profile fields:

| Adapter | Profile field | Meaning |
|---:|---:|---|
| `0x00433D50` (`CUnitExplosion__Apply`) | `+0xE8` | `CUnitExplosion` |
| `0x00433D60` (`CUnitSmallExplosion__Apply`) | `+0xEC` | `CUnitSmallExplosion` |
| `0x00433D70` (`CUnitStompExplosion__Apply`) | `+0xF0` | `CUnitStompExplosion` |

The callers follow `onslaught-decomp`'s naming (`config/functions.tsv`; note that
`CDestroyableSegment__SpawnPickup` and `CFeature__SpawnPickup` retain their
source-derived method names even though their bodies spawn explosions via `0x0050FF10`):

| VA | Function (`onslaught-decomp`) | Explosion source / visible role |
|---:|---|---|
| `0x0040DFB0` | `CBattleEngine__Explode` | Resolves a configured explosion name, creates it, and dispatches its initializer. |
| `0x00415450` | `CBoat__Unknown96` | `CBoat` slot 96; uses `CUnitSmallExplosion` with boat-specific position logic. |
| `0x00417A40` | `CBuilding__StartDieProcess` | `CBuilding` death path (slot 50); uses `CUnitExplosion`. |
| `0x00428110` | `CComponent__Move` | `CComponent`/`CGillMHead` slot 66; activation path resolves the literal `Gill-M Claw Hit`. |
| `0x00442710` | `CDestroyableSegment__SpawnPickup` | Uses the owning unit's explosion, not a segment definition: it walks segment `+0x3c` → `+0x10` (the unit) → `+0x164` (its profile) and reads the profile's `+0xE8` ordinal (`CUnitExplosion`, table above), returning when the profile or the ordinal is 0 (`0x0044271e-0x0044273a`). |
| `0x00447120` | `CDropship__Move` | `CDropship` slot 66; door/child processing includes `CUnitSmallExplosion`. |
| `0x0044CDB0` | `CFeature__AddShutdownEvent` | `CFeature` slot 14; shutdown path creates the feature-data explosion. |
| `0x0044CEE0` | `CFeature__SpawnPickup` | Randomized transformed spawn from the feature-data explosion ordinal. |
| `0x0044E300` | `CFenrir__SpawnSurfaceExplosion` | Frame/height-gated attached `CUnitSmallExplosion`. |
| `0x00480340` | `CHiveBoss__Unknown95` | `CHiveBoss` slot 95; builds and dispatches a `CUnitSmallExplosion` context. |
| `0x00489B40` | `CInfantryUnit__StartDieProcess` | `CInfantryUnit` death path (slot 50); uses `CUnitExplosion`. |
| `0x0049FC10` | `CMech__Move` | Shared `CMech`/`CWarspite` slot 66; uses `CUnitStompExplosion`. |
| `0x004BA7F0` | `CMine__Unknown117` | Releases child/script state and creates `CUnitExplosion` (slot 117). |
| `0x004D7E60` | `CRocket__AddShutdownEvent` | `CRocket` shutdown path (slot 14) resolves literal `Big Rocket Explosion`. |
| `0x004DEEC0` | `CSentinel__Unknown95` | `CSentinel` slot 95; range/height-gated `CUnitSmallExplosion`. |
| `0x004DFAA0` | `CSimpleBuilding__Move` | Strict RTTI resolves `CSimpleBuilding` slot 66; motion/height path uses `CUnitSmallExplosion`. |
| `0x004F09B0` | `CTentacle__Move` | `CTentacle` slot 66; model/bone motion path uses `CUnitSmallExplosion`. |
| `0x004F1050` | `CTentacle__StartDieProcess` | `CTentacle` death path (slot 50); uses `CUnitExplosion`. |
| `0x004F4920` | `CThunderHead__Move` | `CThunderHead` slot 66; the long update includes `CUnitStompExplosion`. |
| `0x004F9260` | `CUnit__Unknown95` | Shared slot 95 across the unit hierarchy; context/range/height-gated `CUnitSmallExplosion`. |
| `0x004F9490` | `CUnit__Unknown96` | Shared slot 96 across the unit hierarchy; above-water `CUnitSmallExplosion`. |
| `0x004FD230` | `CUnit__SpawnExplosion` | Direct helper using `CUnitExplosion` and the unit's current position/allegiance context. |

## What this corrects

Older names and review prose described these routines as pickup creation,
drop-pickup behavior, or generic dispatch because the shared callee was
misidentified. The factory body instead allocates a `0x94`-byte object and
installs the strict `CExplosion` vtables. Its callers then invoke virtual slot
9, which strict RTTI identifies as `CExplosion::Init`. The registered
definition list used around these calls is the same explosion-definition list
joined to `CRoundExplosion`.

This is enough to advance the 21 newly corrected caller rows to the bounded level in
the maintainer's evidence register (that register's scale is not published here); `CDestroyableSegment__SpawnPickup` (`0x00442710`, earlier bounded label `CDestroyableSegment::SpawnConfiguredExplosion`)
was already corrected by the preceding round/explosion batch. Historical
full-pass reports remain dated artifacts and may retain the old pickup names.

## Boundary and reproduction

The static result proves exact direct calls, configuration-field use, virtual
owner/slot placement where listed, creation of a `CExplosion`, and the visible
initializer dispatch. It does not prove that every branch is reachable in a
released mission, which named explosion definition each authored unit selects,
the later collision targets, damage recipients, audiovisual result, or rebuild
parity.

The ignored reproduction owner is
`<maintainer evidence>/cexplosion-factory-callers-20260810-v1/`. Its 24-row `xrefs.tsv` is
SHA-256
`d8dbf296bddfd882c13429d8c0f7af5003c68d6bd674a4e39e8645a6cee656d8`.
The owner contains the exact 22 caller decompiles and the three configuration
adapter bodies used by this join.
