"""Automatic proxy score for notes runs, in total and per slice.

The proxy is harness/verify_notes.py:proxy_correct: an answerable item counts as correct when the
answer contains every annotated key fact; an unanswerable item counts as correct when the system
says "the notes don't say". It is a stand-in for the 0-2 rubric, which human graders assign
(eval/notes_grading.py). Report it as the proxy, never as the rubric score.

  python eval/score_notes_proxy.py --items data/dev/notes_dev.jsonl \
      --run C2=results/C2_notes_dev --run cloud=results/cloud_notes_dev --out-dir results/notes_dev_proxy

Each --run is a prefix with <prefix>_pred.jsonl (and, if present, <prefix>_trajectory.jsonl for
retrieval hit@3). Writes <out-dir>/<name>_proxy_scores.csv (id,score 0/1) and summary.md.
Slices: every tag in the items' "slice" lists, plus "synthetic" for items not tagged "real".
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
from verify_notes import proxy_correct  # noqa: E402


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def slices_of(item):
    tags = list(item.get("slice") or [])
    return ["all"] + tags + ([] if "real" in tags else ["synthetic"])


def score_run(items, prefix):
    preds = {p["id"]: p for p in read_jsonl(f"{prefix}_pred.jsonl")}
    missing = [i for i in items if i not in preds]
    if missing:
        raise SystemExit(f"{prefix}: no prediction for {len(missing)} items")
    scores = {iid: int(bool(proxy_correct(items[iid], preds[iid]))) for iid in items}
    hits = {}
    traj = Path(f"{prefix}_trajectory.jsonl")
    if traj.exists():
        for t in read_jsonl(traj):
            gold = set(items[t["id"]]["gold"]["support"])
            if gold and t.get("retrieved") is not None:
                hits[t["id"]] = int(bool(gold & {r["note_id"] for r in t["retrieved"]}))
    return scores, hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--run", action="append", required=True, help="NAME=prefix (repeat)")
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args()
    items = {it["id"]: it for it in read_jsonl(a.items)}
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    runs = [r.partition("=")[::2] for r in a.run]
    table = {}
    for name, prefix in runs:
        scores, hits = score_run(items, prefix)
        with open(out / f"{name}_proxy_scores.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "score"])
            w.writerows(sorted(scores.items()))
        by = defaultdict(list)
        for iid, s in scores.items():
            for sl in slices_of(items[iid]):
                by[sl].append(s)
        hit = sum(hits.values()) / len(hits) if hits else None
        table[name] = ({sl: (sum(v), len(v)) for sl, v in by.items()}, hit)

    order = ["all", "synthetic", "real"] + sorted({sl for t, _ in table.values() for sl in t} - {"all", "synthetic", "real"})
    names = [n for n, _ in runs]
    lines = ["| Slice | n | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
    for sl in order:
        n = next((t[sl][1] for t, _ in table.values() if sl in t), 0)
        if not n:
            continue
        cells = [f"{100 * table[x][0][sl][0] / n:.1f}%" if sl in table[x][0] else "" for x in names]
        lines.append(f"| {sl} | {n} | " + " | ".join(cells) + " |")
    lines.append("| retrieval hit@3 (answerable) | | " + " | ".join(
        f"{table[x][1]:.2f}" if table[x][1] is not None else "–" for x in names) + " |")
    text = "\n".join(lines)
    (out / "summary.md").write_text("Proxy correctness (key facts present, or abstained on an unanswerable item). "
                                    "Not the 0-2 rubric.\n\n" + text + "\n")
    print(text)


if __name__ == "__main__":
    main()
