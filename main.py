import os
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from database import db, create_document, get_documents

# Import schemas for validation
from schemas import User, Category, Course, LiveSession, Thread, Reply, Certificate

app = FastAPI(title="OMA Backend", version="0.1.0")

# CORS (allow all for dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# Helpers
# -----------------------------

def coll_name(model_cls: BaseModel) -> str:
    return model_cls.__name__.lower()


def ensure_db():
    if db is None:
        raise HTTPException(status_code=500, detail="Database not available. Configure DATABASE_URL and DATABASE_NAME.")


# -----------------------------
# System & Utilities
# -----------------------------
@app.get("/")
def root():
    return {"message": "OMA Backend is running"}


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "backend", "time": datetime.utcnow().isoformat()}


@app.get("/schema")
def get_schema_file():
    """Expose schemas.py content for tooling/viewers"""
    try:
        with open("schemas.py", "r", encoding="utf-8") as f:
            content = f.read()
        return {"schemas_py": content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unable to read schemas.py: {e}")


@app.get("/test")
def test_database():
    """Test endpoint to check DB connectivity and env"""
    response = {
        "backend": "✅ Running",
        "database": "❌ Not Available",
        "database_url": "❌ Not Set",
        "database_name": "❌ Not Set",
        "connection_status": "Not Connected",
        "collections": [],
    }

    try:
        if db is not None:
            response["database"] = "✅ Available"
            response["database_url"] = "✅ Set" if os.getenv("DATABASE_URL") else "❌ Not Set"
            response["database_name"] = os.getenv("DATABASE_NAME") or "❌ Not Set"
            try:
                cols = db.list_collection_names()
                response["collections"] = cols[:20]
                response["database"] = "✅ Connected & Working"
                response["connection_status"] = "Connected"
            except Exception as e:
                response["database"] = f"⚠️ Connected but Error: {str(e)[:80]}"
        else:
            response["database"] = "⚠️ Available but not initialized"
    except Exception as e:
        response["database"] = f"❌ Error: {str(e)[:80]}"

    return response


# -----------------------------
# Demo Data Seeder
# -----------------------------
@app.post("/api/seed")
def seed_demo():
    """Seed demo data for categories, live sessions, and community threads"""
    ensure_db()

    # Seed Categories
    categories = [
        {
            "title": "AI for Videos",
            "slug": "ai-for-videos",
            "description": "Create and edit videos with AI tools",
            "color": "#f59e0b",
            "icon": "Video"
        },
        {
            "title": "AI for Design",
            "slug": "ai-for-design",
            "description": "Generate visuals, branding, and UI",
            "color": "#d97706",
            "icon": "Palette"
        },
        {
            "title": "AI for Developers",
            "slug": "ai-for-developers",
            "description": "Code generation, agents, and tooling",
            "color": "#a16207",
            "icon": "Code"
        },
        {
            "title": "AI for Writing & Marketing",
            "slug": "ai-for-writing-marketing",
            "description": "Content, copy, SEO, and growth",
            "color": "#78350f",
            "icon": "Pen"
        },
        {
            "title": "AI for Automations",
            "slug": "ai-for-automations",
            "description": "Workflows with Zapier/Make and LLMs",
            "color": "#92400e",
            "icon": "Zap"
        },
        {
            "title": "Marketing & Monetization",
            "slug": "marketing-monetization",
            "description": "Launch, sell, and scale",
            "color": "#b45309",
            "icon": "DollarSign"
        },
    ]

    existing = set(name for name in db.list_collection_names())
    cat_coll = coll_name(Category)

    # Insert categories if empty
    if cat_coll not in existing or db[cat_coll].count_documents({}) == 0:
        for c in categories:
            create_document(cat_coll, c)

    # Seed 3 live sessions
    ls_coll = coll_name(LiveSession)
    if ls_coll not in existing or db[ls_coll].count_documents({}) == 0:
        now = datetime.utcnow()
        demo_sessions = [
            {
                "title": "Getting Started with AI Video Automation",
                "description": "Intro to tools and publishing workflow",
                "start_time": now + timedelta(days=1),
                "end_time": now + timedelta(days=1, hours=2),
                "host_name": "OMA Instructor",
                "category_slug": "ai-for-videos",
                "meeting_url": None,
                "recording_url": None,
                "tags": ["video", "automation"]
            },
            {
                "title": "Build Your First AI Agent",
                "description": "Hands-on with agents, prompts, and evals",
                "start_time": now + timedelta(days=2),
                "end_time": now + timedelta(days=2, hours=2),
                "host_name": "OMA Instructor",
                "category_slug": "ai-for-developers",
                "meeting_url": None,
                "recording_url": None,
                "tags": ["agents", "dev"]
            },
            {
                "title": "Monetize with AI Content",
                "description": "Writing systems, funnels, and offers",
                "start_time": now + timedelta(days=3),
                "end_time": now + timedelta(days=3, hours=2),
                "host_name": "OMA Instructor",
                "category_slug": "ai-for-writing-marketing",
                "meeting_url": None,
                "recording_url": None,
                "tags": ["marketing", "content"]
            },
        ]
        for s in demo_sessions:
            # Convert datetime to native for Mongo
            s["start_time"] = s["start_time"]
            s["end_time"] = s["end_time"]
            create_document(ls_coll, s)

    # Seed community threads
    th_coll = coll_name(Thread)
    if th_coll not in existing or db[th_coll].count_documents({}) == 0:
        for c in categories:
            create_document(th_coll, {
                "title": f"Best tools for {c['title']}?",
                "content": "Share your stack and wins!",
                "category_slug": c["slug"],
                "author_name": "Community Member",
                "author_id": None,
                "tags": ["getting-started"],
                "upvotes": 3
            })

    return {"status": "ok", "seeded": True}


# -----------------------------
# Public API Endpoints
# -----------------------------
@app.get("/api/categories")
def api_categories():
    ensure_db()
    items = get_documents(coll_name(Category))
    # Convert ObjectId and datetimes to strings
    def norm(doc):
        doc["_id"] = str(doc.get("_id"))
        for k, v in list(doc.items()):
            if isinstance(v, datetime):
                doc[k] = v.isoformat()
        return doc
    return [norm(i) for i in items]


@app.get("/api/live-sessions")
def api_live_sessions(limit: Optional[int] = Query(None, ge=1, le=100)):
    ensure_db()
    items = get_documents(coll_name(LiveSession), {}, limit)
    def norm(doc):
        doc["_id"] = str(doc.get("_id"))
        for k, v in list(doc.items()):
            if isinstance(v, datetime):
                doc[k] = v.isoformat()
        return doc
    return [norm(i) for i in items]


@app.get("/api/threads")
def api_threads(category_slug: Optional[str] = None, limit: Optional[int] = Query(None, ge=1, le=100)):
    ensure_db()
    filt = {"category_slug": category_slug} if category_slug else {}
    items = get_documents(coll_name(Thread), filt, limit)
    def norm(doc):
        doc["_id"] = str(doc.get("_id"))
        for k, v in list(doc.items()):
            if isinstance(v, datetime):
                doc[k] = v.isoformat()
        return doc
    return [norm(i) for i in items]


# -----------------------------
# Create endpoints (minimal for demo)
# -----------------------------
@app.post("/api/categories")
def create_category(payload: Category):
    ensure_db()
    inserted_id = create_document(coll_name(Category), payload)
    return {"id": inserted_id}


@app.post("/api/live-sessions")
def create_live_session(payload: LiveSession):
    ensure_db()
    inserted_id = create_document(coll_name(LiveSession), payload)
    return {"id": inserted_id}


@app.post("/api/threads")
def create_thread(payload: Thread):
    ensure_db()
    inserted_id = create_document(coll_name(Thread), payload)
    return {"id": inserted_id}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
