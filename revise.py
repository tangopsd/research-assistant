from llm import ask
from db import connect
from critic import critique

MAX_REVISIONS = 2

def check_and_revise(query_id, draft):
    db = connect()
    rows = db.execute(
        "SELECT title, content FROM sources WHERE query_id = ? "
        "ORDER BY relevance_score DESC", (query_id,)
    ).fetchall()
    sources = "\n\n".join(
        f"[{i}] {t}\n{c}" for i, (t, c) in enumerate(rows, 1)
    )

    revisions = 0
    feedback = critique(query_id, draft)
    while not feedback.upper().startswith("PASS") and revisions < MAX_REVISIONS:
        draft = ask(
            "Revise the draft to fix the problems listed. Use only the sources, "
            "keep the citations, and reply with only the revised answer.\n\n"
            f"Sources:\n{sources}\n\nDraft:\n{draft}\n\nProblems:\n{feedback}"
        )
        revisions += 1
        feedback = critique(query_id, draft)

    status = "complete" if feedback.upper().startswith("PASS") else "failed"
    if status == "complete":
        db.execute(
            "INSERT INTO final_answers (query_id, answer_text, was_revised) "
            "VALUES (?, ?, ?)", (query_id, draft, int(revisions > 0))
        )
    db.execute("UPDATE queries SET status = ? WHERE id = ?", (status, query_id))
    db.commit()
    db.close()
    return draft, status, revisions