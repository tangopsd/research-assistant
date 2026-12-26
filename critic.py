from llm import ask
from db import connect

def critique(query_id, draft):
    db = connect()
    rows = db.execute(
        "SELECT title, content FROM sources WHERE query_id = ? "
        "ORDER BY relevance_score DESC", (query_id,)   # same order as answer.py
    ).fetchall()
    sources = "\n\n".join(
        f"[{i}] {title}\n{content}" for i, (title, content) in enumerate(rows, 1)
    )

    feedback = ask(
        "Check each claim in the draft against the source it cites. List every "
        "claim that is unsupported or overstated, with the reason. "
        "Judge only by the sources, not your own knowledge. If sources conflict, "
        "trust official documentation over blogs. "
        "If there are none, reply with only PASS.\n\n"
        f"Sources:\n{sources}\n\nDraft:\n{draft}"
    ).strip()

    db.execute(
        "INSERT INTO agent_outputs (query_id, agent_name, output_text) "
        "VALUES (?, 'critic', ?)", (query_id, feedback)
    )
    db.commit()
    db.close()
    return feedback