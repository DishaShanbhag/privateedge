# iPhone 16 Pro device runs (2026-11-29)

These runs use the frozen build: `main` at `db9dbf2`, after the test-set freeze (PR #17). That's a Release build of `ios/PrivateEdge` with llama.cpp b12387 and the pinned Llama 3.2 3B Q4_K_M. The weights are read into memory (no mmap), all layers run on the GPU, and the engine reuses the prompt cache with lazy grammar. Every run uses **dev items only**; no test items were put on the phone. Each folder holds `summary.json`, `pred.jsonl` and `trajectory.jsonl` as the app wrote them (Lab → Measure). The 50 ms memory samples (`memory.csv`) stay in `results/raw/`.

| Run | Conditions | Requests |
|---|---|---|
| `gate_C2_notes`, `gate_C1_calendar` | A check, not a protocol run: plugged in. | 10 + 10 |
| `sustained_C1_calendar` | Logged: battery 85% at the start, nominal thermal state throughout. Instructed but not recorded: restart, airplane mode, Low Power Mode off, fixed brightness, Auto-Lock never. One request every 20 s. | 30 |
| `stress_C1_calendar` | Logged: battery 80% and nominal thermal state at the start; it began 5 min 44 s after the sustained run ended, and the operator reports the phone had cooled. Other conditions instructed but not recorded, as above. Back-to-back for 600 s, cycling the 60 dev items. | 120 |

**Same output as the Mac.** Raw outputs are identical to the committed Mac runs (`results/C2_notes_dev_*`, `results/C1_calendar_dev_*`) on 20/20 gate items, 30/30 sustained and 120/120 stress. So the dev accuracy measured on the Mac is also the phone's.

## Results

| | Gate (notes / calendar) | Sustained (calendar) | Stress (calendar) | Target |
|---|---|---|---|---|
| First token, median | 0.50 s / 0.10 s | 0.15 s | 0.13–0.32 s per minute | notes < 1.5 s, calendar < 1 s |
| Full answer, median | 3.0 s / 3.1 s | 3.8 s | 4.0–6.0 s per minute | notes < 6 s, calendar < 3 s |
| Decoding | 21.6 / 21.0 tok/s | 20.9 → 21.7 tok/s (minute 1 → 10) | 18.8 → 15.6 tok/s | minute 10 ≥ 60% of minute 1 |
| Minute 10 / minute 1 | | **1.04** | **0.83** | ≥ 0.60 |
| Thermal state | nominal / nominal → fair | nominal throughout | fair at 17 s, serious at 37 s, serious to the end | |
| Peak memory (steady) | 3.02 / 2.99 GB | 3.01 GB | 3.00–3.01 GB | ≤ 3.0 GB |
| Battery | n/a (plugged in) | 85% → 80% over 30 requests | 80% → 75% over 120 requests | % per 100 actions |

## How to read these numbers

- **First token and the prompt cache.** The calendar prompt's "Today Date" header comes before the instructions, so the cached prefix is reused only while the item's date stays the same. In the sustained run, all 11 first tokens over 1 s (about 2.7 s each) fell exactly where the dev item's date changed, and all 19 others were fast (median 0.11 s). On a real phone the date changes once a day.
- **Memory.** The first request of a Measure run peaks at 3.34–3.36 GB for about 0.15 s. That happens while the Measure tab frees the app's shared copy of the weights and loads its own. After that, the footprint is 3.00–3.02 GB (decimal GB; the app logs MiB).
- **Battery.** iOS reports battery in 5% steps, and the screen is on throughout. The battery figures (roughly 4–17 points per 100 requests) are coarse estimates, not energy measurements. Instruments has not been run yet.
- **Calendar latency.** The full-answer miss comes from decoding: about 60–70 output tokens at about 21 tok/s. It is not prompt reading.
