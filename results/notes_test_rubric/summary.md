0-2 rubric on the 164 notes test questions, as % of the maximum of 2. Scores only; the test items and answers stay local. The automatic proxy is in `results/notes_test_proxy/`.

- Answers were scored 0-2 blind to system name. 94 of the 470 unique answers received a second score (Cohen's kappa = 0.861, quadratic 0.939), and a third grader settled the 8 disagreements.
- Partly answerable items score at most 1 (`data/dev/README.md`), so that slice's maximum is 50%. The cap was confirmed at adjudication and applied to every such row before any per-system score was looked at: 22 rows of the 470 lowered from 2 to 1. Kappa is from before the cap.
- Unanswerable items are scored mechanically (`eval/notes_grading.py`): 2 for "the notes don't say", otherwise 0.

| Slice | n | B0 | C0 | C1 | C2 | C3 | cloud |
|---|---|---|---|---|---|---|---|
| all | 164 | 42.4 | 56.4 | 69.5 | 69.5 | 68.3 | 87.5 |
| mean score (0-2) | 164 | 0.85 | 1.13 | 1.39 | 1.39 | 1.37 | 1.75 |
| synthetic | 100 | 36.5 | 51.0 | 66.0 | 66.5 | 65.5 | 84.5 |
| contributed by team members | 64 | 51.6 | 64.8 | 75.0 | 74.2 | 72.7 | 92.2 |
| contributor: Yash | 24 | 50.0 | 75.0 | 79.2 | 75.0 | 68.8 | 89.6 |
| contributor: Ananya | 21 | 47.6 | 57.1 | 71.4 | 76.2 | 76.2 | 92.9 |
| contributor: Disha | 19 | 57.9 | 60.5 | 73.7 | 71.1 | 73.7 | 94.7 |
| lookup | 37 | 62.2 | 89.2 | 89.2 | 87.8 | 85.1 | 97.3 |
| paraphrase | 27 | 40.7 | 63.0 | 63.0 | 68.5 | 68.5 | 83.3 |
| number_format | 16 | 56.2 | 93.8 | 93.8 | 93.8 | 87.5 | 100.0 |
| two_note | 19 | 34.2 | 71.1 | 65.8 | 63.2 | 55.3 | 86.8 |
| conflict | 16 | 28.1 | 40.6 | 40.6 | 46.9 | 46.9 | 87.5 |
| partial (max 50) | 17 | 32.4 | 32.4 | 35.3 | 32.4 | 29.4 | 50.0 |
| unanswerable | 32 | 31.2 | 6.2 | 75.0 | 71.9 | 78.1 | 93.8 |
| near_miss (of unanswerable) | 22 | 22.7 | 9.1 | 63.6 | 59.1 | 68.2 | 90.9 |
| off_topic (of unanswerable) | 10 | 50.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 |

Paired bootstrap, points of the maximum, 95% CI (`eval/bootstrap_gap.py --max-score 2`):

| Gap | Points |
|---|---|
| cloud - B0 | 45.1 [38.4, 51.8] |
| cloud - C0 | 31.1 [24.4, 37.8] |
| cloud - C1 | 18.0 [12.8, 23.2] |
| cloud - C2 | 18.0 [13.1, 23.2] |
| cloud - C3 | 19.2 [14.0, 24.4] |
| C2 - B0 | 27.1 [19.5, 35.1] |
| C1 - C0 | 13.1 [7.9, 18.9] |
| C2 - C1 | 0.0 [-4.3, 4.3] |
| C3 - C2 | -1.2 [-4.0, 1.5] |
