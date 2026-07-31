import json
import os
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select

from . import flights
from .database import get_session, init_db
from .models import ScheduleDay, ScheduleDayIn
from .seed import seed_if_empty

API_KEY = os.environ.get("SCHEDULE_API_KEY")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_if_empty()
    yield


app = FastAPI(title="adambrookins.com API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://adambrookins.com", "https://www.adambrookins.com"],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)


def require_api_key(x_api_key: Optional[str] = Header(default=None)) -> None:
    if not API_KEY:
        raise HTTPException(status_code=503, detail="Server missing SCHEDULE_API_KEY")
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


def to_public(day: ScheduleDay) -> dict:
    out = {"d": day.date, "act": day.act, "type": day.type}
    if day.dep:
        out["dep"] = day.dep
    if day.back:
        out["back"] = day.back
    if day.walk:
        out["walk"] = True
    if day.onsite:
        out["onsite"] = True
    if day.note:
        out["note"] = day.note
    if day.grades_json:
        out["grades"] = json.loads(day.grades_json)
    return out


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/schedule")
def list_schedule(session: Session = Depends(get_session)):
    days = session.exec(select(ScheduleDay).order_by(ScheduleDay.date)).all()
    return [to_public(d) for d in days]


@app.post("/api/schedule", dependencies=[Depends(require_api_key)])
def create_day(payload: ScheduleDayIn, session: Session = Depends(get_session)):
    existing = session.get(ScheduleDay, payload.date)
    if existing:
        raise HTTPException(status_code=409, detail="Day already exists")
    day = ScheduleDay(
        date=payload.date,
        act=payload.act,
        type=payload.type,
        dep=payload.dep,
        back=payload.back,
        walk=payload.walk,
        onsite=payload.onsite,
        note=payload.note,
        grades_json=json.dumps(payload.grades) if payload.grades else None,
    )
    session.add(day)
    session.commit()
    session.refresh(day)
    return to_public(day)


@app.put("/api/schedule/{date}", dependencies=[Depends(require_api_key)])
def update_day(date: str, payload: ScheduleDayIn, session: Session = Depends(get_session)):
    day = session.get(ScheduleDay, date)
    if not day:
        raise HTTPException(status_code=404, detail="Day not found")
    day.act = payload.act
    day.type = payload.type
    day.dep = payload.dep
    day.back = payload.back
    day.walk = payload.walk
    day.onsite = payload.onsite
    day.note = payload.note
    day.grades_json = json.dumps(payload.grades) if payload.grades else None
    session.add(day)
    session.commit()
    session.refresh(day)
    return to_public(day)


@app.delete("/api/schedule/{date}", dependencies=[Depends(require_api_key)])
def delete_day(date: str, session: Session = Depends(get_session)):
    day = session.get(ScheduleDay, date)
    if not day:
        raise HTTPException(status_code=404, detail="Day not found")
    session.delete(day)
    session.commit()
    return {"deleted": date}


@app.get("/api/flights")
async def list_flights():
    try:
        return await flights.get_nearby_aircraft()
    except flights.ConfigError:
        raise HTTPException(status_code=503, detail="Server missing HOME_LAT/HOME_LON")
    except flights.UpstreamError:
        raise HTTPException(status_code=502, detail="Flight data temporarily unavailable")
