import logging

from dotenv import load_dotenv

load_dotenv()

from app.pipeline.runner import run_scrapers
from app.services.process_curator import process_curator
from app.services.process_digests import process_digests
from app.services.process_embeddings import process_embeddings

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def run_daily_pipeline(hours: int = 24) -> dict:
    results = {}

    log.info("[1/4] Scraping sources...")
    results["scraped"] = run_scrapers(hours=hours)
    log.info("scraped: %s", results["scraped"])

    log.info("[2/4] Creating digests...")
    results["digests"] = process_digests()
    log.info("digests: %s", results["digests"])

    log.info("[3/4] Embedding digests...")
    results["embeddings"] = process_embeddings()
    log.info("embeddings: %s", results["embeddings"])

    log.info("[4/4] Ranking with curator...")
    results["curator"] = process_curator()
    log.info("curator: %s", results["curator"])

    return results


if __name__ == "__main__":
    run_daily_pipeline(hours=500)