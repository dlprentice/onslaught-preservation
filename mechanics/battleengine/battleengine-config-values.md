# BattleEngine Default Configuration Values

Status: active — quick reference for BattleEngine default configuration values
Last updated: 2026-11-28 (corrected CBattleEngineInitThing::mConfigurationId offset from +0x3bc to +0x3c0 and corrected spawn/configuration write path from CWorld__LoadWorld to CStart__Init -> CStart__SpawnBattleEngine -> CBattleEngine__Init -> CBattleEngine__UpdateConfiguration per onslaught-decomp; earlier: aligned CWorld__LoadHeader, CWorld__LoadWorld, and UBattleEngineConfigurations__Load names per onslaught-decomp; earlier: 2026-11-06 header in the repository format; the Level 710 script and unreceipted values marked; earlier: migrated into this repository)
Summary: BattleEngine default config and combat/movement constants.

Default values set in `CBattleEngineData::Initialise()`:

## Combat Stats

| Property | Default Value | Description |
|----------|---------------|-------------|
| `mLife` | 20.0 | Maximum health points |
| `mEnergy` | 2.5 | Maximum energy (also max shields in walker) |
| `mShieldEfficiency` | 90.0 | Percentage of damage absorbed by shields |
| `mStealth` | 0 | Stealth rating (reduces enemy lock range) |

## Velocity

These values are Stuart-source initialization defaults, not the active Steam
Level 100 profile. Copied-runtime Level 100 observation instead establishes a
`0.15` velocity cap, `0.7` retention, and equal forward/strafe response for that
specific released configuration. No receipt for that observation is published here, so these
Level 100 observations are unreproduced in this repository.

| Property | Default Value | Description |
|----------|---------------|-------------|
| `mMaxAirVelocity` | 7.5 | Maximum jet mode speed |
| `mMinAirVelocity` | 5.0 | Minimum jet mode speed |
| `mGroundVelocity` | 4.0 | Walker mode movement speed |
| `mMaxWalkVelocity` | 0.15 | Maximum walker velocity |
| `mWalkFriction` | 0.9 | Walker movement friction |

## Turn Rates

| Property | Default Value | Description |
|----------|---------------|-------------|
| `mAirTurnRate` | 2.0 | Jet mode rotation speed |
| `mGroundTurnRate` | 1.5 | Walker mode rotation speed |

## Energy Costs

| Property | Default Value | Description |
|----------|---------------|-------------|
| `mGroundEnergyIncrease` | 0.01 | Energy regen per tick on ground |
| `mMinAirEnergyCost` | 0.1 | Energy drain at minimum thrust |
| `mMaxAirEnergyCost` | 0.3 | Energy drain at maximum thrust |
| `mMinTransformEnergy` | 1.0 | Energy required to transform to jet |
| `mRollEnergyCost` | 1.0 | Energy cost for barrel roll |
| `mLoopEnergyCost` | 1.0 | Energy cost for loop maneuver |

## Default Weapons

### Walker Mode
1. "Vulcan Cannon 1"
2. "Pulse Cannon Pod"

### Jet Mode
1. "Vulcan Cannon 1"
2. "Missile Pod"

### Special Weapons
| Property | Default Value |
|----------|---------------|
| `mPrimaryWeapon` | (empty) |
| `mAugWeapon` | (empty) |

## Weapon Stores

6 stores, each with:
- `mStoreHeat[n]` = false (ammo-based by default)
- `mStoreValue[n]` = 1000 (ammo/heat capacity)

## Assets

| Property | Default Value |
|----------|---------------|
| `mConfigurationName` | "Standard" |
| `mExplosion` | "Animated Explosion Emitter 2" |
| `mCockpit` | "cockpit2.msh" |
| `mLanguageName` | 1 |

## Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `kCurrentBattleEngineDataFormat` | 12 | File format version |
| `kBattleEngineStores` | 6 | Number of weapon stores |
| `kMaxConfigurations` | 20 | Maximum configuration slots |

## Source-To-Retail Layout Candidate

The current source-to-retail layout candidate combines Stuart source field order, x86 `GenericSPtrSet` shape, and read-only retail decompiles.

| Source field | Candidate retail profile offset | Current evidence |
| --- | ---: | --- |
| `mLife` | `+0x1c` | Retail profile apply copies profile `+0x1c` into the current life-like state. |
| `mEnergy` | `+0x20` | Retail profile apply and recharge paths consume profile `+0x20` as the max/current energy-like value. |
| `mGroundEnergyIncrease` | `+0x28` | Retail walker recharge path consumes profile `+0x28` as the recharge-like value. |
| `mMinTransformEnergy` | `+0x2c` | Retail cloak helper gates profile `+0x2c <= current energy`, matching the source transform/activation energy gate family. |
| `mStoreValue[0]` | `+0x88` | Retail per-slot readiness uses profile `+0x88 + slot * 4`. |
| `mStealth` | `+0xa0` | Source `Cloak()` gates on `mStealth > 0`; retail cloak helper gates on profile `+0xa0 > 0`. |
| `mLanguageName` | `+0xa4` | Source x86 layout places it immediately after `mStealth`. |
| `mConfigurationName` | `+0xa8` | Retail profile apply prints the profile name from `+0xa8`. |

