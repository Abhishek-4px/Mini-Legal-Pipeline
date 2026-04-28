import os
import fitz
from crawler.utils import get_hash

def parse_pdf(path, url):
    doc = fitz.open(path)
    text = ""
    for i, page in enumerate(doc): text += f"\n--- Page {i+1} ---\n{page.get_text()}"
    doc.close()
    
    h = get_hash(url)
    out_path = os.path.join("normalized", f"{h}.md")
    os.makedirs("normalized", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f: f.write(text)
    return {"url": url, "url_hash": h, "source_type": "pdf", "title": "PDF Doc", "detected_language": "en", "char_count": len(text), "path_to_text": out_path}