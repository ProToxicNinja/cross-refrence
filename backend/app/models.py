from sqlalchemy import Column, Integer, String, Text, UniqueConstraint
from .db import Base

class Translation(Base):
    __tablename__ = "translations"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True)
    name = Column(String)
    year = Column(Integer)
    license = Column(String)
    notes = Column(Text)

class Verse(Base):
    __tablename__ = "verses"
    id = Column(Integer, primary_key=True, index=True)
    verse_key = Column(String, index=True)
    translation_code = Column(String, index=True)
    text = Column(Text)
    __table_args__ = (UniqueConstraint('verse_key', 'translation_code', name='uix_verse_translation'),)

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    verse_key = Column(String, index=True)
    tag = Column(String)
    title = Column(String)
    summary = Column(Text)
    citations = Column(Text)