This layout candidate does not prove all retail profile values or runtime cloak activation. It is strong enough to direct the next runtime wave toward selecting or identifying a profile with positive profile `+0xa0` before testing fire-while-cloaked behavior.

## Retail Profile Data Snapshot

A read-only parse of `data/battle engine configurations.dat` using the source loader order found six profiles and one positive-stealth profile:

| Profile | `mStealth` / profile `+0xa0` | Runtime implication |
| --- | ---: | --- |
| Racer | `0.0` | Not a cloak activation target. |
| Standard | `0.0` | Not a cloak activation target. |
| Sniper | `80.0` | Positive-stealth profile; next cloak runtime observer target. |
| Aquila Prototype | `0.0` | Not a cloak activation target. |
| Laser | `0.0` | Not a cloak activation target. |
| Blaster | `0.0` | Not a cloak activation target. |

This snapshot is derived evidence only. It does not prove that a runtime session has selected `Sniper`, and it does not prove cloak activation until the copied-profile observer sees the latch pass in a managed runtime run.

## Level 710 Configuration Evidence

Read-only inspection of `data/Resources/710_res_PC.aya` and the retail script
`Level710script.msl` (in the game data, not in this repository) provides the level-710
evidence below. The receipt for that inspection is not published here.

Derived findings:

- `WRES -> WRLD -> WDAT` identifies level `710`.
- `BSWD` has a structural `BattleEngineConfigurations` header table containing
  only `Sniper`.
- `RLWD` has a structural `BattleEngineConfigurations` header table containing
  `Standard`, `Sniper`, `Laser`, `Blaster`.
- `RLWD` references `Level710script`.
- `Level710script.msl` gates cloak tutorial text on
  `player.GetConfiguration() == "Sniper"`.

A static read of `CWorld__LoadHeader` (`0x0050d4c0`, earlier `CWorld__LoadWorldHeader`),
`CWorld__LoadWorld` (`0x0050b9c0`, which spawns initial things inline; earlier called
`CWorld__SpawnInitialThings`), `CStart__Init` (`0x004eae10`), and
`CBattleEngine__UpdateConfiguration` (`0x0040c650`) in
[onslaught-decomp](https://github.com/dlprentice/onslaught-decomp)
(`src/InitThing.h:869-917`, `src/Start.h:26-28`, `src/Start.cpp:44-47,52-59`,
`src/world.cpp:464-689`, `src/BattleEngine.cpp:89-97,3035`; matching
[`world-110-player-start-admission.md`](../../levels/world-110-player-start-admission.md))
shows how the configuration table and player configuration ID meet:

- `CWorld__LoadHeader` loads the level's header configuration table via
  `UBattleEngineConfigurations__Load` (`0x0040f180`, earlier `BattleEngineConfigurations__Load`).
- `CWorld__LoadWorld` does **not** spawn `CBattleEngineInitThing` or write `mConfigurationId`;
  instead it spawns `OID_CStart` (`CStart`) with a `CStartInitThing`.
- `CStart__Init` populates its embedded `CBattleEngineInitThing mInit` (`CStart +0x84`) —
  writing `mConfigurationId` at **`CBattleEngineInitThing +0x3c0`** (`CStart +0x444`, after
  the `0x3bc`-byte `CInitThing` and `CUnitInitThing::mStats` at `+0x3bc`; `mPlaneMode` is
  at `+0x3c4`) from `GAME.GetFrontEndSettings()->mPlayer1Configuration` /
  `mPlayer2Configuration` — and calls `CStart__SpawnBattleEngine` (`0x004eaf20`) →
  `CBattleEngine__Init` (`0x00404dd0`).
- `CBattleEngine__Init` copies `beInit->mConfigurationId` and calls
  `CBattleEngine__UpdateConfiguration`, which resolves the configuration pointer via
  `UBattleEngineConfigurations__GetConfiguration(mConfigurationId)` (`0x0040f2f0`).

This is setup evidence only; it does not yet prove a runtime transition into `Sniper`.

## Level Configuration Corpus Index

A read-only scan of numeric `data/Resources/*_res_PC.aya` archives parsed the
same structural header tables.

Current derived findings:

- 66 numeric level resources expose at least one base-world or runtime-world
  configuration table.
- Base-world `Sniper` appears only in levels `710`, `720`, `731`, and `732`.
- Runtime-world tables include `Sniper` for levels `710`, `720`, `731`, `732`,
  `741`, `742`, `800`, `850`, `851`, `852`, `853`, `854`, `855`, `857`, `859`,
  `860`, `861`, `862`, `863`, `864`, `865`, and `866`.

This narrows the next copied-profile cloak observer target list. It does not
prove runtime configuration selection or cloak activation.

The scan that produced these counts is not published here, so they are unreproduced in this repository.
