# On Antidotes (De antidotis): check (c) judge draw, note written before any model call

**Date:** 2026-11-28, committed with the prep, before the first back-translation or judge call of these checks.

## The draw
- Judge v0.3 (`firstdrafts_v03_judge_note.md`), as Simple Drugs 1-5 and 6-11 and Comp. by Place: `checks.py build-judge --work de-antidotis
  --anchors v03 --seed 20261201`.
- **Seed 20261201**, chosen now and not changed afterwards. It is a new seed: 20261109, 20261111, 20261127, 20261128,
  20261129 and 20261130 (earlier runs) are not reused, and 20261131 is left free for a Comp. by Place repair draw, which
  runs at the same time. On Antidotes takes 20261201, On Theriac, to Piso 20261202.
- 3,200 items (3,180 real + 10 anchors + 10 plants), 320 groups of ten. Both renderings have all 209 units.
- Key outside the repository until every item is scored; then it is copied into this folder as
  `judge_key_PUBLISHED_AFTER_SCORING.csv` by `checks.py score`.

## Unchanged from Simple Drugs 1-5, 6-11 and Comp. by Place
Prompt, model (`claude-sonnet-5-5`, effort high, cc backend), groups of ten, whole LSJ entries, one
re-ask of unanswered items, the gate (20/20: 10 anchors `in_range`, 10 plants `out_of_range`), the in-range share
threshold (>= 0.80), the out-of-range threshold (<= 2 items per unit), and the unit rule: a unit fails when it fails
two of (a)-(c) (n/a counts neither way). Back-translation (a) and term agreement (b) as in `checks.py` THRESHOLDS.
Back-translation output cap 16,000 tokens; a unit whose answer overruns it and comes back cut is re-sent alone with
32,000 (nothing else changed) and recorded. Parsing: the first line given for an item counts
(`checks.answers_from_groups`); later self-corrections in the same answer are not counted.

The alignment these checks read is the one rebuilt in this branch with the recipe-list path (11/16 fix), before any call.

## If the gate fails
Check (c) is reported as `judge_failed_gate` and plays no part in the verdicts. Run 1 is scored as is and moved whole to
`judge_v03_run1_seed20261201/`. One repair draw follows with the seed fixed here and now, **20261211**, nothing else
changed; all items are judged again, and both runs are kept and reported. Items answered twice within one group with
different verdicts are disclosed. There is no second repair draw.
