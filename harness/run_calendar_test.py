"""The one official calendar test-set run (after the freeze, 2026-11-29). Each configuration runs ONCE.

    python harness/run_calendar_test.py --configs B0 C0 C1 C3 C3_code cloud C3_repair C3_fallback_b0 C3_code_compact

For every configuration it:
  - checks the frozen test-set hash before and after (stops if it differs);
  - refuses to run if that configuration already has test results (no re-runs after seeing scores);
  - runs every calendar item file in data/test/ (synthetic and each teammate's real items);
  - keeps predictions and trajectories in results/raw/calendar_test/ (git-ignored: they quote the
    items, some of which are teammates' anonymized messages);
  - writes only scores to results/test/: per-item 0/1 by item id, and totals by slice.
It never prints test messages or labels. "cloud" is the agreed Gemini baseline (C1 prompt and schema).
"""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "data" / "test"
RAW = ROOT / "results" / "raw" / "calendar_test"
OUT = ROOT / "results" / "test"
FROZEN = "f6c8e4d049af896ba227804ec625094f4b97ce12836a9a341aabdc5dfba317f9"
SLICES = ["real", "unstated_rule", "dev_duplicate", "out_of_scope"]


def testset_hash():
    out = subprocess.run([sys.executable, str(ROOT / "eval" / "hash_testset.py"), str(TEST) + "/"],
                         capture_output=True, text=True, check=True).stdout
    return out.strip().split()[-1]


def check_hash(when):
    h = testset_hash()
    if h != FROZEN:
        raise SystemExit(f"STOP: test-set hash {when} the run is {h}, not the frozen {FROZEN}.")
    print(f"test-set hash {when}: OK")


def calendar_files():
    # Top level only: data/test/build/ holds the generator scripts and the EXCLUDED items.
    files = sorted(p for p in TEST.glob("calendar_test*.jsonl"))
    if not files:
        raise SystemExit("No calendar item files found under data/test/.")
    return files


def run_one(cfg, files):
    preds, trajs = [], []
    for f in files:
        out = RAW / cfg / f.stem
        out.parent.mkdir(parents=True, exist_ok=True)
        if cfg == "B0":
            cmd = [sys.executable, "harness/b0_calendar.py", "--items", str(f), "--out", str(out)]
        elif cfg == "cloud":
            cmd = [sys.executable, "harness/run_calendar.py", "--config", "configs/C1.yaml", "--backend", "gemini",
                   "--timeout-s", "60", "--items", str(f), "--out", str(out)]
        else:
            cmd = [sys.executable, "harness/run_calendar.py", "--config", f"configs/{cfg}.yaml", "--items", str(f), "--out", str(out)]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        (out.parent / f"{f.stem}.log").write_text(r.stdout + r.stderr)   # local only (results/raw is git-ignored)
        if r.returncode != 0:
            raise SystemExit(f"{cfg} on {f.name} failed (exit {r.returncode}); see {out.parent / (f.stem + '.log')}")
        preds.append(Path(str(out) + "_pred.jsonl"))
        trajs.append(Path(str(out) + "_trajectory.jsonl"))
        print(f"  {cfg}: {f.name} done")
    return preds, trajs


def score(cfg, files, preds, trajs):
    gold_all, pred_all, traj_all = RAW / cfg / "_gold.jsonl", RAW / cfg / "_pred.jsonl", RAW / cfg / "_trajectory.jsonl"
    with open(gold_all, "w") as g, open(pred_all, "w") as p, open(traj_all, "w") as t:
        for f, pf, tf in zip(files, preds, trajs):
            g.write(f.read_text()); p.write(pf.read_text())
            if tf.exists():
                t.write(tf.read_text())
    csv_out = OUT / f"{cfg}_calendar_test_scores.csv"
    cmd = [sys.executable, "eval/score_calendar.py", "--gold", str(gold_all), "--pred", str(pred_all), "--out", str(csv_out)]
    if traj_all.stat().st_size and cfg not in ("B0",):
        cmd += ["--trajectory", str(traj_all)]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"scoring {cfg} failed:\n{r.stderr[-2000:]}")
    # Totals by slice (scores only; no items).
    slices = {}
    gold = [json.loads(x) for x in gold_all.read_text().splitlines() if x.strip()]
    scores = {row["id"]: int(row["score"]) for row in csv.DictReader(open(csv_out))}
    groups = {"all": [g["id"] for g in gold], "events_reminders": [row["id"] for row in csv.DictReader(open(csv_out)) if row["events_reminders"] == "1"]}
    for s in SLICES:
        groups[s] = [g["id"] for g in gold if s in (g.get("slice") or [])]
    groups["synthetic"] = [g["id"] for g in gold if "real" not in (g.get("slice") or [])]
    for name, ids in groups.items():
        if ids:
            slices[name] = {"n": len(ids), "correct": sum(scores[i] for i in ids), "accuracy": round(100 * sum(scores[i] for i in ids) / len(ids), 1)}
    summary = {"config": cfg, "files": [f.name for f in files], "by_slice": slices,
               "scorer_report": [line for line in r.stdout.splitlines()
                                 if line.startswith(("Calendar accuracy", "Schema-valid", "Silent errors", "Verifier"))]}
    (OUT / f"{cfg}_calendar_test_summary.json").write_text(json.dumps(summary, indent=1))
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", nargs="+", required=True)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    files = calendar_files()
    print("calendar item files:", [f.name for f in files])
    for cfg in a.configs:
        if (OUT / f"{cfg}_calendar_test_summary.json").exists() or (RAW / cfg).exists():
            print(f"SKIP {cfg}: it already has a test run (each configuration runs once).")
            continue
        check_hash("before")
        preds, trajs = run_one(cfg, files)
        check_hash("after")
        s = score(cfg, files, preds, trajs)
        line = "  ".join(f"{k} {v['accuracy']}% (n={v['n']})" for k, v in s["by_slice"].items())
        print(f"{cfg}: {line}")


if __name__ == "__main__":
    main()
