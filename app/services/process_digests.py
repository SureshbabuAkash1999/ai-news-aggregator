import time

from app.agents.digest_agent import DigestAgent
from app.database.repository import Repository


def process_digests() -> dict:
    repo = Repository()
    agent = DigestAgent()
    items = repo.get_undigested()
    done = failed = 0

    for item in items:
        if not item["content"].strip():
            continue  # nothing to summarize (e.g. transcript unavailable)
        try:
            digest = agent.create_digest(
                item["article_type"], item["title"], item["content"]
            )
            repo.create_digest(
                item["article_type"], item["article_id"],
                item["url"], digest.title, digest.summary,
            )
            done += 1
        except Exception as e:
            print(f"digest failed for {item['article_id']}: {e}")
            failed += 1
        time.sleep(7)  # respect Gemini free-tier requests/minute

    repo.close()
    return {"total": len(items), "processed": done, "failed": failed}


if __name__ == "__main__":
    print(process_digests())