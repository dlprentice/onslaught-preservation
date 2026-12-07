# Executable patches

Status: active — folder index
Last updated: 2026-11-06
Summary: Documented patches to the retail executable (widescreen, free camera, graphics gate and others): what each changes and what was observed.

## Documents

| Document | Summary |
| --- | --- |
| [Extra graphics feature gate patch](extra-graphics-feature-gate-patch.md) | Changing the `GEFORCE_FX_POWER` tweak default to `1` in a copied `BEA.exe` to enable the extra graphical features. |
| [Free-camera Aurore-gate bypass](free-camera-aurore-gate-bypass-patch.md) | Copied-executable rows that bypass the Aurore cheat gate on the free-camera toggle, plus keyboard camera rows; experimental. |
| [Frontend clear-screen color patches](frontend-clear-screen-color-patch.md) | Mutually exclusive rows that change the front end's clear-screen colour. |
| [Goodies gallery display override](goodies-gallery-display-unlock-patch.md) | Forcing the Goodies gallery display flag in a copied executable; save progression is unchanged. |
| [Pause-key default-row patch](pause-key-default-row-patch.md) | One immediate in the default single-binding table changes the default pause key; one bounded observation. |
| [Version overlay patch](version-overlay-patch.md) | The paired rows that show `V1.00 - PATCHED` in the version overlay. |
| [widescreen-diff-regions-28.tsv](widescreen-diff-regions-28.tsv) | Per-region table of the 28 widescreen-patch regions: offsets, bytes, owning function and role. |
| [Widescreen patch analysis](widescreen-patch-analysis.md) | The 28-region `BEA_Widescreen.exe` diff and what each region does. |
| [Windowed-mode analysis](../display/windowed-mode-analysis.md) | The two gates behind windowed launch. The analysis recommends the command line `-testeur -forcewindowed`; the startup-flow row (`force_windowed`) and the optional resolution-gate row are recorded there, and no maintained tool applies either. |
