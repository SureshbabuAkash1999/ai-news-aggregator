from datetime import datetime, timedelta, timezone
from typing import List, Optional

import feedparser
from pydantic import BaseModel
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled


class ChannelVideo(BaseModel):
    video_id: str
    title: str
    url: str
    channel_id: str
    published_at: datetime
    description: str = ""
    transcript: Optional[str] = None


class YouTubeScraper:
    """Scrapes recent videos from channel RSS feeds + fetches transcripts."""

    def __init__(self):
        self.transcript_api = YouTubeTranscriptApi()

    def _rss_url(self, channel_id: str) -> str:
        return f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"

    def get_transcript(self, video_id: str) -> Optional[str]:
        try:
            fetched = self.transcript_api.fetch(video_id)
            return " ".join(snippet.text for snippet in fetched.snippets)
        except (TranscriptsDisabled, NoTranscriptFound):
            return None
        except Exception:
            return None  # network hiccups etc. — video still gets stored

    def scrape_channel(self, channel_id: str, hours: int = 500) -> List[ChannelVideo]:
        feed = feedparser.parse(self._rss_url(channel_id))
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        videos = []

        for entry in feed.entries:
            if "/shorts/" in entry.link:
                continue
            published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            if published < cutoff:
                continue
            video_id = entry.link.split("v=")[-1].split("&")[0]
            videos.append(ChannelVideo(
                video_id=video_id,
                title=entry.title,
                url=entry.link,
                channel_id=channel_id,
                published_at=published,
                description=entry.get("summary", ""),
                transcript=self.get_transcript(video_id),
            ))
        return videos


if __name__ == "__main__":
    scraper = YouTubeScraper()
    vids = scraper.scrape_channel("UCawZsQWqfGSbCI5yjkdVkTA", hours=500)
    for v in vids:
        print(v.title, "| transcript:", "yes" if v.transcript else "no")