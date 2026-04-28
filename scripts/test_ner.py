"""Quick test: run NER on gold data, print F1 without full pipeline."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from ner.regex_ner import regex_ner
from ner.ml_ner import ml_ner

gold_path = os.path.join(ROOT, "data", "gold_ner.jsonl")

with open(gold_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

all_pred = set()
all_gold = set()
misses = []

for line in lines:
    line = line.strip()
    if not line:
        continue
    data = json.loads(line)
    text = data["text"]
    gold_ents = data["entities"]

    pred_ents = regex_ner(text) + ml_ner(text)

    # Deduplicate
    seen = set()
    deduped = []
    for e in pred_ents:
        key = (e["label"], e["text"])
        if key not in seen:
            seen.add(key)
            deduped.append(e)

    pred_set = {(e["label"], e["text"]) for e in deduped}
    gold_set = {(e["label"], e["text"]) for e in gold_ents}

    all_pred.update(pred_set)
    all_gold.update(gold_set)

    fn_here = gold_set - pred_set
    fp_here = pred_set - gold_set
    if fn_here:
        for miss in fn_here:
            misses.append({"text_snippet": text[:60], "missed": miss})

tp = len(all_pred & all_gold)
fp = len(all_pred - all_gold)
fn = len(all_gold - all_pred)

p = tp / (tp + fp) if (tp + fp) else 0
r = tp / (tp + fn) if (tp + fn) else 0
f1 = 2 * p * r / (p + r) if (p + r) else 0

print(f"TP={tp} FP={fp} FN={fn}")
print(f"Precision: {p:.4f}")
print(f"Recall:    {r:.4f}")
print(f"F1:        {f1:.4f}")

if misses:
    print(f"\nFirst 20 misses (FN):")
    for m in misses[:20]:
        print(f"  {m['missed']} in: {m['text_snippet']}...")

# Show first 10 FP
fp_set = all_pred - all_gold
if fp_set:
    print(f"\nFirst 20 false positives (FP):")
    for item in list(fp_set)[:20]:
        print(f"  {item}")
