import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_proxy_scores_by_slice(tmp_path):
    items = [
        {"id": "a", "question": "q", "slice": ["lookup"], "gold": {"answerable": True, "key_facts": ["$1,200"], "support": ["n1"]}},
        {"id": "b", "question": "q", "slice": ["unanswerable", "real"], "gold": {"answerable": False, "key_facts": [], "support": []}},
    ]
    (tmp_path / "items.jsonl").write_text("".join(json.dumps(i) + "\n" for i in items))
    preds = [{"id": "a", "answer": "It is 1200 dollars, so $1,200.", "abstained": False},
             {"id": "b", "answer": "the notes don't say", "abstained": True}]
    (tmp_path / "X_pred.jsonl").write_text("".join(json.dumps(p) + "\n" for p in preds))
    (tmp_path / "X_trajectory.jsonl").write_text(json.dumps({"id": "a", "retrieved": [{"note_id": "n1"}]}) + "\n")
    out = subprocess.run([sys.executable, str(ROOT / "eval/score_notes_proxy.py"), "--items", str(tmp_path / "items.jsonl"),
                          "--run", f"X={tmp_path / 'X'}", "--out-dir", str(tmp_path / "o")],
                         capture_output=True, text=True, check=True).stdout
    assert "| all | 2 | 100.0% |" in out and "| real | 1 | 100.0% |" in out and "| synthetic | 1 | 100.0% |" in out
    assert "| retrieval hit@3 (answerable) | | 1.00 |" in out
    assert (tmp_path / "o" / "X_proxy_scores.csv").read_text().splitlines() == ["id,score", "a,1", "b,1"]
