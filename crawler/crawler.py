from __future__ import annotations
import hashlib, json, logging, urllib.parse, urllib.robotparser
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from bs4 import BeautifulSoup
import httpx
from playwright.sync_api import sync_playwright

log = logging.getLogger(__name__)

@dataclass
class Page:
    url: str
    title: str
    text: str
    sha256: str
    crawled_at: str

class HESCrawler:
    def __init__(self, base_url: str = "https://www.hes.edu.in/", cache_dir: str = ".hes-cache"):
        self.base_url = base_url.rstrip("/") + "/"
        self.host = urllib.parse.urlparse(self.base_url).netloc
        self.cache = Path(cache_dir); self.cache.mkdir(exist_ok=True)
        self.client = httpx.Client(timeout=20, follow_redirects=True, headers={"User-Agent":"HES-AI-Assistant/1.0"})

    def allowed(self, url: str) -> bool:
        rp = urllib.robotparser.RobotFileParser(urllib.parse.urljoin(self.base_url, "robots.txt"))
        try: rp.read(); return rp.can_fetch("HES-AI-Assistant", url)
        except Exception: return True

    def internal(self, url: str) -> bool:
        p = urllib.parse.urlparse(url)
        return p.scheme in {"http","https"} and p.netloc == self.host

    def sitemap_urls(self) -> set[str]:
        urls=set()
        try:
            r=self.client.get(urllib.parse.urljoin(self.base_url,"sitemap.xml")); r.raise_for_status()
            soup=BeautifulSoup(r.text,"xml")
            urls={loc.text.strip() for loc in soup.find_all("loc") if self.internal(loc.text.strip())}
        except Exception as exc: log.info("sitemap unavailable: %s", exc)
        return urls

    def clean(self, html: str, url: str) -> tuple[str,str,set[str]]:
        soup=BeautifulSoup(html,"html.parser")
        for tag in soup(["script","style","noscript","svg","nav","footer","header","form"]): tag.decompose()
        title=(soup.title.string.strip() if soup.title and soup.title.string else "Happy English School")
        text="\n".join(s.strip() for s in soup.get_text("\n").splitlines() if len(s.strip())>2)
        links=set()
        for a in soup.find_all("a", href=True):
            href=urllib.parse.urljoin(url,a["href"]).split("#")[0]
            if self.internal(href): links.add(href)
        return title, text, links

    def fetch_html(self, url: str) -> tuple[str, str, int]:
        res = self.client.get(url)
        ctype = res.headers.get("content-type", "")
        if res.status_code < 400 and "text/html" in ctype and len(res.text) > 500:
            return res.text, ctype, res.status_code
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, wait_until="networkidle", timeout=20000)
            html = page.content()
            browser.close()
        return html, "text/html", 200

    def crawl(self, limit: int = 250) -> list[Page]:
        seen=set(); queue=list(self.sitemap_urls() or {self.base_url}); pages=[]
        while queue and len(seen)<limit:
            url=queue.pop(0).split("#")[0]
            if url in seen or not self.internal(url) or not self.allowed(url): continue
            seen.add(url)
            try:
                html, ctype, status = self.fetch_html(url)
                if status>=400 or "text/html" not in ctype: continue
                title,text,links=self.clean(html,url)
                if len(text)<80: continue
                digest=hashlib.sha256(text.encode()).hexdigest()
                pages.append(Page(url,title,text,digest,datetime.now(timezone.utc).isoformat()))
                queue.extend(sorted(links-seen-set(queue)))
            except Exception as exc: log.warning("crawl failed %s: %s", url, exc)
        return pages

    def diff_and_store(self, pages: list[Page]) -> dict:
        path=self.cache/"pages.json"
        old=json.loads(path.read_text()) if path.exists() else {}
        new={p.url:p.__dict__ for p in pages}
        added=[u for u in new if u not in old]; deleted=[u for u in old if u not in new]
        updated=[u for u in new if u in old and new[u]["sha256"]!=old[u]["sha256"]]
        path.write_text(json.dumps(new, indent=2))
        return {"pages": pages, "added": added, "updated": updated, "deleted": deleted, "total": len(new), "last_crawl": datetime.now(timezone.utc).isoformat()}
