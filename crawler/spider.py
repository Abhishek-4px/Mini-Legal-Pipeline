import json, time, os
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from crawler.utils import get_hash, can_crawl, retry_get


def crawl(seed_urls, max_depth=3):
    """Crawl seed URLs up to max_depth levels.
    
    - Respects robots.txt via can_crawl()
    - Deduplicates URLs
    - Retries with exponential backoff via retry_get()
    - Polite 2s delay between requests
    - Stores raw content in raw/ directory
    - Writes crawl_index.jsonl
    """
    from curl_cffi import requests as cffi_requests
    session = cffi_requests.Session()
    seen = set()
    queue = [(u, 0) for u in seed_urls]
    os.makedirs("raw", exist_ok=True)
    index = []

    while queue and len(index) < 50:
        url, depth = queue.pop(0)
        if depth > max_depth or url in seen:
            continue
        seen.add(url)
        parsed = urlparse(url)
        if not can_crawl(parsed):
            print(f"Blocked by robots.txt: {url}")
            continue

        time.sleep(2)  # polite delay
        resp, used_js = retry_get(url, session)
        if not resp:
            print(f"Failed: {url}")
            continue

        # Detect content type
        content_type = resp.headers.get("content-type", "text/html").lower()
        is_pdf = "pdf" in content_type or url.lower().endswith(".pdf")

        if is_pdf:
            # Save PDF as binary
            h = get_hash(url)
            path = f"raw/{h}.pdf"
            with open(path, "wb") as f:
                f.write(resp.content)
            raw_len = len(resp.content)
        else:
            raw_text = resp.text
            if len(raw_text) < 100:
                print(f"Empty: {url}")
                continue
            h = get_hash(url)
            path = f"raw/{h}.html"
            with open(path, "w", encoding="utf-8") as f:
                f.write(raw_text)
            raw_len = len(raw_text)

        ct_label = "application/pdf" if is_pdf else "text/html"
        index.append({
            "url": url,
            "status": resp.status_code,
            "content_type": ct_label,
            "used_js": used_js,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "path_to_raw": path
        })

        # Only follow links from HTML pages
        if not is_pdf:
            soup = BeautifulSoup(resp.text, 'html.parser')
            for a in soup.find_all('a', href=True):
                next_url = urljoin(url, a['href'])
                np = urlparse(next_url)
                if np.netloc == parsed.netloc and next_url not in seen:
                    queue.append((next_url, depth + 1))

    with open("crawl_index.jsonl", "w", encoding="utf-8") as f:
        for item in index:
            f.write(json.dumps(item) + "\n")

    return index