import hashlib, time
from curl_cffi import requests
from urllib.robotparser import RobotFileParser

USER_AGENT = "BharatLawBot/1.0 (+https://bharat.law; legal-research-crawler)"


def get_hash(url):
    return hashlib.md5(url.encode()).hexdigest()


def can_crawl(url):
    """Check robots.txt before crawling."""
    try:
        rp = RobotFileParser()
        rp.set_url(f"{url.scheme}://{url.netloc}/robots.txt")
        rp.read()
        return rp.can_fetch(USER_AGENT, url.geturl())
    except:
        return True


def retry_get(url, session, max_retries=3):
    """Retry with exponential backoff. Returns (response, used_js)."""
    if session is None:
        session = requests.Session()
    for i in range(max_retries):
        try:
            r = session.get(
                url,
                timeout=20,
                impersonate="chrome",
                headers={"User-Agent": USER_AGENT},
            )
            return r, False
        except Exception as e:
            wait = 2 ** i
            print(f"  Retry {i+1}/{max_retries} for {url} (wait {wait}s): {e}")
            time.sleep(wait)
    return None, False