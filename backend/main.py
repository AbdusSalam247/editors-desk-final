
"""
Hostinger Ready Backend - Supabase Auth + LemonSqueezy
Deploy backend on Render.com (free), frontend on Hostinger
"""
import os, json
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from groq import Groq
try:
    from ddgs import DDGS
    SEARCH_AVAILABLE = True
except ImportError:
    SEARCH_AVAILABLE = False

app = FastAPI(title="Editor's Desk - Hostinger Edition")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple file-based user store (will be replaced by Supabase in production, but works for Hostinger)
USERS_FILE = "users.json"
def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    except:
        return {}
def save_users(u):
    with open(USERS_FILE, "w") as f:
        json.dump(u, f, indent=2)

SEARCH_QUERY_TEMPLATES = {
    "Product Review": "{topic} review price specs 2026",
    "Movie Review": "{topic} movie release date cast where to watch",
    "Where to Watch (Live Event)": "{topic} match date time schedule broadcast",
}
def search_recent_info(article_type, topic, max_results=5):
    if not SEARCH_AVAILABLE:
        return None
    query = SEARCH_QUERY_TEMPLATES.get(article_type, "{topic}").format(topic=topic)
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        if not results:
            return None
        lines = []
        for r in results:
            title = r.get("title", "").strip()
            body = r.get("body", "").strip()
            href = r.get("href", "").strip()
            if title or body:
                lines.append(f"- {title}: {body} (source: {href})")
        return "\n".join(lines) if lines else None
    except:
        return None

TYPE_INSTRUCTIONS = {
    "Product Review": "You are an experienced SEO content writer and product review specialist. Structure: Introduction, product overview & key features, pros and cons (bullets), in-depth performance, price & value, comparison, who is it for, FAQ (3-5), conclusion with buying recommendation.",
    "Movie Review": "You are an experienced film critic. Follow E-E-A-T. Structure: Intro, movie info table, spoiler-free plot, direction & performances, strengths/weaknesses, rating /10, who would enjoy, Where to Watch Legally table (legit only), FAQ, conclusion. Never mention piracy.",
    "Where to Watch (Live Event)": "You are a sports journalist. Structure: Event preview, recent form, key players, head-to-head, broadcast options table by country (official only), prediction, FAQ. Never mention illegal streaming."
}
GENERAL_RULES = "Use Current web context for dates/prices. Write in English, natural human voice. Vary paragraph length. Avoid AI filler. Add one opinionated aside."

class GenerateRequest(BaseModel):
    article_type: str
    topic: str
    keyword: str = ""
    audience: str = ""
    word_count: str = "1200-1800"
    use_search: bool = True
    groq_api_key: str
    user_email: str

def build_prompt(article_type, topic, keyword, audience, word_count, search_context):
    type_instr = TYPE_INSTRUCTIONS.get(article_type, TYPE_INSTRUCTIONS["Product Review"])
    context_block = f"\nCurrent web context:\n{search_context}\n" if search_context else "\nNo web context\n"
    return f"{type_instr}\n\n{GENERAL_RULES}\n{context_block}\nTopic: {topic}\nKeyword: {keyword or topic}\nAudience: {audience or 'general'}\nLength: {word_count} words\nType: {article_type}\n\nWrite full article in Markdown."

@app.post("/api/generate")
def generate(req: GenerateRequest):
    if not req.topic.strip():
        raise HTTPException(400, "Topic required")
    if not req.groq_api_key.startswith("gsk_"):
        raise HTTPException(400, "Invalid Groq API Key - get free from console.groq.com/keys")
    if not req.user_email:
        raise HTTPException(401, "Login required")
    users = load_users()
    # For Hostinger launch: if you want to enforce payment, check paid flag
    # if not users.get(req.user_email, {}).get("paid"):
    #     raise HTTPException(402, "Please purchase Lifetime $29")

    search_context = search_recent_info(req.article_type, req.topic) if req.use_search else None
    try:
        client = Groq(api_key=req.groq_api_key)
        prompt = build_prompt(req.article_type, req.topic, req.keyword, req.audience, req.word_count, search_context)
        comp = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role":"user","content":prompt}], temperature=0.7, max_tokens=8000)
        article = comp.choices[0].message.content
        return {"article": article, "word_count": len(article.split()), "search_used": bool(search_context)}
    except Exception as e:
        raise HTTPException(500, str(e))

@app.post("/api/auth/login")
def login(data: dict):
    email = data.get("email","").lower().strip()
    name = data.get("name","")
    if "@" not in email:
        raise HTTPException(400, "Valid email required")
    users = load_users()
    if email not in users:
        users[email] = {"email": email, "name": name, "paid": True, "created": "now"}  # Set paid=True for testing, change to False when LemonSqueezy added
        save_users(users)
    return {"email": email, "paid": users[email].get("paid", False)}

@app.get("/api/health")
def health():
    return {"status":"ok","search":SEARCH_AVAILABLE}

# For local testing
# app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
