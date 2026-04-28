import re


def regex_ner(text):
    ents = []

    # SECTION_REF — match all gold patterns:
    # "Clause (b) of Sub-section (1) of Section 7"
    # "Sub-section (2) of Section 1"
    # "Order I Rule 8"
    # "Section 2(1)(a)", "Section 1(2)", "Section 10", "Section 4A"
    # "Rule 8"
    sec_patterns = [
        # Clause (x) of Sub-section (y) of Section z
        r'Clause\s*\([^)]+\)\s+of\s+Sub-section\s*\([^)]+\)\s+of\s+Section\s+\d+(?:\([^)]*\))*',
        # Sub-section (x) of Section y
        r'Sub-section\s*\([^)]+\)\s+of\s+Section\s+\d+(?:\([^)]*\))*',
        # Order I Rule 8
        r'Order\s+[IVXLCDM\d]+\s+Rule\s+\d+',
        # Section 2(1)(a), Section 1(2), Section 10, Section 4A
        r'Section\s+\d+(?:\([^)]*\))*[A-Z]?',
        # Rule 8
        r'Rule\s+\d+',
    ]
    sec_combined = re.compile('|'.join(sec_patterns))
    used_spans = []
    for m in sec_combined.finditer(text):
        span = (m.start(), m.end())
        # skip if overlapping with already found
        overlap = False
        for us in used_spans:
            if span[0] < us[1] and span[1] > us[0]:
                overlap = True
                break
        if not overlap:
            matched = m.group().strip()
            ents.append({"label": "SECTION_REF", "text": matched, "start": m.start(), "end": m.start() + len(matched)})
            used_spans.append(span)

    # NOTIFICATION — S.O. xxx(E) or G.S.R. xxx(E)
    notif_pattern = re.compile(r'(?:S\.O\.|G\.S\.R\.)\s*\d+(?:\([A-Z]\))?')
    for m in notif_pattern.finditer(text):
        ents.append({"label": "NOTIFICATION", "text": m.group(), "start": m.start(), "end": m.end()})

    # DATE — multiple formats from gold data:
    # DD-MM-YYYY, DD/MM/YYYY, YYYY-MM-DD
    # DD Month YYYY (e.g. "03 July 2017", "31 August 2020", "09 January 2016")
    date_patterns = [
        r'\d{4}-\d{2}-\d{2}',                                                   # YYYY-MM-DD
        r'\d{2}[/\-]\d{2}[/\-]\d{4}',                                            # DD/MM/YYYY or DD-MM-YYYY
        r'\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}',  # DD Month YYYY
    ]
    date_combined = re.compile('|'.join(date_patterns))
    for m in date_combined.finditer(text):
        ents.append({"label": "DATE", "text": m.group(), "start": m.start(), "end": m.end()})

    # MONEY — ₹XX,XX,XXX or USD XXXXX or INR XXXXXXX or Rs. XX
    # Gold patterns: "₹95,79,089", "USD 35152", "INR 1207935", "₹421,172"
    money_pattern = re.compile(r'(?:₹|USD|INR|Rs\.?)\s*[\d,]+(?:\.\d{1,2})?')
    for m in money_pattern.finditer(text):
        ents.append({"label": "MONEY", "text": m.group(), "start": m.start(), "end": m.end()})

    return ents