from db import connect

def save_sources(query_id, sources, source_type):
    db = connect()
    db.execute("DELETE FROM sources WHERE query_id = ? AND type = ?",
               (query_id, source_type))
    for s in sources:
        db.execute(
            "INSERT INTO sources (query_id, type, title, url, content, relevance_score) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (query_id, source_type, s["title"], s["url"], s["content"], s["score"]),
        )
    db.commit()
    db.close()