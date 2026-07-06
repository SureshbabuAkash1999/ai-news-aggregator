from datetime import datetime, timedelta, timezone
from typing import List, Optional

import feedparser
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify

from app.scrapers.openai_blog import BlogArticle  # same shape, reuse


class AnthropicScraper:
    """Anthropic has no official RSS — we use a maintained community mirror,
    then fetch each article page and convert the body to markdown."""

    RSS_URLS = [
        "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_news.xml",
        "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_research.xml",
        "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_engineering.xml",
    ]

    def get_articles(self, hours: int = 24) -> List[BlogArticle]:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        articles, seen = [], set()

        for rss_url in self.RSS_URLS:
            for entry in feedparser.parse(rss_url).entries:
                parsed = getattr(entry, "published_parsed", None)
                if not parsed:
                    continue
                published = datetime(*parsed[:6], tzinfo=timezone.utc)
                guid = entry.get("id", entry.get("link", ""))
                if published < cutoff or guid in seen:
                    continue
                seen.add(guid)
                tags = entry.get("tags")
                articles.append(BlogArticle(
                    guid=guid,
                    title=entry.get("title", ""),
                    url=entry.get("link", ""),
                    description=entry.get("description", ""),
                    published_at=published,
                    category=tags[0].get("term") if tags else None,
                ))
        return articles

    def url_to_markdown(self, url: str) -> Optional[str]:
        try:
            resp = requests.get(url, timeout=30,
                                headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            body = soup.find("article") or soup.find("main") or soup.body
            for tag in body.find_all(["nav", "footer", "script", "style"]):
                tag.decompose()  # strip non-content elements
            return markdownify(str(body), heading_style="ATX")
        except Exception:
            return None


if __name__ == "__main__":
    scraper = AnthropicScraper()
    arts = scraper.get_articles(hours=168)
    for a in arts:
        print(a.published_at.date(), "|", a.title)
    if arts:
        md = scraper.url_to_markdown(arts[0].url)
        print("\nMarkdown preview:\n", (md or "FAILED")[:500])