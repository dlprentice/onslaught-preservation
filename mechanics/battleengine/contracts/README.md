# Battle Engine contracts

Status: active — folder index
Last updated: 2026-11-28 (aligned 0x004080f0 link label to CBattleEngine__IsWalkerOnGroundOrObject per onslaught-decomp; earlier: 2026-10-22)
Summary: Per-function behaviour contracts for Battle Engine weapons, contact predicates, shock shake and collision shape.

## Documents

| Document | Summary |
| --- | --- |
| [CBattleEngine__CountActiveWeapons](CBattleEngine__CountFlag9CBySelectionMode__0040dc90.md) | mode-selected active-weapon count re-derived from the main dispatcher and complete Jet/Walker callees. |
| [CBattleEngine__DisableWeapon](CBattleEngine__DisableVolumeEntryGroupsByNameAndReselect__0040dc60.md) | source identity and ordered Walker/Jet byte-string forwarding re-derived from pristine instructions; failure and runtime limits remain open. |
| [CBattleEngine__EnableWeapon](CBattleEngine__EnableVolumeEntryGroupsByName__0040dc30.md) | source identity and ordered Walker/Jet byte-string forwarding re-derived from pristine instructions; failure and runtime limits remain open. |
| [CBattleEngine__GetImportance](CBattleEngine__GetGroundedControlFactor__0040e910.md) | retail GetImportance returns 5.0 when on ground and not on an object, otherwise 0.0; source identity and both contact predicates are resolved. |
| [CBattleEngine__IsWalkerOnGroundOrObject](CBattleEngine__IsWalkerGroundedOrCollision__004080f0.md) | mode-2 gate followed by short-circuit ground-or-object contact; the previous unknown virtual slot and timestamp predicate are resolved. |
| [CBattleEngine__AddShockShake](CBattleEngine__RandomizeOffsets4B8_4C0__00407940.md) | float threshold, replacement shake fields, separate engine/cockpit RNG and the retail no-op rumble boundary. |
| [CBattleEngine__SetCollisionShape](CBattleEngine__SetCollisionShape__004063b0.md) | exact pristine instructions and independently matching source identify `0x004063b0` as `CBattleEngine::SetCollisionShape`; the former weapon-effect label is retired. |
