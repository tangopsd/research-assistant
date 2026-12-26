from llm import ask
from db import connect

def get_keywords(query_id, question):
    keywords = ask(
        "Give 2 to 4 search keywords for finding arXiv papers on this "
        "question. Reply with only the words, separated by spaces.\n\n"
        + question
    ).strip()

    db = connect()
    db.execute(
        "INSERT INTO agent_outputs (query_id, agent_name, output_text) "
        "VALUES (?, 'planner', ?)", (query_id, keywords)
    )
    db.commit()
    db.close()
    return keywords