import os
from bs4 import BeautifulSoup
from crawler.utils import get_hash

def parse_html(raw_text, url):
    soup = BeautifulSoup(raw_text, 'html.parser')
    for s in soup(['script', 'style', 'nav', 'footer', 'header']): s.decompose()
    
    title = soup.find('title').text.strip() if soup.find('title') else "No Title"
    text = ""
    
    for tag in soup.find_all(['h1','h2','h3','h4','p','li']):
        if tag.name.startswith('h'): text += f"\n\n# {tag.get_text(strip=True)}\n\n"
        elif tag.name == 'li': text += f"- {tag.get_text(strip=True)}\n"
        else: text += f"{tag.get_text(strip=True)}\n\n"
    
    if not text.strip():
        body = soup.find('body')
        text = body.get_text(separator="\n", strip=True) if body else soup.get_text(separator="\n", strip=True)
        
    text = text.replace("\n\n\n", "\n\n").strip()
    h = get_hash(url)
    out_path = os.path.join("normalized", f"{h}.md")
    os.makedirs("normalized", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f: f.write(text)
    
    return {"url": url, "url_hash": h, "source_type": "html", "title": title, "detected_language": "en", "char_count": len(text), "path_to_text": out_path}