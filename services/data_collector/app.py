import os
import requests
from datetime import datetime, timedelta
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, Date, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from apscheduler.schedulers.blocking import BlockingScheduler
from dotenv import load_dotenv

load_dotenv()
NASA_KEY = os.getenv("NASA_API_KEY", "DEMO_KEY")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./nasa_explorer.db")

Base = declarative_base()

class APOD(Base):
    __tablename__ = "apod"
    id = Column(Integer, primary_key=True)
    date = Column(Date, unique=True, nullable=False)
    title = Column(String, nullable=False)
    explanation = Column(Text)
    url = Column(String)
    hdurl = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class Asteroid(Base):
    __tablename__ = "asteroid"
    id = Column(Integer, primary_key=True)
    neo_id = Column(String, index=True)
    name = Column(String)
    close_approach_date = Column(Date)
    miss_distance_km = Column(Float)
    relative_velocity_km_s = Column(Float)
    estimated_diameter_min = Column(Float)
    estimated_diameter_max = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

# Для SQLite используем параметр connect_args
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
Session = sessionmaker(bind=engine)
Base.metadata.create_all(engine)

def fetch_apod():
    url = f"https://api.nasa.gov/planetary/apod?api_key={NASA_KEY}"
    r = requests.get(url)
    data = r.json()
    session = Session()
    try:
        date = datetime.strptime(data["date"], "%Y-%m-%d").date()
        exists = session.query(APOD).filter_by(date=date).first()
        if exists:
            print("APOD already exists for", date)
            return
        ap = APOD(
            date=date,
            title=data.get("title"),
            explanation=data.get("explanation"),
            url=data.get("url"),
            hdurl=data.get("hdurl")
        )
        session.add(ap)
        session.commit()
        print("Saved APOD", date)
    except Exception as e:
        print("APOD error", e)
        session.rollback()
    finally:
        session.close()

def fetch_neo():
    today = datetime.utcnow().date()
    start = today - timedelta(days=7)
    url = f"https://api.nasa.gov/neo/rest/v1/feed?start_date={start}&end_date={today}&api_key={NASA_KEY}"
    r = requests.get(url)
    data = r.json()
    session = Session()
    try:
        near_earth_objects = data.get("near_earth_objects", {})
        for day, neos in near_earth_objects.items():
            for n in neos:
                neo_id = n.get("id")
                name = n.get("name")
                est = n.get("estimated_diameter", {}).get("meters", {})
                diam_min = est.get("estimated_diameter_min")
                diam_max = est.get("estimated_diameter_max")
                for approach in n.get("close_approach_data", []):
                    date_str = approach.get("close_approach_date")
                    miss_km = float(approach.get("miss_distance", {}).get("kilometers", 0))
                    rel_vel = float(approach.get("relative_velocity", {}).get("kilometers_per_second", 0))
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
                    exists = session.query(Asteroid).filter_by(neo_id=neo_id, close_approach_date=date_obj).first()
                    if exists:
                        continue
                    a = Asteroid(
                        neo_id=neo_id,
                        name=name,
                        close_approach_date=date_obj,
                        miss_distance_km=miss_km,
                        relative_velocity_km_s=rel_vel,
                        estimated_diameter_min=diam_min,
                        estimated_diameter_max=diam_max
                    )
                    session.add(a)
        session.commit()
        print("Saved NEOs")
    except Exception as e:
        print("NEO error", e)
        session.rollback()
    finally:
        session.close()


if __name__ == "__main__":
    scheduler = BlockingScheduler()
    scheduler.add_job(fetch_apod, 'interval', hours=24, next_run_time=datetime.utcnow())
    scheduler.add_job(fetch_neo, 'interval', hours=24, next_run_time=datetime.utcnow())
    print("Data collector started")
    fetch_apod()
    fetch_neo()
    scheduler.start()
