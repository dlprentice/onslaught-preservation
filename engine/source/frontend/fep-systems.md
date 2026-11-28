# Frontend System

Status: active source map with retail cross-checks
Last updated: 2026-11-28 (fixed PCFEPLoadGame.h/PCFEPSaveGame.h commented-out method snippet to match pinned references/Onslaught instead of invented OnPageActivated()/ctor/dtor declarations; earlier: completed EFrontEndPage table with slot numbers, FEP_UNKNOWN/FEP_NUM_PAGES/FEP_TRANSITION/FEP_NONE, and retail PC slot 19 FEP_SCREEN_POS vs source FEP_CONTROLLER per onslaught-decomp src/FrontEndPage.h:11-42; fixed CGame::IsMultiplayer span to game.cpp:4011-4018 and clarified platform save-limit table; earlier: fixed Career.h:133 PC stub line citation for CCareer::SizeOfSaveGame() and retail EFEPState enum values FEPS_ACTIVE=0/FEPS_TRANSITIONING_TO=1/FEPS_TRANSITIONING_FROM=2/FEPS_INACTIVE=3 per onslaught-decomp FrontEndPage.h:45-51; fixed CFEPLoadGame::StartLoad() name from FEPLoadGame.cpp:128 / retail 0x00461e20 and exact pinned-source sizeof(CCareer) = 0x24B4 = 9,396 bytes / SizeOfSaveGame() = 9,398 bytes; corrected CAREER.Load/FRONTEND.SetAutoSave calls, CPCMemoryCard::GetCardInfo signature, FEP_DEVSELECT role, controller port assignment via mPlayer0ControllerPort, and CSystem__Init name against pinned references/Onslaught and onslaught-decomp; campaign range 100-800, B4K42 god-mode persistence, BUTTON_FRONTEND_CHEAT purpose, save-tooling wording; 2026-11-06 startup observations marked unconfirmed; uncited and contradicted claims corrected)
Summary: frontend pages, save/load pages, cheats, autosave, transitions and input constants from the pinned source, cross-checked against the retail executable where an address is given.
Evidence: SOURCE — pinned `references/Onslaught` files cited by line; MEASURED — retail addresses read from the pristine specimen; the startup-input observations below have no recorded capture.
Specimen: pristine `BEA.exe.original.backup`, SHA-256 `74154bfae14ddc8ecb87a0766f5bc381c7b7f1ab334ed7a753040eda1e1e7750`.

## Steam startup skip sequence

The retained static analysis below describes the normal input and `-skipfmv`
paths. Its copied-runtime observations lack recorded captures and remain
unconfirmed:

- Frontend page `12` is the object at `CFrontEnd + 0x4034` (retail runtime
  address `0x008A178C`) with vtable `0x005E49B4`. Its button handler at
  `0x0051B660` accepts virtual action `0x2C` while the page substate at `+0x0C`
  is zero. Its process function at `0x0051B6B0` also dispatches that action for
  a full-window mouse click and otherwise can time out to attract state `-3`.
  The vtable's RTTI is `.?AVCFEPIntro@@`. Some saved names from the earlier label set (see [how the findings were made](../../../history/README.md#how-the-findings-were-made)) still call this
  subobject `CFEPMultiplayerStart` (for example `0x0051b610`); they are wrong.
  The process function also dispatches `0x2C` by itself after 3.0 s when
  `[0x00662df4]` is nonzero (`0x0051b6d4`), and the timeout to attract is
  30.0 s (`0x0051b72f`).
- The retail default table at `0x00514210` maps action `0x2C` to Space and
  Enter (0-based rows 28 and 29). A copied-runtime observation says one focused
  Space press advanced page `12` to the letterboxed startup movie; no capture,
  input log or date was recorded for it, so treat it as unconfirmed.
- The fullscreen receiver at `0x004656E0` quits playback for virtual
  `BUTTON_SKIP_CUTSCENE` (`7`), whose retail defaults include Space, Enter,
  Escape, and numpad Enter; the playback loop also accepts transient left-,
  middle-, or right-mouse latches. The same unrecorded observation says a
  second focused Space press advanced the startup movie immediately to
  `click to start`, after which a click entered the main menu.

