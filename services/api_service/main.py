import os
import requests
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv

load_dotenv()
STATS_URL = os.getenv("STATS_URL", "http://stats_service:8001")

app = FastAPI(title="NASA Explorer API")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/asteroids/stats")
def asteroids_stats(start: str = None, end: str = None):
    params = {}
    if start:
        params["start"] = start
    if end:
        params["end"] = end
    r = requests.get(f"{STATS_URL}/asteroids/stats", params=params, timeout=10)
    if r.status_code != 200:
        raise HTTPException(status_code=502, detail="Stats service error")
    return r.json()

@app.get("/apod/today")
def apod_today():
    # можно читать напрямую из БД — для простоты делаем HTTP к data_collector не ставя отдель endpoint.
    # Здесь — пример: получить последнюю запись из БД можно добавить отдель endpoint в stats_service или data service.
    # Пока вернём ссылку на NASA APOD прямо:
    from datetime import date
    nasa_key = os.getenv("NASA_API_KEY", "DEMO_KEY")
    r = requests.get(f"https://api.nasa.gov/planetary/apod?api_key={nasa_key}", timeout=10)
    if r.status_code != 200:
        raise HTTPException(status_code=502, detail="NASA APOD error")
    return r.json()
