from fastapi import BackgroundTasks, FastAPI, HTTPException
from pydantic import BaseModel, Field
from db import connect, init_db
from pipeline import research

init_db()
app = FastAPI()

class Question(BaseModel):
    question_text: str = Field(min_length=1, max_length=300)

@app.post("/query")
def create_query(question: Question, tasks: BackgroundTasks):
    db = connect()
    session_id = db.execute("INSERT INTO sessions DEFAULT VALUES").lastrowid
    query_id = db.execute(
        "INSERT INTO queries (session_id, question_text) VALUES (?, ?)",
        (session_id, question.question_text),
    ).lastrowid
    db.commit()
    db.close()
    tasks.add_task(research, query_id, question.question_text)  # runs after replying
    return {"query_id": query_id, "status": "pending"}

@app.get("/query/{query_id}/status")
def get_status(query_id: int):
    db = connect()
    row = db.execute(
        "SELECT q.question_text, q.status, f.answer_text FROM queries q "
        "LEFT JOIN final_answers f ON f.query_id = q.id WHERE q.id = ?",
        (query_id,),
    ).fetchone()
    db.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Query not found")
    return {"query_id": query_id, "question_text": row[0],
            "status": row[1], "answer": row[2]}
@app.get("/sessions")
def list_sessions():
    db = connect()
    rows = db.execute(
        "SELECT s.id, s.created_at, q.id, q.question_text, q.status, f.answer_text "
        "FROM sessions s JOIN queries q ON q.session_id = s.id "
        "LEFT JOIN final_answers f ON f.query_id = q.id "
        "ORDER BY q.id DESC LIMIT 20"
    ).fetchall()
    db.close()
    keys = ("session_id", "created_at", "query_id", "question", "status", "answer")
    return [dict(zip(keys, row)) for row in rows]