`CCLIParams__GetParams` (`0x00423BC0`) recognizes `-skipfmv` and writes
`1` to `0x00663050`. `CSystem__Init`
(`0x004EFB10`) checks that same global and branches around the startup
full-screen FMV group. The lower video-open path at `0x00541173` also avoids
`BinkOpen` while the flag is set. The flag is shared with the level-intro gate
in `CGame__RunIntroFMV` (`0x0046D890`); it is not limited to that function.

In a fresh app-owned Enhanced Copy (a copy of the game that the app owns, of the kind the retired WinUI app used; see
[the local multiplayer runtime contract](../../../platforms/local-multiplayer-static-runtime-contract.md)), the generated
launch plan and live process command line were `-res 1600 900 -skipfmv`, and a runtime read reported
`0x00663050 == 1` (no capture or log of this run is recorded either). No input was sent to the game. Unconfirmed: an
unrecorded observation says the first retail frame after the window became available was already `click to start`.
If that holds, the checked Steam build's `-skipfmv` path skips startup and level-intro FMV playback but does not bypass
the click-to-start frontend interaction, as the controlled Steam-copy runs summarised in
[the launch-option table](../../../platforms/command-line/cli-parameters.md) also state. A recorded capture or input log
of this launch, with the input sent, would settle the frame observation.

Without `-skipfmv`, the manual path the source suggests remains (unconfirmed): focus and observe,
Space, observe the startup movie, Space, observe `click to start`, then click.
This does not claim identical input tables or timing in other releases.

## Save/Load Frontend Pages (FEPLoadGame.cpp/h, FEPSaveGame.cpp/h, PCFEPLoadGame.cpp/h, PCFEPSaveGame.cpp/h)

> Analysis added December 2025

The frontend save/load system reveals critical details about save validation, cheat code implementation, and **why Stuart's source code does NOT contain the retail PC save implementation**.

### Class Structure

```
CFrontEndPage (base class)
    ├── CFEPLoadGame (load game - console implementation)
    ├── CFEPSaveGame (save game - console implementation)
    ├── CPCFEPLoadGame (PC - EMPTY STUB!)
    └── CPCFEPSaveGame (PC - EMPTY STUB!)
```

`CPCFEPLoadGame` and `CPCFEPSaveGame` derive directly from `CFrontEndPage`
(`PCFEPLoadGame.h:6`, `PCFEPSaveGame.h:6`), not from the console pages.

The console implementations (`CFEPLoadGame`, `CFEPSaveGame`) contain full save/load logic, while the PC-specific subclasses (`CPCFEPLoadGame`, `CPCFEPSaveGame`) are empty/commented stubs in this source snapshot, suggesting this internal PC snapshot was not wired for shippable save UI through these classes.

---

### Load Process Flow

The load game flow is remarkably straightforward:

```
CFEPLoadGame::StartLoad()   // FEPLoadGame.cpp:128; retail 0x00461e20
    │
    ├── Validate mSaveGameNumber != -1 (slot selected)
    │
    ├── Check memory card present and formatted
    │       └── MEMORYCARD.GetCardInfo()
    │
    ├── Allocate buffer via CAREER.SizeOfSaveGame()
    │       └── Returns sizeof(CCareer) + sizeof(SWORD) on non-PC builds (9,396 + 2 = 9,398 bytes in pinned Career.h, plus XBOX_BLOCK_SIZE on Xbox; stubbed to 0 on TARGET == PC) — 606 bytes smaller than Steam’s observed 10,004-byte envelope
    │
    ├── Read via MEMORYCARD.ReadSave()
    │       └── Copies raw bytes into buffer
    │
    ├── Validate version via CAREER.Load()
    │       └── Checks 16-bit version word at offset 0
    │
    └── Enable autosave on success
            └── FRONTEND.SetAutoSave(CFrontEnd::AUTO_SAVE_NORMAL)
```

---

### Save Validation: MINIMAL

**Current evidence (internal path + Steam behavior) indicates minimal validation:** the 16-bit version word at offset 0 is the only required check on the load path we’ve traced.

In outline: `CCareer::Load` reads the 16-bit version word at the start of the buffer, rejects the buffer if
it is not the current version stamp, and otherwise copies the `CCareer` structure from the bytes after the
version word. There is no CRC, checksum or magic-number check.

