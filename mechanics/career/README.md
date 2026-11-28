# Career rules

Status: active — folder index
Last updated: 2026-11-28 (corrected CCareer__IsEpisodeAvailable summary to Goodie unlock-instruction episode gating rather than multiplayer; earlier: noted canonical onslaught-decomp names GRADE and CGrade__operator>= alongside legacy titles; 2026-11-06 summaries capitalised and matched to the grade and ranking notes; earlier: summaries filled, titles in sentence case)
Summary: Grades, the S-grade total, episode availability and campaign links.

## Documents

| Document | Summary |
| --- | --- |
| [CCareer__GetGradeForWorld](CCareer__GetGradeForWorld.md) (`GRADE`) | The letter grade for one world (`GRADE`, `0x0041c330`). |
| [CCareer__GetGradeFromRanking](CCareer__GetGradeFromRanking.md) | Ranking produces a 16-bit character in AX; the earlier analysis's full-integer return type is wrong, and negative ranking selects E. |
| [CCareer__IsEpisodeAvailable](CCareer__IsEpisodeAvailable.md) | Which campaign completions mark each episode available for Goodie unlock-instruction hints in `CCareer::UpdateGoodieStates`. |
| [CCareer__ReCalcLinks](CCareer__ReCalcLinks.md) | Progression traverses the returned child-link prefix, not unconditionally both slots. |
| [CCareer__Update](CCareer__Update.md) | How a finished mission updates slots, kills, ranking, links and Goodies. |
| [CGrade__operator_gte](CGrade__operator_gte.md) (`CGrade__operator>=`) | S beats every grade; otherwise letters rank A (best) through E (`0x00420ac0`). |
| [TOTAL_S_GRADES](TOTAL_S_GRADES.md) | Counts S-ranked worlds against a Goodie's threshold. |
