import os
from fastapi import FastAPI, Query
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, Date, Float
from pydantic import BaseModel
from dotenv import load_dotenv
from datetime import date, datetime

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./nasa_explorer.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
Session = sessionmaker(bind=engine)
Base = declarative_base()


class Asteroid(Base):
    __tablename__ = "asteroid"
    id = Column(Integer, primary_key=True)
    neo_id = Column(String)
    name = Column(String)
    close_approach_date = Column(Date)
    miss_distance_km = Column(Float)
    relative_velocity_km_s = Column(Float)
    estimated_diameter_min = Column(Float)
    estimated_diameter_max = Column(Float)

app = FastAPI(title="NASA Stats Service")

class AsteroidStats(
    BaseModel):
    count: int
    min_miss_km: float | None
    max_miss_km: float | None
    avg_miss_km: float | None


@app.get("/asteroids/stats", response_model=AsteroidStats)
def asteroid_stats(start: date = Query(None), end: date = Query(None)):
    session = Session()
    try:
        q = session.query(Asteroid)
        if start:
            q = q.filter(Asteroid.close_approach_date >= start)
        if end:
            q = q.filter(Asteroid.close_approach_date <= end)
        count = q.count()
        min_miss = q.with_entities(func.min(Asteroid.miss_distance_km)).scalar()
        max_miss = q.with_entities(func.max(Asteroid.miss_distance_km)).scalar()
        avg_miss = q.with_entities(func.avg(Asteroid.miss_distance_km)).scalar()
        return AsteroidStats(count=count, min_miss_km=min_miss, max_miss_km=max_miss, avg_miss_km=avg_miss)
    finally:
        session.close()


@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat()}
