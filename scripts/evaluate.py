"""Standalone NER evaluation script.
Usage: python scripts/evaluate.py
Computes precision, recall, and F1 on gold_ner.jsonl.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def main():
    from ner.regex_ner import regex_ner
    from ner.ml_ner import ml_ner

    gold_path = os.path.join(ROOT, "data", "gold_ner.jsonl")
    pred_path = os.path.join(ROOT, "ner", "gold_predictions.jsonl")

    # Run NER on gold texts
    with open(gold_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    with open(pred_path, "w", encoding="utf-8") as out:
        for line in lines:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            text = data["text"]
            ents = regex_ner(text) + ml_ner(text)
            seen = set()
            deduped = []
            for e in ents:
                key = (e["label"], e["text"], e["start"], e["end"])
                if key not in seen:
                    seen.add(key)
                    deduped.append(e)
            out.write(json.dumps({"text": text, "entities": deduped}) + "\n")

    # Evaluate
    from ner.evaluate import evaluate
    scores = evaluate(pred_path, gold_path)
    print(f"Precision: {scores['precision']:.2f}")
    print(f"Recall: {scores['recall']:.2f}")
    print(f"F1 Score: {scores['f1']:.2f}")


if __name__ == "__main__":
    main()