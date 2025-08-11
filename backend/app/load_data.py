import json
from sqlalchemy.orm import Session
from .models import Translation, Verse, Event
from .db import Base, engine

CATALOG = [
    dict(code="KJV1769", name="King James Version (1769)", year=1769, license="Public Domain", notes="Oxford standard text."),
    dict(code="ASV1901", name="American Standard Version (1901)", year=1901, license="Public Domain", notes="American revision of KJV."),
    dict(code="DRA1899", name="Douay-Rheims (Challoner 1899)", year=1899, license="Public Domain", notes="Catholic PD English Bible."),
    dict(code="WEB", name="World English Bible", year=2016, license="Public Domain", notes="Modern PD translation."),
    dict(code="NIV2011", name="New International Version (2011)", year=2011, license="Licensed (API)", notes="Zondervan/Biblica."),
    dict(code="ESV2016", name="English Standard Version (2016)", year=2016, license="Licensed (API)", notes="Crossway API."),
    dict(code="NRSVUE2021", name="NRSV Updated Edition (2021)", year=2021, license="Licensed (API)", notes="Friendship Press."),
    dict(code="NET2e", name="NET Bible (2nd ed.)", year=2019, license="Licensed (API)", notes="NET Bible API."),
    dict(code="NASB2020", name="New American Standard Bible (2020)", year=2020, license="Licensed (API)", notes="Lockman Foundation."),
]

SEED_VERSES = {
    ("LEV.18.22", "KJV1769"): "Thou shalt not lie with mankind, as with womankind: it is abomination.",
    ("LEV.18.22", "ASV1901"): "Thou shalt not lie with mankind, as with womankind: it is abomination.",
    ("1CO.6.9",  "KJV1769"): "Know ye not that the unrighteous shall not inherit the kingdom of God? Be not deceived: neither fornicators, nor idolaters, nor adulterers, nor effeminate, nor abusers of themselves with mankind,",
    ("1CO.6.9",  "ASV1901"): "Or know ye not that the unrighteous shall not inherit the kingdom of God? Be not deceived: neither fornicators, nor idolaters, nor adulterers, nor effeminate, nor abusers of themselves with men,",
    ("ISA.7.14", "KJV1769"): "Therefore the Lord himself shall give you a sign; Behold, a virgin shall conceive, and bear a son, and shall call his name Immanuel.",
    ("ISA.7.14", "ASV1901"): "Therefore the Lord himself will give you a sign: behold, a virgin shall conceive, and bear a son, and shall call his name Immanuel.",
}

EVENTS = [
    dict(verse_key="ROM.16.7", tag="gender-language", title="Junia the Apostle",
         summary="Shift from 'well known to the apostles' to 'prominent among the apostles'.",
         citations=json.dumps(["Epp, Junia: The First Woman Apostle"])),
    dict(verse_key="ISA.7.14", tag="translation-choice", title="Virgin vs Young Woman",
         summary="Hebrew 'almah': 'virgin' (KJV/ASV) vs 'young woman' (modern).",
         citations=json.dumps(["HALOT on almah"])),
    dict(verse_key="1JN.5.7", tag="manuscript-variant", title="Comma Johanneum",
         summary="Trinitarian clause in late MSS appears in KJV; omitted in critical editions.",
         citations=json.dumps(["Metzger, Textual Commentary"])),
    dict(verse_key="MRK.16.9", tag="manuscript-variant", title="Longer Ending of Mark",
         summary="Mark 16:9–20 absent in earliest MSS; included with notes.",
         citations=json.dumps(["Metzger"])),
    dict(verse_key="LEV.18.22", tag="ethics-term", title="Mankind 'as with womankind'",
         summary="Later translations introduce modern terms in 20th century.",
         citations=json.dumps(["RSV history"])),
    dict(verse_key="1CO.6.9", tag="lexeme-interpretation", title="Arsenokoitai & Malakoi",
         summary="Range from 'abusers of themselves with mankind' to 'men who practice homosexuality'.",
         citations=json.dumps(["BDAG entries"])),
]

def init_db():
    Base.metadata.create_all(bind=engine)

def seed_catalog(db: Session):
    for t in CATALOG:
        if not db.query(Translation).filter_by(code=t['code']).first():
            db.add(Translation(**t))
    db.commit()

def seed_pd_texts(db: Session):
    for (vkey, tcode), text in SEED_VERSES.items():
        if not db.query(Verse).filter_by(verse_key=vkey, translation_code=tcode).first():
            db.add(Verse(verse_key=vkey, translation_code=tcode, text=text))
    db.commit()

def seed_events(db: Session):
    for e in EVENTS:
        exists = db.query(Event).filter_by(verse_key=e['verse_key'], title=e['title']).first()
        if not exists:
            db.add(Event(**e))
    db.commit()
