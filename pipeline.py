from db import connect
from planner import make_plan
from search import search_arxiv
from websearch import search_web
from rank import rank_papers
from save import save_sources
from answer import write_answer
from revise import check_and_revise

def mark_failed(query_id):
    db = connect()
    db.execute("UPDATE queries SET status = 'failed' WHERE id = ?", (query_id,))
    db.commit()
    db.close()

def research(query_id, question):
    """Run every agent for a question that is already saved."""
    try:
        plan = make_plan(query_id, question)
        wants_papers, wants_web = plan.get("papers"), plan.get("web")
        if not wants_papers and not wants_web:
            return mark_failed(query_id)   # not a research question

        papers = search_arxiv(plan.get("keywords", question)) if wants_papers else []
        pages = search_web(question) if wants_web or not papers else []
        if not papers and not pages:
            return mark_failed(query_id)
        if papers:
            save_sources(query_id, rank_papers(question, papers), "paper")
        if pages:
            save_sources(query_id, rank_papers(question, pages), "web")

        check_and_revise(query_id, write_answer(query_id))   # sets the status
    except (Exception, SystemExit) as error:
        print("Pipeline failed:", error)
        mark_failed(query_id)
