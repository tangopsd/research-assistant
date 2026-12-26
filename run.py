from db import connect, init_db
from pipeline import new_query, research

init_db()
question = input("Research question: ")
query_id = new_query(question)
answer, status, revisions = research(query_id, question)
print(answer)
print(f"\nStatus: {status}, revisions: {revisions}")

db = connect()
print("\nSources:")
for i, (kind, url) in enumerate(db.execute(
    "SELECT type, url FROM sources WHERE query_id = ? "
    "ORDER BY relevance_score DESC", (query_id,)), 1):
    print(f"[{i}] ({kind}) {url}")
db.close()