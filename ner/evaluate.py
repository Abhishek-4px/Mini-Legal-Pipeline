import json


def evaluate(pred_path, gold_path):
    """Evaluate NER predictions against gold data.
    Uses (label, text) tuples for entity-level matching.
    """
    preds = set()
    golds = set()

    with open(str(pred_path), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            for e in data.get("entities", []):
                preds.add((e["label"], e["text"]))

    with open(str(gold_path), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            for e in data.get("entities", []):
                golds.add((e["label"], e["text"]))

    tp = len(preds & golds)
    fp = len(preds - golds)
    fn = len(golds - preds)

    p = tp / (tp + fp) if (tp + fp) else 0
    r = tp / (tp + fn) if (tp + fn) else 0
    f1 = 2 * p * r / (p + r) if (p + r) else 0

    return {"precision": round(p, 4), "recall": round(r, 4), "f1": round(f1, 4)}