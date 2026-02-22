from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3

app = FastAPI()

# Allow web games to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
conn = sqlite3.connect("leaderboard.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    score INTEGER
)
""")
conn.commit()

class Score(BaseModel):
    name: str
    score: int

@app.post("/submit")
def submit_score(score: Score):
    cursor.execute(
        "INSERT INTO scores (name, score) VALUES (?, ?)",
        (score.name[:12], score.score)
    )
    conn.commit()
    return {"status": "ok"}

@app.get("/top")
def get_top():
    cursor.execute(
        "SELECT name, score FROM scores ORDER BY score DESC LIMIT 10"
    )
    rows = cursor.fetchall()
    return [{"name": r[0], "score": r[1]} for r in rows]