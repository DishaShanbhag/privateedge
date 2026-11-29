# Test set (not in git)

Frozen on 2026-11-29. Labelled by Ananya by `conventions.md`. Nobody who tunes prompts opened these files before the freeze.

- **Calendar:** 300 items. 224 synthetic (`calendar_test.jsonl`, `calendar_test_batch2.jsonl`) and 76 from team members (`calendar_test_real.jsonl`: Yash 25, Disha 25, Ananya 26; the `source` and `provenance` fields say how each was written).
- **Notes:** 164 questions. 100 synthetic over a 322-note corpus (`notes_test.jsonl`, `notes_corpus_test.jsonl`), and 64 over each member's own notes (`notes_test_real*.jsonl` with the matching `notes_corpus_real*.jsonl`).
- `build/` holds the scripts that wrote the files; it is part of the hash.
- The files live here locally but are ignored by git. Only `TESTSET_SHA256` is committed.
- Verify: `python eval/hash_testset.py data/test/` must print the value in `TESTSET_SHA256`.
- Each configuration runs on the test set once. Share the files within the team privately, not through GitHub.
