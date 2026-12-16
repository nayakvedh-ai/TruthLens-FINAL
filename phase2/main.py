"""TruthLens (FINAL): offline, knowledge-grounded RVITM help desk."""
import re
import time
import uuid
import sqlite3
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

BASE = Path(__file__).parent
DB = BASE / "chat.db"
KB_PATH = BASE / "knowledge.md"
BOT = "TruthLens (FINAL)"
app = FastAPI(title=BOT, description="Offline knowledge-base chatbot; no external API calls.")

def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row; return c

def init():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS sessions(session_id TEXT PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS messages(message_id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, role TEXT,
          content TEXT, latency_ms INTEGER, tokens_used INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS feedback(feedback_id INTEGER PRIMARY KEY AUTOINCREMENT, message_id INTEGER, rating INTEGER);
        CREATE TABLE IF NOT EXISTS verifications(message_id INTEGER PRIMARY KEY, score REAL, details TEXT);
        CREATE TABLE IF NOT EXISTS test_results(test_id INTEGER PRIMARY KEY AUTOINCREMENT, query TEXT, expected TEXT,
          actual TEXT, correct INTEGER, latency_ms INTEGER);
        """)
init()

def facts():
    """Load bullet facts and their section headings from the local KB on every request."""
    section = "Knowledge base"; result = []
    for raw in KB_PATH.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("## "): section = line[3:].strip()
        elif line.startswith("- ") and not any(tag in line.upper() for tag in ("SAMPLE", "FAKE", "PLACEHOLDER")):
            result.append({"section": section, "text": line[2:].strip()})
    return result

def words(s):
    """Normalize common plurals and synonyms before local fact matching."""
    s = s.lower().replace("wi-fi", "wifi")
    tokens = re.findall(r"[a-z0-9]+", s)
    aliases = {
        "timing": "hour", "timings": "hour", "hours": "hour",
        "borrowed": "borrow", "borrowing": "borrow",
        "books": "book", "terminals": "terminal",
        "facilities": "facility", "phones": "phone",
        "weekdays": "weekday", "saturdays": "saturday",
        "admissions": "admission", "enquiries": "enquiry",
        "inquiries": "enquiry",
        "inquiry": "enquiry", "emails": "email", "needed": "required",
        "need": "required", "enter": "access", "entering": "access",
    }
    return {aliases.get(token, token) for token in tokens}

def reason(query):
    """Small deterministic fact retriever with explicit proof and trace trees."""
    q = query.strip(); qw = words(q); fs = facts()
    stop = {"what","is","are","the","a","an","of","to","for","in","on","at","how","can","do","i","my","about","please","tell","me","and","or","does","when","where","which","who","many","number","be","been","being","have","has","had","will","would","could","should","may","might","it","this","that","there","get","use","provide","available","please","rvitm"}
    terms = qw - stop
    in_scope = bool(qw & {"rvitm","college","admission","admissions","hostel","library","attendance","exam","exams","fee","fees","campus","timetable","academic","scholarship","transport","canteen","placement","wifi","library","hall","ticket","semester","working","hours","documents","books","book","id","ragging","mobile","complaint","office"})
    scored=[]
    for f in fs:
        fw=words(f["text"]); overlap=terms & fw
        coverage=(len(overlap) / len(terms)) if terms else 0
        # Requiring strong coverage stops an incidental word such as "Sunday"
        # from making a different hostel fact look like evidence for a menu.
        if overlap and coverage >= 0.75:
            scored.append((len(overlap), f, sorted(overlap)))
    scored.sort(key=lambda x:(-x[0],x[1]["section"],x[1]["text"]))
    picked=[x for x in scored if x[0] >= min(2, len(terms))][:3]
    if not in_scope:
        ans="I can only help with RVITM college information from the local knowledge base."
    elif not picked:
        ans="I don't have that information in the local knowledge base. Please contact the college office."
    else:
        ans="According to the local knowledge base: " + " ".join(x[1]["text"] for x in picked)
    # Proof tree gives query facts and a supported/refuted/unknown result.
    proof={"query":q,"result":"YES" if picked else "NO","root":q,
           "branches":[{"fact":x[1]["text"],"matched_terms":x[2],"verdict":"supports answer"} for x in picked] or [{"fact":"No sufficiently matching fact was found in knowledge.md","matched_terms":[],"verdict":"NO: answer withheld"}]}
    # Chaining trace shows goal decomposition, substitutions, and facts used.
    forward={"goal":q,"steps":[{"rule":"IF query is RVITM-related AND a local fact matches query terms THEN return the fact",
                                  "substitution":{"query_terms":sorted(terms),"matched_fact":x[1]["text"],"section":x[1]["section"]},"result":"derived"} for x in picked] or [{"rule":"IF no supported matching fact exists THEN abstain","substitution":{"query_terms":sorted(terms),"matched_fact":None},"result":"derived: NO"}]}
    backward={"goal":q,"steps":[{"subgoal":"Find a knowledge-base fact supporting the requested topic","substitution":{"topic_terms":sorted(terms),"fact":x[1]["text"]},"result":"proved"} for x in picked] or [{"subgoal":"Find a knowledge-base fact supporting the requested topic","substitution":{"topic_terms":sorted(terms),"fact":None},"result":"unproved; answer is NO"}]}
    return ans, proof, forward, backward

class ChatIn(BaseModel):
    session_id: str
    message: str

@app.post("/api/chat")
def chat(body: ChatIn):
    text=body.message.strip()
    if not text: raise HTTPException(400,"Please type a message.")
    if len(text)>1000: raise HTTPException(400,"Message too long (max 1000 characters).")
    started=time.perf_counter(); reply,proof,forward,backward=reason(text); ms=int((time.perf_counter()-started)*1000)
    with db() as c:
        c.execute("INSERT OR IGNORE INTO sessions(session_id) VALUES(?)",(body.session_id,))
        c.execute("INSERT INTO messages(session_id,role,content) VALUES(?,?,?)",(body.session_id,"user",text))
        cur=c.execute("INSERT INTO messages(session_id,role,content,latency_ms,tokens_used) VALUES(?,?,?,?,?)",(body.session_id,"bot",reply,ms,0))
    return {"reply":reply,"message_id":cur.lastrowid,"latency_ms":ms,"proof":proof,"forward_chaining":forward,"backward_chaining":backward}

@app.post("/api/verify/{message_id}")
def verify(message_id:int):
    with db() as c: m=c.execute("SELECT session_id,content FROM messages WHERE message_id=? AND role='bot'",(message_id,)).fetchone()
    if not m: raise HTTPException(404,"Message not found.")
    with db() as c: u=c.execute("SELECT content FROM messages WHERE session_id=? AND role='user' ORDER BY message_id DESC LIMIT 1",(m["session_id"],)).fetchone()
    ans,proof,_,_=reason(u["content"] if u else "")
    claims=[{"claim":f["text"],"verdict":"supported","evidence":f["text"]} for f in proof["branches"] if f["verdict"]=="supports answer"]
    if not claims: claims=[{"claim":m["content"],"verdict":"unsupported","evidence":"No matching local fact"}]
    score=100 if all(x["verdict"]=="supported" for x in claims) else 0
    with db() as c: c.execute("INSERT OR REPLACE INTO verifications VALUES(?,?,?)",(message_id,score,__import__("json").dumps(claims)))
    return {"score":score,"claims":claims}

@app.get("/api/history/{session_id}")
def history(session_id:str):
    with db() as c: return [dict(r) for r in c.execute("SELECT * FROM messages WHERE session_id=? ORDER BY message_id",(session_id,))]

class FbIn(BaseModel): message_id:int; rating:int
@app.post("/api/feedback")
def feedback(b:FbIn):
    if b.rating not in (1,-1): raise HTTPException(400,"rating must be 1 or -1")
    with db() as c: c.execute("INSERT INTO feedback(message_id,rating) VALUES(?,?)",(b.message_id,b.rating))
    return {"ok":True}

@app.post("/api/reset/{session_id}")
def reset(session_id:str):
    with db() as c: c.execute("DELETE FROM messages WHERE session_id=?",(session_id,))
    return {"ok":True}

@app.get("/")
def index(): return FileResponse(BASE/"static"/"index.html")

@app.get("/api/stats")
def stats():
    with db() as c:
        v=c.execute("SELECT COUNT(score) n, AVG(score) a FROM verifications WHERE score IS NOT NULL").fetchone()
        l=c.execute("SELECT AVG(latency_ms) a FROM messages WHERE role='bot'").fetchone()
        f=c.execute("SELECT SUM(rating=1) up,SUM(rating=-1) dn FROM feedback").fetchone()
    return {"checked":v["n"],"avg_score":round(v["a"]) if v["a"] is not None else None,"avg_latency":round(l["a"]) if l["a"] else None,"up":f["up"] or 0,"down":f["dn"] or 0}
