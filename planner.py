import json
from llm import ask
from db import connect

def make_plan(query_id, question):
    reply = ask(
        "Break this research question into 1 to 3 focused sub-questions. Use 1 if "
        "it is already simple. Reply with only JSON like "
        '{"sub_questions": [{"question": "...", "source": "papers", '
        '"keywords": "two to four words"}]}. '
        'source is "papers" (academic methods), "web" (current events, products) '
        'or "both". If this is not a meaningful question, reply '
        '{"sub_questions": []}.\n\n' + question
    )
    try:
        plan = json.loads(reply[reply.index("{"):reply.rindex("}") + 1])
        plan["sub_questions"] = [
            s for s in plan["sub_questions"] if s.get("question")][:3]
    except (ValueError, KeyError, TypeError, AttributeError):
        plan = {"sub_questions": [
            {"question": question, "source": "both", "keywords": question}]}

    db = connect()
    db.execute(
        "INSERT INTO agent_outputs (query_id, agent_name, output_text) "
        "VALUES (?, 'planner', ?)", (query_id, json.dumps(plan))
    )
    db.commit()
    db.close()
    return plan