**What this means for save patching**:
- No integrity checking beyond version stamp
- In the internal/source path, CCareer is `memcpy`'d after version check; retail behavior must be confirmed in `BEA.exe` and includes extra persistence blocks.
- Any data that passes version validation is accepted
- **This helps explain why patching works**, but not as a full 1:1 model - in retail we preserve the version word `0x4BD1` **and** respect fixed size plus options/tail regions (the file often *looks* like `0x00004BD1` if you read the first 4 bytes as a dword and the next 16 bits are zero)

**Security implications**:
- Save files are trivially modifiable
- No anti-tampering measures
- Console ports typically have stricter validation (Xbox has XCALCSIG), but PC bypasses this

---

### CRITICAL: Cheat Codes are NAME-based

**Scope note:** The strings below are from the **source/internal build**. The Steam PC port uses different XOR-decrypted cheat strings (`MALLOY`, `TURKEY`, `V3R5IOF`, `Maladim`, `Aurore`, `latête`). Later Steam-build testing confirmed `Maladim` exposes a visible `God OFF` / `God ON` toggle and normal combat-damage effect; `V3R5IOF` and some exact behavior boundaries remain open. See [CFEPSaveGame__IsCheatActive](../../../mechanics/cheats/IsCheatActive.md) for PC-port details.

**Source/internal behavior (FEPSaveGame.cpp):** Cheat codes are checked against the save game **NAME** using `strstr()`, so the code can appear anywhere in the name.

In outline: the internal build keeps a four-entry table of cheat strings (index 0 `105770Y2`, 1 `!EVAH!`,
2 `V3R5ION`, 3 `B4K42`) and, for each one found anywhere in the save name with `strstr()`, activates the
corresponding cheat.

### Source/Internal Cheat Code Table

| Index | Code | Effect | Notes |
|-------|------|--------|-------|
| 0 | `105770Y2` | All goodies unlocked | Leetspeak for "LOSTTOYZ" |
| 1 | `!EVAH!` | All levels unlocked | "HAVE!" backwards |
| 2 | `V3R5ION` | Display version number | Source/internal string; Steam build decrypts to `V3R5IOF` and remains unconfirmed (no call sites found yet) |
| 3 | `B4K42` | God mode available | Gates the pause-menu god toggle; per-player `CCareer::mIsGod[2]` is persisted in both source and retail saves, see [god-mode.md](../../../mechanics/cheats/god-mode.md) |

**PC Port Note:** In the Steam build, the XOR-decrypted cheat table yields `V3R5IOF` at index 2 (not `V3R5ION`), and includes additional strings like `Aurore` (free camera) and `latête` (goodie UI override). Call sites for index 2 have not been found yet (treat “version display” as unconfirmed in this build).

**Version-display cheat (unconfirmed in Steam build):** Source/internal docs list `V3R5ION` (leetspeak for "VERSION"). The Steam build’s XOR-decrypted cheat table yields `V3R5IOF` at this index, but no call sites have been found yet, so treat the “display version number” behavior as unverified in this build.

**Important behaviors**:
- Uses `strstr()` - code can appear **anywhere** in the save name
- Case sensitive - must match exactly
- Multiple cheats can be activated with a single name (e.g., "B4K42!EVAH!" enables both)
- On a PS2 development kit every cheat query returns true (`FEPSaveGame.cpp:556-559`)

---

### PS2 DevKit Automatic Cheat Activation

```cpp
// FEPSaveGame.cpp:556-559, inside IsCheatActive
#if TARGET==PS2
	if (CLIPARAMS.mDevKit)
		return(TRUE);
#endif
```

It is a devkit flag checked on each query, not a loop, and there is no
`PS2DEVKIT` macro.

Development kits bypass the name check entirely, enabling all cheats unconditionally.

---

### Memory Card Error Codes

Save/load operations use these error codes (from MemoryCard.h):

| Constant | Value | Description |
|----------|-------|-------------|
| `MCE_SUCCESS` | 0 | Operation completed successfully |
| `MCE_FAILURE` | 1 | Generic failure |
| `MCE_NOCARD` | 2 | No memory card present |
| `MCE_UNFORMATTED` | 3 | Card is unformatted |
| `MCE_CORRUPT` | 4 | Save file is corrupt |
| `MCE_CARDFULL` | 5 | Card is full |
| `MCE_FILEEXISTS` | 6 | File already exists (when creating) |
| `MCE_NOFILE` | 7 | File does not exist (when reading) |
| `MCE_TOO_MANY_SAVES` | 8 | Maximum save count reached |

