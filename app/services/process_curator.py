from app.agents.curator_agent import CuratorAgent
from app.database.repository import Repository


def process_curator() -> dict:
    repo = Repository()
    digests = repo.get_all_digests()
    if not digests:
        repo.close()
        return {"ranked": 0}

    result = CuratorAgent().rank(
        [{"id": d.id, "title": d.title, "summary": d.summary} for d in digests]
    )
    for ranked in result.articles:
        repo.update_ranking(ranked.digest_id, ranked.relevance_score,
                            ranked.rank, ranked.reasoning)
    repo.close()
    return {"ranked": len(result.articles)}


if __name__ == "__main__":
    print(process_curator())