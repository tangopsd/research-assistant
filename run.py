from db import connect
from planner import make_plan
from search import search_arxiv
from websearch import search_web
from rank import rank_papers
from save import save_sources
from answer import write_answer
from revise import check_and_revise

question = input("Research question: ")

db = connect()
session_id = db.execute("INSERT INTO sessions DEFAULT VALUES").lastrowid
query_id = db.execute(
    "INSERT INTO queries (session_id, question_text) VALUES (?, ?)",
    (session_id, question),
).lastrowid
db.commit()
db.close()

plan = make_plan(query_id, question)
print("Plan:", plan)
papers = search_arxiv(plan.get("keywords", question)) if plan.get("papers") else []
pages = search_web(question) if plan.get("web") or not papers else []
if not papers and not pages:
    raise SystemExit("No sources found.")

if papers:
    save_sources(query_id, rank_papers(question, papers), "paper")
if pages:
    save_sources(query_id, rank_papers(question, pages), "web")

draft = write_answer(query_id)
answer, status, revisions = check_and_revise(query_id, draft)
print(answer)
print(f"\nStatus: {status}, revisions: {revisions}")

db = connect()
print("\nSources:")
for i, (kind, url) in enumerate(db.execute(
    "SELECT type, url FROM sources WHERE query_id = ? "
    "ORDER BY relevance_score DESC", (query_id,)), 1):
    print(f"[{i}] ({kind}) {url}")
db.close()