---

### CRITICAL: Internal Source vs Retail/Steam

Stuart's source code is from the **internal PC development build** used during development. The retail/Steam build is a later retail build (console-port lineage) with a different **persistence layer** and a different **on-disk layout** for `.bes` (true dword view is `file_off = 0x0002 + career_off`).

Encore Software was the **publisher** for the Windows release.

#### Evidence: PCFEPLoadGame / PCFEPSaveGame Stubs (Internal Source)

The PC-specific save/load frontend pages in the internal source are stubs:

```cpp
// references/Onslaught/PCFEPLoadGame.h:6-22 (PCFEPSaveGame.h:6-22 has the identical commented-out block)
class CPCFEPLoadGame : public CFrontEndPage
{
public:
/*
    BOOL    Init();
    void    Shutdown();

    void    Process(EFEPState state);
    void    RenderPreCommon(float transition, EFrontEndPage dest);
    void    Render(float transition, EFrontEndPage dest);

    void    ButtonPressed(SINT button);

    void    TransitionNotification(EFrontEndPage from);
*/
};
```

The implementations (`.cpp`) also contain no logic in this internal snapshot.

#### Evidence from CPCMemoryCard

```cpp
class CPCMemoryCard : public CMemoryCard {
public:
    // All methods are no-ops or return success immediately
    BOOL IsHDDAvailable() { return FALSE; }  // Always FALSE!
    int GetNumCards(int *num) { *num = 0; return MCE_SUCCESS; }

    // These do NOTHING:
    int ReadSave(...) { return MCE_SUCCESS; }   // No-op
    int WriteSave(...) { return MCE_SUCCESS; }  // No-op

    // Card info always reports unavailable (PCMemoryCard.h:18-29):
    int GetCardInfo(int card, BOOL *present, BOOL *formatted, int *bytesfree, int *bytestotal) {
        if (present) *present = FALSE;
        if (formatted) *formatted = FALSE;
        if (bytesfree) *bytesfree = 0;
        if (bytestotal) *bytestotal = 0;
        return MCE_SUCCESS;
    }
};
```

#### What This Means (Careful Interpretation)

| Finding | Implication |
|---------|-------------|
| PC FE save pages are stubs in internal source | This snapshot likely wasn't wired up for a shippable PC save UI via these classes |
| `CPCMemoryCard` is stubbed | Internal PC build probably did not use the "memory card" abstraction for persistence on Windows in this snapshot |
| CCareer logic exists in source | Useful guide for many struct layouts/unlock rules, but each persistence claim still needs retail binary validation |

**Practical takeaway:** Use Stuart's source for **struct layouts and logic**, but validate the retail persistence details (layout, tail/options, and any port-specific behavior) against `BEA.exe` and real saves.

#### Platform Constants

| Item | Value | Platform / provenance |
|------|-------|-----------------------|
| `MAX_MEMORY_CARD_SAVES` | 4096 | Source `#define` (`MemoryCard.h:8`; also `onslaught-decomp` `src/MemoryCard.h:8`) |
| PC retail save-creation cap | 4,095 existing saves | Retail check (`numsaves > 4095` in `CFEPSaveGame::CreateSave`, not a separate `MAX_PC_SAVES` `#define`) |
| Observed Steam `.bes` size | 10,004 bytes (`0x2714`) | Steam retail observed (`0x2514 + 0x20 * N` with `N=16`; not a source `SAVE_GAME_SIZE` `#define`) |

Xbox had a hard limit of 4096 saves due to memory card constraints. The retail Windows build does not remove that limit: its save-creation path enforces a maximum of 4,095 existing saves before creation (measured in the retail bodies; see [frontend save/load semantics](../../../saves/frontend-save-load-semantics.md)).

#### Summary: Why This Matters

| Question | Answer |
|----------|--------|
| Why reverse engineer the binary? | Stuart's source has **no PC save implementation** |
| Why does source code differ from binary? | Different builds/teams: internal dev snapshot vs retail/porting layer |
| Can we trust struct layouts? | **Partially** - many core `CCareer` fields align, but retail persistence is not 1:1 and the **on-disk serialization** differs (true dword view + extra blocks) |
| Can we trust I/O code? | **No** - validate persistence behavior against the retail binary |
| Is the “shift-16” encoding real? | **No** - retail `.bes` values are raw dwords; the “shift-16” look came from a 2-byte misaligned hex-dump view (CCareer begins at `file + 2`) |

