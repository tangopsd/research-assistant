from db import connect
from search import search_arxiv
from rank import rank_papers

def save_papers(query_id, papers):
    db = connect()
    # remove earlier paper results so reruns don't duplicate them
    db.execute("DELETE FROM sources WHERE query_id = ? AND type = 'paper'", (query_id,))
    for p in papers:
        db.execute(
            "INSERT INTO sources (query_id, type, title, url, content, relevance_score) "
            "VALUES (?, 'paper', ?, ?, ?, ?)",
            (query_id, p["title"], p["url"], p["content"], p["score"]),
        )
    db.commit()
    db.close()

if __name__ == "__main__":
    question = "How do papers reduce the dimensions of multimodal embeddings?"
    papers = search_arxiv("multimodal embedding dimensionality reduction")
    save_papers(2, rank_papers(question, papers))

    db = connect()
    for row in db.execute(
        "SELECT title, relevance_score FROM sources "
        "WHERE query_id = 2 ORDER BY relevance_score DESC"
    ):
        print(row)
    db.close()