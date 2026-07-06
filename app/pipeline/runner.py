from typing import Dict

from app.config import YOUTUBE_CHANNELS
from app.database.repository import Repository
from app.scrapers.anthropic_blog import AnthropicScraper
from app.scrapers.openai_blog import OpenAIScraper
from app.scrapers.youtube import YouTubeScraper


def run_scrapers(hours: int = 24) -> Dict[str, int]:
    repo = Repository()
    counts = {}

    videos = []
    yt = YouTubeScraper()
    for channel_id in YOUTUBE_CHANNELS:
        videos.extend(yt.scrape_channel(channel_id, hours=hours))
    counts["youtube"] = repo.bulk_create_youtube_videos(
        [v.model_dump() for v in videos]
    )

    counts["openai"] = repo.bulk_create_openai_articles(
        [a.model_dump() for a in OpenAIScraper().get_articles(hours=hours)]
    )

    anthropic = AnthropicScraper()
    articles = anthropic.get_articles(hours=hours)
    rows = []
    for a in articles:
        row = a.model_dump()
        row["markdown"] = anthropic.url_to_markdown(a.url)
        rows.append(row)
    counts["anthropic"] = repo.bulk_create_anthropic_articles(rows)

    repo.close()
    return counts


if __name__ == "__main__":
    counts = run_scrapers(hours=500)
    print(f"New rows — {counts}")