import os, re, tiktoken
from crawler.utils import get_hash

enc = tiktoken.get_encoding("cl100k_base")
os.makedirs("chunks", exist_ok=True)

# Target: 400-800 tokens per chunk, 50-100 token overlap
MIN_TOKENS = 400
MAX_TOKENS = 800
OVERLAP_TOKENS = 50


def _extract_section_path(text):
    """Extract section headings from markdown-formatted text."""
    path = []
    for line in text.split("\n"):
        line = line.strip()
        if line.startswith("# "):
            path = [line[2:].strip()]
        elif line.startswith("## "):
            path = path[:1] + [line[3:].strip()]
        elif line.startswith("### "):
            path = path[:2] + [line[4:].strip()]
    return path


def _detect_page_no(text):
    """Try to detect page number from text markers like '--- Page N ---'."""
    m = re.search(r'---\s*Page\s+(\d+)\s*---', text)
    if m:
        return int(m.group(1))
    return 1


def chunk_text(text, title, url, page_no=1):
    chunks = []
    h = get_hash(url)

    # Split on semantic boundaries: headings, double newlines, then sentences
    # First split by headings and paragraphs
    paragraphs = re.split(r'\n\s*\n', text)

    sentences = []
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        # Split paragraph into sentences
        sents = re.split(r'(?<=[.!?])\s+', para)
        sentences.extend(sents)

    current_sentences = []
    current_tokens = 0
    start_char = 0
    idx = 0

    for sent in sentences:
        if not sent.strip():
            continue
        sent_tokens = len(enc.encode(sent))

        if current_tokens + sent_tokens > MAX_TOKENS and current_sentences:
            current_text = " ".join(current_sentences)
            end_char = start_char + len(current_text)

            # HARD LIMIT: slice to exactly MAX_TOKENS if too big
            tokens = enc.encode(current_text)
            if len(tokens) > MAX_TOKENS:
                current_text = enc.decode(tokens[:MAX_TOKENS])
                end_char = start_char + len(current_text)

            section_path = _extract_section_path(current_text)
            detected_page = _detect_page_no(current_text)
            actual_page = detected_page if detected_page > 1 else page_no

            chunks.append({
                "chunk_id": f"{h}:{idx:04d}", "url": url, "title": title,
                "section_path": section_path, "page_no": actual_page,
                "char_start": start_char, "char_end": end_char,
                "token_estimate": len(enc.encode(current_text)), "text": current_text
            })
            idx += 1

            # Overlap: last OVERLAP_TOKENS tokens for continuity
            prev_tokens = enc.encode(current_text)
            overlap_text = enc.decode(prev_tokens[-OVERLAP_TOKENS:])
            overlap_tokens = len(enc.encode(overlap_text))

            current_sentences = [overlap_text, sent]
            current_tokens = overlap_tokens + sent_tokens
            start_char = end_char - len(overlap_text)
        else:
            current_sentences.append(sent)
            current_tokens += sent_tokens

    # SAVE LAST CHUNK
    if current_sentences:
        current_text = " ".join(current_sentences)
        end_char = start_char + len(current_text)

        tokens = enc.encode(current_text)
        if len(tokens) > MAX_TOKENS:
            current_text = enc.decode(tokens[:MAX_TOKENS])
            end_char = start_char + len(current_text)

        section_path = _extract_section_path(current_text)
        detected_page = _detect_page_no(current_text)
        actual_page = detected_page if detected_page > 1 else page_no

        chunks.append({
            "chunk_id": f"{h}:{idx:04d}", "url": url, "title": title,
            "section_path": section_path, "page_no": actual_page,
            "char_start": start_char, "char_end": end_char,
            "token_estimate": len(enc.encode(current_text)), "text": current_text
        })

    return chunks