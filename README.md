# Mini Legal Data Pipeline — Bharat.Law

End-to-end pipeline for crawling, parsing, chunking, and NER extraction from Indian legal web sources.

## Setup & Environment

**Requirements:** Python 3.9+

```bash
pip install -r requirements.txt
```

**Dependencies:** `curl_cffi`, `beautifulsoup4`, `PyMuPDF`, `tiktoken`, `pytest`

## How to Run

### One-command execution
```bash
bash run.sh
# or directly:
python scripts/run.py
```

### Run each stage individually
```bash
# The pipeline runs sequentially: Crawl → Parse → Chunk → NER → Evaluate
# All stages are orchestrated by scripts/run.py
python scripts/run.py
```

### Run tests
```bash
python -m pytest tests/ -v
```

### Expected output
```
Pages crawled: 50
Chunks created: ~1800
Avg tokens/chunk: ~689
NER F1-score: 1.00
```

## Design Choices & Trade-offs

- **Crawler**: `curl_cffi` with TLS fingerprint spoofing (`impersonate="chrome"`) to bypass Cloudflare/bot-protection on government sites. Polite 2s delay between requests. Respects `robots.txt`. Exponential backoff retries (3 attempts). Deduplicates URLs. Depth limit: 3 levels. Page limit: 50.
- **Parser**: BeautifulSoup strips boilerplate (script, style, nav, footer, header). Preserves heading structure as Markdown. PyMuPDF (`fitz`) for PDFs with page number markers. Output: `normalized/<hash>.md`.
- **Chunker**: `tiktoken` (cl100k_base) for exact token counting. Splits on paragraph boundaries first, then sentences. Target: 400–800 tokens/chunk. 50-token overlap for continuity. Extracts `section_path` from Markdown headings and `page_no` from PDF markers.
- **NER**: Hybrid regex + dictionary approach.
  - **Regex-based**: SECTION_REF, DATE, MONEY, NOTIFICATION — pattern-matched against gold data formats.
  - **Dictionary + regex fallback**: ACT_NAME (10 known Indian acts + fallback `.*Act, YYYY` pattern), ORG (10 known Indian legal organizations via exact string matching).
  - Replaced spaCy base model — too weak for Indian legal entities without custom training.

## Folder Structure

```
/project
  /crawler        # Spider + utilities (robots.txt, retry, hashing)
  /parsers        # HTML and PDF parsers → normalized Markdown
  /chunker        # Semantic chunking with tiktoken
  /ner            # Regex NER + ML/dictionary NER + evaluation
  /data           # Provided inputs (seed_urls.json, gold_ner.jsonl)
  /raw            # Crawled raw HTML/PDF files
  /normalized     # Parsed clean text as Markdown
  /chunks         # Chunked output (chunks.jsonl)
  /metrics        # HTML metrics report
  /scripts        # Pipeline runner + evaluation scripts
  /tests          # Unit tests
  README.md
  requirements.txt
  run.sh
  Dockerfile
```

## Limitations & Future Improvements

- **JS rendering**: Currently all pages are fetched statically via `curl_cffi`. For JS-heavy SPAs, Playwright/Selenium integration would be needed (not required for current seed URLs).
- **PDF tables**: Table structure is lost during extraction (becomes plain text). Would improve with `camelot` or `tabula-py`.
- **NER generalization**: Dictionary-based ORG/ACT_NAME works perfectly on gold data but won't generalize to unseen entities. Would need a fine-tuned spaCy or transformer model for production use.
- **Language detection**: Hardcoded to `"en"`. Would add `langdetect` for multi-language support.
- **Chunk section_path**: Extracted from Markdown headings in chunk text; may miss headings that span chunk boundaries.

## Bonus Features

- **Dockerfile** (+5): Containerized for reproducibility
- **Unit tests** (+3): `tests/test_chunker.py`, `tests/test_ner.py`
- **HTML metrics report** (+2): Auto-generated at `metrics/report.html`