**Bottom line**: Stuart's source is invaluable for understanding struct layouts, game logic, and constants. But the actual retail save/load I/O path exists only in the compiled binary and must be reverse engineered there.

---

### Save Size Calculation

```cpp
// Career.cpp:1151-1163 (#if TARGET != PC; on TARGET == PC, Career.h:133 stubs it to return 0 in pinned references/Onslaught, inside #else lines 128-134; onslaught-decomp src/Career.h:136)
int CCareer::SizeOfSaveGame() {
    int retval = sizeof(CCareer) + sizeof(SWORD);
    // sizeof(CCareer) = 0x24B4 (9,396 bytes) in pinned references/Onslaught/Career.h
    // sizeof(SWORD)   = 2 bytes (16-bit version word)
    // Non-PC base size: 9,398 bytes (606 bytes smaller than Steam's 10,004-byte envelope)
#if TARGET == XBOX
    retval += XBOX_BLOCK_SIZE;
#endif
    return retval;
}
```

**Retail/Steam note (Feb 2026):** the on-disk `.bes` size is **observed fixed at 10,004 bytes** in the Steam build — 606 bytes larger than the pinned source's 9,398-byte base (`+8` bytes in `CCareer` for the retail `mInvertJetYAxis[2]` array, `+512` bytes for 16 options entries, and `+86` bytes for the fixed tail). Retail `BEA.exe`:
- writes a 16-bit version word at file offset `0x0000`,
- bulk-copies `0x24BC` bytes of CCareer to `dest + 2`, then
- appends `0x20 * N` options entries and a fixed `0x56`-byte tail snapshot.

Total size formula: `0x2514 + 0x20*N` with observed `N=16` in the Steam build (`0x2714` = 10,004 bytes). Save editors and tooling must treat `.bes` as fixed-size and not resize.

---

### AutoSave Behavior

