import time
from db import connect
from planner import make_plan
from search import search_arxiv
from websearch import search_web
from rank import rank_papers
from save import save_sources
from answer import write_answer
from revise import check_and_revise

PER_SUB_QUESTION = 3   # best results kept for each sub-question

def gather(plan, progress):
    found = {}   # url -> source, so duplicates are dropped
    for sub in plan["sub_questions"]:
        question, source = sub["question"], sub.get("source", "both")
        progress(f"Searching: {question}")
        results = []
        if source in ("papers", "both"):
            papers = search_arxiv(sub.get("keywords") or question)
            results += [{**p, "type": "paper"} for p in papers]
            time.sleep(3)   # arXiv asks for this gap between requests
        if source in ("web", "both") or not results:
            try:
                results += [{**p, "type": "web"} for p in search_web(question)]
            except Exception as error:
                print("Web search failed:", error)
        if results:
            new = [r for r in rank_papers(question, results) if r["url"] not in found]
            for r in new[:PER_SUB_QUESTION]:
                found[r["url"]] = r
    return list(found.values())

def set_failed(query_id):
    db = connect()
    db.execute("UPDATE queries SET status = 'failed' WHERE id = ?", (query_id,))
    db.commit()
    db.close()

def research(query_id, question, progress=print):
    """Run every agent for a saved question. Returns (answer, status, revisions)."""
    finished = False
    try:
        progress("Planning...")
        plan = make_plan(query_id, question)
        progress(plan)
        if not plan["sub_questions"]:
            return "I couldn't find a research question there. Try rephrasing.", "unclear", 0

        sources = gather(plan, progress)
        if not sources:
            return "No sources were found. Please try again later.", "no_sources", 0
        for kind in ("paper", "web"):
            save_sources(query_id, [s for s in sources if s["type"] == kind], kind)

        progress("Writing and checking...")
        result = check_and_revise(query_id, write_answer(query_id))
        finished = True
        return result
    finally:   # also runs after errors and interruptions
        if not finished:
            set_failed(query_id)

def new_query(question):
    db = connect()
    session_id = db.execute("INSERT INTO sessions DEFAULT VALUES").lastrowid
    query_id = db.execute(
        "INSERT INTO queries (session_id, question_text) VALUES (?, ?)",
        (session_id, question),
    ).lastrowid
    db.commit()
    db.close()
    return query_id