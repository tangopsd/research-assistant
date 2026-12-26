from fastapi import FastAPI
from pydantic import BaseModel
from db import connect, init_db
from fastapi import FastAPI, HTTPException
init_db()
app = FastAPI()

class Question(BaseModel):   # what the request must contain
    question_text: str

@app.post("/query")          # runs on POST /query
def create_query(question: Question):
    db = connect()
    session_id = db.execute("INSERT INTO sessions DEFAULT VALUES").lastrowid
    query_id = db.execute(
        "INSERT INTO queries (session_id, question_text) VALUES (?, ?)",
        (session_id, question.question_text),
    ).lastrowid
    db.commit()
    db.close()
    return {"query_id": query_id, "status": "pending"}

@app.get("/query/{query_id}/status")
def get_status(query_id: int):
    db = connect()
    row = db.execute(
        "SELECT question_text, status FROM queries WHERE id = ?",
        (query_id,),   # the comma makes this a tuple
    ).fetchone()
    db.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Query not found")
    return {"query_id": query_id, "question_text": row[0], "status": row[1]}    