After successful load (`FEPLoadGame.cpp:196-213`; `CCareer::Load` takes `(char *source, bool suggest_next_level)`, with no buffer-size parameter — see [save-format.md](../../../saves/save-format.md#options-entries)):
```cpp
if (CAREER.Load((char *)buffer, true)) {
    FRONTEND.SetAutoSave(CFrontEnd::AUTO_SAVE_NORMAL);  // Enable autosave
}
```

AutoSave modes (from `Frontend.h:155-160`):
| Mode | Value | Description |
|------|-------|-------------|
| `AUTO_SAVE_NOT` | 0 | AutoSave disabled |
| `AUTO_SAVE_NORMAL` | 1 | Standard autosave |
| `AUTO_SAVE_PRETEND` | 2 | Debug mode (simulate) |

---

### Files Analyzed for This Section

| File | Purpose |
|------|---------|
| `FEPLoadGame.cpp` | Load game frontend page (Xbox/PS2 implementation) |
| `FEPLoadGame.h` | Load game class definition |
| `FEPSaveGame.cpp` | Save game frontend page, **cheat code array**, the internal debug generator |
| `FEPSaveGame.h` | Save game class definition |
| `PCFEPLoadGame.cpp` | **EMPTY STUB** - no implementation |
| `PCFEPLoadGame.h` | **EMPTY STUB** - all methods commented out |
| `PCFEPSaveGame.cpp` | **EMPTY STUB** - no implementation |
| `PCFEPSaveGame.h` | **EMPTY STUB** - all methods commented out |
| `PCMemoryCard.cpp` | **NO-OP** - all operations return success without doing anything |
| `PCMemoryCard.h` | `IsHDDAvailable()` always returns FALSE |

---

## Frontend System (FrontEnd.cpp/FrontEnd.h)

> Analysis added December 2025

The frontend system provides the menu infrastructure, page management, and player controller assignment for Battle Engine Aquila.

### Class Hierarchy

```
CFrontEnd : IController (base class - implements controller interface)
    ├── CDXFrontEnd (DirectX implementation)
    ├── CPCFrontEnd (PC implementation)
    └── CPS2FrontEnd (PlayStation 2 implementation - not in provided source)
```

**Platform Selection:**
- `CPCFrontEnd` and `CDXFrontEnd` are sibling `CFrontEnd` subclasses in the
  pinned headers; `CPCFrontEnd` does not derive from `CDXFrontEnd`
- Xbox builds use `CDXFrontEnd` directly
- PS2 builds are inferred to use `CPS2FrontEnd`; the identifier is absent from the pinned source drop (INFERRED).

---

### Frontend Pages (EFrontEndPage)

`FrontEndPage.h` is absent from Stuart's pinned source drop, though `FrontEnd.cpp` uses every page enumerator and sentinel below (`FrontEnd.cpp:104-138,276,1310`). The complete enumeration and slot values are recovered from retail `CFrontEnd::Init` (`0x004662a0`) in [onslaught-decomp](https://github.com/dlprentice/onslaught-decomp) `src/FrontEndPage.h:11-42`. Retail PC replaces Stuart's `FEP_CONTROLLER` (`FrontEnd.cpp:128,791`) at slot `19` with `FEP_SCREEN_POS` (`CFEPScreenPos`, `src/FrontEndPage.h:10,32`):

| Value | Page | Purpose |
|------:|------|---------|
| `0` | `FEP_MAIN` | Main menu screen |
| `1` | `FEP_DEVELOPMENT` | Development/debug menu |
| `2` | `FEP_COMMON` | Common UI elements |
| `3` | `FEP_BE_CONFIG` | Battle Engine configuration |
| `4` | `FEP_WINGMEN` | Wingmen selection screen |
| `5` | `FEP_BRIEFING` | Mission briefing screen |
| `6` | `FEP_DEBRIEFING` | Post-mission results |
| `7` | `FEP_LEVEL_SELECT` | Campaign level selection |
| `8` | `FEP_GOODIES` | Unlockables gallery |
| `9` | `FEP_DEVSELECT` | Storage device selection (Memory Card / HDD; `CFEPDevSelect`) |
| `10` | `FEP_LOADGAME` | Load game screen |
| `11` | `FEP_SAVEGAME` | Save game screen |
| `12` | `FEP_INTRO` | Game intro sequence |
| `13` | `FEP_VIRTUAL_KEYBOARD` | On-screen keyboard (console) |
| `14` | `FEP_DIRECTORY` | Directory browser |
| `15` | `FEP_MULTIPLAYER_START` | Multiplayer match setup |
| `16` | `FEP_MULTIPLAYER` | Multiplayer menu |
| `17` | `FEP_OPTIONS` | Options/settings menu |
| `18` | `FEP_CREDITS` | Credits screen |
| `19` | `FEP_SCREEN_POS` (retail PC) / `FEP_CONTROLLER` (pinned source) | Screen-position page (`CFEPScreenPos`) in retail PC; controller configuration in Stuart's pinned `FrontEnd.cpp:128,791` |
| `20` | `FEP_E3_LEVEL_SELECT` | E3 demo level selection |
| `21` | `FEP_LANGUAGE_TEST` | Language/localization testing |
| `22` | `FEP_DEMOMAIN` | Demo main menu |
| `23` | `FEP_UNKNOWN` | Fallback/sentinel page (`CFrontEnd::Init` fills every `mPages[]` slot with `&mFEPUnknown` first, `FrontEnd.cpp:104-105,138`) |
| `24` | `FEP_NUM_PAGES` | Page array count (`CFrontEnd::mPages[FEP_NUM_PAGES]`, `Frontend.h:216`) |
| `-1` | `FEP_TRANSITION` | Sentinel assigned to `mActivePage` during page transitions (`FrontEnd.cpp:276,588`; retail `CFrontEnd::SetPage` `0x00466ae3`) |
| `-2` | `FEP_NONE` | Destination sentinel passed when no transition is active (`FrontEnd.cpp:1310,1314,1333`; retail `CFrontEnd::Render` `0x00468364`) |

---

### Page Transition System

Frontend pages use a state machine (`EFEPState`) for transitions. The states are derived
each frame from the active page and the transition pair (`FrontEnd.cpp:680-695`).
The enum's header is absent from the pinned source drop; the retail values below
are recovered from `CFrontEnd::Process` (`0x00466d8d..0x00466dba`, `src/FrontEndPage.h:45-51`
in [onslaught-decomp](https://github.com/dlprentice/onslaught-decomp)):

| State | Value | Description |
|-------|-------|-------------|
| `FEPS_ACTIVE` | 0 | Page is fully visible and interactive |
| `FEPS_TRANSITIONING_TO` | 1 | Page is fading in |
| `FEPS_TRANSITIONING_FROM` | 2 | Page is fading out |
| `FEPS_INACTIVE` | 3 | Page is not visible |

**SetPage(page, time)** (`FrontEnd.cpp:563-592`; retail `CFrontEnd__SetPage`
`0x00466ae0` takes `(int page, int time)`):
- `time` is an integer (`SINT`). A page already in transition is first reset to
  its transition source.
- With `time == 0` it calls the old page's `DeActiveNotification`, then the new
  page's `TransitionNotification` and `ActiveNotification`, and makes it active.
- Otherwise it records the from/to pages, zeroes the transition count, stores
  the time, sets the active page to `FEP_TRANSITION` and calls the new page's
  `TransitionNotification`. Pages have no `SetState`; the FEPS state comes from
  the loop above.

---

### AutoSave Modes

| Mode | Value | Purpose |
|------|-------|---------|
| `AUTO_SAVE_NOT` | 0 | AutoSave disabled |
| `AUTO_SAVE_NORMAL` | 1 | Auto-save after level completion |
| `AUTO_SAVE_PRETEND` | 2 | Simulate save for stress testing (debug) |

---

### Controller Assignment

In `CFrontEnd::ReceiveButtonAction` (`FrontEnd.cpp:477-498`), the first controller to send `BUTTON_START` (on PS2) or `BUTTON_FRONTEND_MENU_SELECT` (on other targets) claims `mPlayer0ControllerPort` (`Frontend.h:220`):

```cpp
// FrontEnd.cpp:477-498
void CFrontEnd::ReceiveButtonAction(CController* from_controller, int button, float val) {
#if TARGET == PS2
    if (mPlayer0ControllerPort == -1 && button == BUTTON_START)
#else
    if (mPlayer0ControllerPort == -1 && button == BUTTON_FRONTEND_MENU_SELECT)
#endif
    {
        mPlayer0ControllerPort = GetPortFromController(from_controller);
    } else if (mPlayer0ControllerPort != -1) {
        if (mActivePage != FEP_MULTIPLAYER_START &&
            GetPortFromController(from_controller) != mPlayer0ControllerPort)
            return;
    }
    // ...
}
```

This "press to join" system is common in console games and ensures the correct controller port is assigned to Player 1 regardless of physical port.

---

### Level Number Ranges

| Range | Type | Notes |
|-------|------|-------|
| 100-800 | Campaign levels | Standard single-player missions, including final campaign level 800 (*The Sentinel Awakes*) |
| 850-899 | Multiplayer levels | Versus, co-op, skirmish modes covered by `CGame::IsMultiplayer` |
| 900-905 | Race levels | Unlockable via goodies; outside the range `CGame::IsMultiplayer` checks |

**Multiplayer Detection (`game.cpp:4011-4018`):**
```cpp
BOOL CGame::IsMultiplayer() {
    if (mCurrentlyRunningLevel > 849 && mCurrentlyRunningLevel < 900) return TRUE;
    return FALSE;
}
```

In retail, `CGame__IsMultiplayer` at `0x004725d0` reads `mCurrentlyRunningLevel` at `CGame+0x2a0` (`game.cpp:4011-4018`, read on line 4014) and checks the exact `850..899` range. Treat any `900-905` race/frontend behavior as separate from this CGame helper until separately read back.

---

### PC Debug Keys (FrontEnd)

Available only in development builds:

| Button Constant | Value | Function |
|-----------------|-------|----------|
| `BUTTON_SAVE_CAREER` | 47 | Direct career save (bypasses menu) |
| `BUTTON_LOAD_CAREER` | 48 | Direct career load (bypasses menu) |
| `BUTTON_LOG_CAREER` | 13 | Dump career struct to debug log |

These allow developers to quickly save/load without navigating menus during testing.

---

### Frontend Button Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `BUTTON_FRONTEND_MENU_UP` | 42 | Navigate menu up |
| `BUTTON_FRONTEND_MENU_DOWN` | 43 | Navigate menu down |
| `BUTTON_FRONTEND_MENU_SELECT` | 44 | Confirm selection |
| `BUTTON_FRONTEND_CHEAT` | 45 | Unrelated to save-name cheat entry: toggles an unread frontend flag and sets a 0.1 s debrief fast-forward timer (see [cheat-codes.md](../../../mechanics/cheats/cheat-codes.md#a-button-that-is-named-like-a-cheat)) |
| `BUTTON_FRONTEND_MENU_BACK` | 46 | Go back / cancel |
| `BUTTON_FRONTEND_MENU_LEFT` | 54 | Navigate left |
| `BUTTON_FRONTEND_MENU_RIGHT` | 55 | Navigate right |
| `BUTTON_FRONTEND_MENU_SKIP` | 60 | Frontend skip; no default row binds it |
| `BUTTON_FRONTEND_MENU_SPECIAL` | 63 | Context-sensitive action |

Names and values are from `Controller.h:142-163`. The retail FMV skip is
`BUTTON_SKIP_CUTSCENE` (7, `Controller.h:98`), tested at `0x004656e4`.

These virtual buttons are mapped to different physical inputs per platform (keyboard keys, gamepad buttons).

---

### Files Analyzed for This Section

| File | Purpose |
|------|---------|
| `FrontEnd.cpp` | Frontend system implementation |
| `FrontEnd.h` | Class definitions, enums, constants |

---

## DirectX Frontend (DXFrontend.cpp/h)

Menu system and frontend rendering.

**Frontend Pages (23+ identified):**
| Page Class | Purpose |
|------------|---------|
| `CFEPMain` | Main menu |
| `CFEPGoodies` | Unlockables gallery |
| `CFEPLoadGame` | Load game screen |
| `CFEPSaveGame` | Save game screen |
| `CFEPOptions` | Settings menu |
| ... | And 18+ more |

**Background Color:** `0x001f1f3f` (dark blue-purple)

**AutoSave Modes:**
| Mode | Value | Purpose |
|------|-------|---------|
| `AUTO_SAVE_NOT` | 0 | AutoSave disabled |
| `AUTO_SAVE_NORMAL` | 1 | Standard AutoSave |
| `AUTO_SAVE_PRETEND` | 2 | Simulate save (debug) |

---

## PC Frontend (PCFrontend.cpp/h)

> Analysis added December 2025

### Dual Frontend Implementations

Two frontend classes inherit from `CFrontEnd`:

| Class | Macro | Platform |
|-------|-------|----------|
| `CDXFrontEnd` | `_DIRECTX` | Primary PC/Xbox path |
| `CPCFrontEnd` | `TARGET==PC` | Alternative PC implementation |

The `_DIRECTX` path appears to be the primary path in the Steam retail build analyzed for this repo.

### Virtual Resolution

All frontend rendering uses a **fixed 640x480 virtual coordinate system**, regardless of actual display resolution. UI elements are positioned using these virtual coordinates and scaled at render time.

### Platform-Specific Differences

| Setting | Alternate source lane: CPCFrontEnd (absent from the checked Steam image) | Xbox/DX (CDXFrontEnd) |
|---------|------------------|----------------------|
| Texture filtering | `D3DTEXF_NONE` unless built for Xbox (`PCFrontend.cpp:44-50`) | `D3DTEXF_NONE` unless built for Xbox (`DXFrontend.cpp:111-117`) |
| Clear color | `0x000f0f2f` | `0x001f1f3f` |
| AutoSave UI | Skipped (direct to debriefing) | Full UI flow |

### Controller Port Limits

| Platform | Max Ports |
|----------|-----------|
| PC/Xbox | 4 |
| PS2 | 2 |

### GeForce 3 GPU Requirement

The game was designed targeting GeForce 3 hardware, as the pinned source's GPU check shows: on other GPUs, unless the source's forced-card option is set, it forces windowed mode and shows a GeForce 3 warning (SOURCE: `PCPlatform.cpp:43-62`; the Steam build is not checked for this).

### Debug Keys (PC Build Only)

Available in internal/developer builds; not observed as active in the Steam retail build analyzed here:

| Key | Action |
|-----|--------|
| `S` | Save career |
| `L` | Load career |
| `Z` | Log career to debug output |
| `V` | Toggle god mode |
| `U` | Force win current level |
| `I` | Force lose current level |

---
