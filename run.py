from db import connect
from search import search_arxiv
from rank import rank_papers
from save import save_papers
from answer import write_answer
from planner import get_keywords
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

keywords = get_keywords(query_id, question)
print("Searching arXiv for:", keywords)
papers = search_arxiv(keywords)

if not papers:
    raise SystemExit("No papers found. Try fewer keywords.")

save_papers(query_id, rank_papers(question, papers))
draft = write_answer(query_id)
answer, status, revisions = check_and_revise(query_id, draft)
print(answer)
print(f"\nStatus: {status}, revisions: {revisions}")