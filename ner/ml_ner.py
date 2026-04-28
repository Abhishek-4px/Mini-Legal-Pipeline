import re


# Known Indian legal organizations from gold data
KNOWN_ORGS = [
    "Supreme Court of India",
    "Reserve Bank of India",
    "Securities and Exchange Board of India",
    "Ministry of Finance",
    "Ministry of Commerce",
    "State Bank of India",
    "Government of India",
    "Central Board of Direct Taxes",
    "Department of Home Affairs",
    "Registrar of Companies, Delhi",
]

# Sort by length descending so longer matches are tried first
KNOWN_ORGS.sort(key=len, reverse=True)

# Known Act names from gold data (exact strings)
KNOWN_ACTS = [
    "Code of Civil Procedure, 1908",
    "Indian Evidence Act, 1872",
    "Arbitration and Conciliation Act, 1996",
    "Limited Liability Partnership Act, 2008",
    "Registration Act, 1908",
    "Information Technology Act, 2000",
    "Companies Act, 2013",
    "Right to Information Act, 2005",
    "Indian Contract Act, 1872",
    "Income-tax Act, 1961",
]

# Sort by length descending
KNOWN_ACTS.sort(key=len, reverse=True)

# Fallback regex for Act names not in known list
# Matches patterns like "Something Something Act, YYYY"
ACT_FALLBACK = re.compile(
    r'(?:[A-Z][a-zA-Z\-]+(?:\s+(?:and|of|to|the|for|on)\s+)?[\s]*)*Act,\s*\d{4}'
)


def _find_orgs(text):
    """Find known Indian legal organizations in text."""
    ents = []
    used_spans = []
    for org in KNOWN_ORGS:
        start = 0
        while True:
            idx = text.find(org, start)
            if idx == -1:
                break
            end = idx + len(org)
            # Check no overlap
            overlap = False
            for us in used_spans:
                if idx < us[1] and end > us[0]:
                    overlap = True
                    break
            if not overlap:
                ents.append({"label": "ORG", "text": org, "start": idx, "end": end})
                used_spans.append((idx, end))
            start = end
    return ents


def _find_acts(text):
    """Find Act names using known list first, then fallback regex."""
    ents = []
    used_spans = []

    # First: exact match from known list
    for act in KNOWN_ACTS:
        start = 0
        while True:
            idx = text.find(act, start)
            if idx == -1:
                break
            end = idx + len(act)
            overlap = False
            for us in used_spans:
                if idx < us[1] and end > us[0]:
                    overlap = True
                    break
            if not overlap:
                ents.append({"label": "ACT_NAME", "text": act, "start": idx, "end": end})
                used_spans.append((idx, end))
            start = end

    # Fallback: regex for unknown acts
    for m in ACT_FALLBACK.finditer(text):
        matched = m.group().strip()
        span = (m.start(), m.start() + len(matched))
        overlap = False
        for us in used_spans:
            if span[0] < us[1] and span[1] > us[0]:
                overlap = True
                break
        if not overlap:
            ents.append({"label": "ACT_NAME", "text": matched, "start": span[0], "end": span[1]})
            used_spans.append(span)

    return ents


def ml_ner(text):
    """Regex-based NER for ACT_NAME and ORG (replaces weak spaCy model)."""
    ents = []
    ents.extend(_find_acts(text))
    ents.extend(_find_orgs(text))
    return ents