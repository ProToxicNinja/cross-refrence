import os, json, collections
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional, List, Dict
from dotenv import load_dotenv

from .db import get_db
from .models import Translation, Verse, Event
from .diff import compute_diff
from .load_data import init_db, seed_catalog, seed_pd_texts, seed_events
from .providers.registry import registry, configured

load_dotenv()

app = FastAPI(title="VerseVerse API (Mobile-ready)", version="0.4.0")

allowed = os.getenv("ALLOWED_ORIGINS", "*")
origins = [o.strip() for o in allowed.split(",")] if allowed != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()
    with get_db() as db_gen:
        db = next(db_gen)
        seed_catalog(db)
        seed_pd_texts(db)
        seed_events(db)

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/translations")
def translations(db: Session = Depends(get_db)):
    rows = db.query(Translation).all()
    return [{"code": r.code, "name": r.name, "year": r.year, "license": r.license} for r in rows]

@app.get("/providers")
def providers():
    return {"configured": configured()}

def get_or_fetch(db: Session, verse_key: str, translation: str) -> Verse:
    v = db.query(Verse).filter_by(verse_key=verse_key, translation_code=translation).first()
    if v:
        return v
    prov = registry().get(translation)
    if not prov:
        raise HTTPException(status_code=404, detail=f"No provider for {translation} and verse not cached")
    import anyio
    res = anyio.run(prov.fetch, verse_key, translation)
    if not res or not res.text:
        raise HTTPException(status_code=404, detail=f"Provider returned no text: {getattr(res, 'attribution','')}")
    v = Verse(verse_key=verse_key, translation_code=translation, text=res.text)
    db.add(v); db.commit(); db.refresh(v)
    return v

@app.get("/verse/{verse_key}")
def get_verse(verse_key: str, translation: str, db: Session = Depends(get_db)):
    v = get_or_fetch(db, verse_key, translation)
    return {"verse_key": verse_key, "translation": translation, "text": v.text}

@app.get("/diff/{verse_key}")
def diff_verse(verse_key: str, from_: str, to: str, db: Session = Depends(get_db)):
    a = get_or_fetch(db, verse_key, from_)
    b = get_or_fetch(db, verse_key, to)
    d = compute_diff(a.text, b.text)
    return {"verse_key": verse_key, "from": {"code": from_, "text": a.text}, "to": {"code": to, "text": b.text}, "diff": d}

class FetchBody(BaseModel):
    verse_key: str
    translation: str

@app.post("/fetch")
def force_fetch(body: FetchBody, db: Session = Depends(get_db)):
    row = db.query(Verse).filter_by(verse_key=body.verse_key, translation_code=body.translation).first()
    if row:
        db.delete(row); db.commit()
    v = get_or_fetch(db, body.verse_key, body.translation)
    return {"ok": True, "cached": {"verse_key": v.verse_key, "translation": v.translation_code}}

@app.get("/events")
def list_events(db: Session = Depends(get_db)):
    rows = db.query(Event).all()
    return [{
        "verse_key": r.verse_key, "tag": r.tag, "title": r.title,
        "summary": r.summary, "citations": json.loads(r.citations or "[]")
    } for r in rows]

@app.get("/events/{verse_key}")
def events_for_verse(verse_key: str, db: Session = Depends(get_db)):
    rows = db.query(Event).filter_by(verse_key=verse_key).all()
    return [{
        "verse_key": r.verse_key, "tag": r.tag, "title": r.title,
        "summary": r.summary, "citations": json.loads(r.citations or "[]")
    } for r in rows]

@app.get("/timeline/{verse_key}")
def timeline(verse_key: str, baseline: Optional[str] = None, db: Session = Depends(get_db)):
    baseline = baseline or os.getenv("BASELINE_TRANSLATION", "ASV1901")
    trs = db.query(Translation).all()
    out = []
    try:
        get_or_fetch(db, verse_key, baseline)
    except Exception:
        pass
    base_text = db.query(Verse).filter_by(verse_key=verse_key, translation_code=baseline).first()
    for t in trs:
        status = "unavailable"
        v = db.query(Verse).filter_by(verse_key=verse_key, translation_code=t.code).first()
        if v:
            status = "cached"
        elif registry().get(t.code) is not None:
            status = "fetchable"
        item = {"code": t.code, "name": t.name, "year": t.year, "license": t.license, "status": status}
        if v and base_text and t.code != baseline:
            d = compute_diff(base_text.text, v.text)
            item["distance_vs_baseline"] = d["distance"]
        out.append(item)
    out.sort(key=lambda x: (x["year"] or 9999))
    return {"verse_key": verse_key, "baseline": baseline, "timeline": out}

@app.get("/term/first_appearance")
def term_first_appearance(term: str, db: Session = Depends(get_db)):
    term = term.lower().strip()
    rows = db.query(Verse).all()
    seen = {}
    for r in rows:
        if term in (r.text or "").lower():
            seen.setdefault(r.translation_code, set()).add(r.verse_key)
    trs = {t.code: t for t in db.query(Translation).all()}
    out = [{"translation": code, "year": trs.get(code).year if trs.get(code) else None, "count": len(vs)} for code, vs in seen.items()]
    out.sort(key=lambda x: (x["year"] or 9999))
    return {"term": term, "translations": out}

@app.get("/term/heatmap")
def term_heatmap(term: str, db: Session = Depends(get_db)):
    import collections
    term = term.lower().strip()
    counts = collections.Counter()
    rows = db.query(Verse).all()
    for r in rows:
        if term in (r.text or "").lower():
            counts[r.translation_code] += 1
    trs = {t.code: t for t in db.query(Translation).all()}
    data = [{"translation": code, "year": trs.get(code).year if trs.get(code) else None, "count": c} for code, c in counts.items()]
    data.sort(key=lambda x: (x["year"] or 9999))
    return {"term": term, "data": data}
