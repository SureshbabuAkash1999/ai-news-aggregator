from datetime import datetime, timedelta, timezone
from typing import List, Optional

import feedparser
from pydantic import BaseModel


class BlogArticle(BaseModel):
    guid: str
    title: str
    url: str
    description: str = ""
    published_at: datetime
    category: Optional[str] = None


class OpenAIScraper:
    """OpenAI publishes a standard RSS feed — simplest scraper of the three."""

    RSS_URL = "https://openai.com/news/rss.xml"

    def get_articles(self, hours: int = 24) -> List[BlogArticle]:
        feed = feedparser.parse(self.RSS_URL)
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        articles = []

        for entry in feed.entries:
            parsed = getattr(entry, "published_parsed", None)
            if not parsed:
                continue
            published = datetime(*parsed[:6], tzinfo=timezone.utc)
            if published < cutoff:
                continue
            tags = entry.get("tags")
            articles.append(BlogArticle(
                guid=entry.get("id", entry.link),
                title=entry.get("title", ""),
                url=entry.get("link", ""),
                description=entry.get("description", ""),
                published_at=published,
                category=tags[0].get("term") if tags else None,
            ))
        return articles


if __name__ == "__main__":
    for a in OpenAIScraper().get_articles(hours=168):
        print(a.published_at.date(), "|", a.title)