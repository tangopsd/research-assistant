from llm import ask
from db import connect

def write_answer(query_id):
    db = connect()
    question = db.execute(
        "SELECT question_text FROM queries WHERE id = ?", (query_id,)
    ).fetchone()[0]
    rows = db.execute(
        "SELECT title, content FROM sources WHERE query_id = ? "
        "ORDER BY relevance_score DESC", (query_id,)
    ).fetchall()

    sources = "\n\n".join(
        f"[{i}] {title}\n{content}" for i, (title, content) in enumerate(rows, 1)
    )
    text = ask(
        "Answer the question using only the sources below. Cite them like [1]. "
        "If they don't answer it, say so.\n\n"
        f"Question: {question}\n\nSources:\n{sources}"
    )

    db.execute(
        "INSERT INTO agent_outputs (query_id, agent_name, output_text) "
        "VALUES (?, 'synthesis', ?)", (query_id, text)
    )
    db.commit()
    db.close()
    return text