import json
from llm import ask
from db import connect

def make_plan(query_id, question):
    reply = ask(
        "Plan the search for this research question. Reply with only JSON like "
        '{"papers": true, "web": false, "keywords": "two to four words"}. '
        "Use papers for academic methods, web for current events and products.\n\n"
        + question
    )
    try:
        plan = json.loads(reply[reply.index("{"):reply.rindex("}") + 1])
    except ValueError:
        plan = {"papers": True, "web": True, "keywords": question}

    db = connect()
    db.execute(
        "INSERT INTO agent_outputs (query_id, agent_name, output_text) "
        "VALUES (?, 'planner', ?)", (query_id, json.dumps(plan))
    )
    db.commit()
    db.close()
    return plan