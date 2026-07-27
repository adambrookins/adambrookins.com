"""Seed data migrated from the DAYS array formerly hardcoded in kids.html."""

from sqlmodel import Session, select

from .database import engine
from .models import ScheduleDay

SEED_DAYS = [
    {"d": "2026-06-08", "act": "Golf Camp", "type": "golf", "dep": "8:45", "back": "2:45"},
    {"d": "2026-06-09", "act": "Golf Camp", "type": "golf", "dep": "8:45", "back": "2:45"},
    {"d": "2026-06-10", "act": "Golf Camp", "type": "golf", "dep": "8:45", "back": "2:45"},
    {"d": "2026-06-11", "act": "Golf Camp", "type": "golf", "dep": "8:45", "back": "2:45"},
    {"d": "2026-06-12", "act": "St. Louis Park Pool — First Day at GS!", "type": "water", "dep": "12:15", "back": "3:30"},

    {"d": "2026-06-15", "act": "Elm Creek", "type": "trip", "dep": "12:00", "back": "3:30"},
    {"d": "2026-06-16", "act": "Sidekick Theatre: Robin Hood", "type": "trip", "dep": "11:00", "back": "2:30"},
    {"d": "2026-06-17", "act": "Capture the Flag", "type": "fun"},
    {"d": "2026-06-18", "act": "Minnesota Zoo", "type": "trip", "dep": "10:20", "back": "3:45"},
    {"d": "2026-06-19", "act": "Crystal Cove", "type": "water", "dep": "12:00", "back": "4:00"},

    {"d": "2026-06-22", "act": "Central Park, Maple Grove", "type": "trip", "dep": "12:00", "back": "3:30"},
    {"d": "2026-06-23", "act": "Choice Day!", "type": "choice"},
    {"d": "2026-06-24", "act": "Obstacle Course", "type": "fun"},
    {"d": "2026-06-25", "act": "Lava Island", "type": "trip", "dep": "12:30", "back": "3:30"},
    {"d": "2026-06-26", "act": "GV Water Day · Scheid Park", "type": "water", "dep": "12:15", "back": "3:00"},

    {"d": "2026-06-29", "act": "Hyland Park", "type": "trip", "dep": "12:10", "back": "3:30"},
    {"d": "2026-06-30", "act": "Minute To Win It!", "type": "fun"},
    {"d": "2026-07-01", "act": "Walk to Lions Park", "type": "fun", "walk": True, "dep": "1:00", "back": "3:00"},
    {"d": "2026-07-02", "act": "Edina Aquatic Center", "type": "water", "dep": "12:30", "back": "3:45"},
    {"d": "2026-07-03", "act": "Closed — Fourth of July", "type": "closed"},

    {"d": "2026-07-06", "act": "Closed", "type": "closed"},
    {"d": "2026-07-07", "act": "Museum of Illusions", "type": "trip", "dep": "12:15", "back": "3:00"},
    {"d": "2026-07-08", "act": "Tie Dye Day!", "type": "fun"},
    {"d": "2026-07-09", "act": "Science Crew", "type": "fun"},
    {"d": "2026-07-10", "act": "Cascade Bay", "type": "water", "dep": "11:30", "back": "3:30"},

    {"d": "2026-07-13", "act": "Walk to Lions Park", "type": "fun", "walk": True, "dep": "1:00", "back": "3:00"},
    {"d": "2026-07-14", "act": "Nature Walk at GS", "type": "fun"},
    {"d": "2026-07-15", "act": "Minnesota Lynx Game", "type": "trip", "dep": "10:45", "back": "3:30"},
    {"d": "2026-07-16", "act": "Pump It Up", "type": "trip", "dep": "12:30", "back": "3:30"},
    {"d": "2026-07-17", "act": "Water Day at GS", "type": "water", "onsite": True},

    {"d": "2026-07-20", "act": "Summer Care at GS", "type": "fun",
     "grades": {"3-6": {"act": "Gale Farm", "type": "trip", "dep": "12:00", "back": "3:00"}}},
    {"d": "2026-07-21", "act": "Summer Care at GS", "type": "fun",
     "grades": {"1-2": {"act": "Silverwood", "type": "trip", "dep": "12:30", "back": "3:30"}}},
    {"d": "2026-07-22", "act": "Summer Care Olympics", "type": "fun"},
    {"d": "2026-07-23", "act": "Summer Care Olympics", "type": "fun"},
    {"d": "2026-07-24", "act": "Bunker Beach", "type": "water", "dep": "12:00", "back": "4:00"},

    {"d": "2026-07-27", "act": "Baker Park", "type": "trip", "dep": "12:00", "back": "3:30"},
    {"d": "2026-07-28", "act": "Pizza & Movie Day", "type": "fun"},
    {"d": "2026-07-29", "act": "Stages Theatre: Shrek Jr.", "type": "trip", "dep": "11:45", "back": "2:15"},
    {"d": "2026-07-30", "act": "Summer Care at GS", "type": "fun",
     "grades": {"3-6": {"act": "Minnesota Twins Game", "type": "trip", "dep": "11:30", "back": "3:30"}}},
    {"d": "2026-07-31", "act": "Elm Creek Swim Pond", "type": "water", "dep": "12:00", "back": "3:30"},

    {"d": "2026-08-03", "act": "Walk to Lions Park", "type": "fun", "walk": True, "dep": "1:00", "back": "3:00"},
    {"d": "2026-08-04", "act": "Fun Lab", "type": "trip", "dep": "12:00", "back": "3:30"},
    {"d": "2026-08-05", "act": "Choice Day", "type": "choice"},
    {"d": "2026-08-06", "act": "Treasure Hunt", "type": "fun"},
    {"d": "2026-08-07", "act": "St. Louis Park Pool", "type": "water", "dep": "12:15", "back": "3:30"},

    {"d": "2026-08-10", "act": "Summer Care at GS", "type": "fun",
     "grades": {"1-2": {"act": "Gale Farm", "type": "trip", "dep": "12:00", "back": "3:00"}}},
    {"d": "2026-08-11", "act": "Summer Care at GS", "type": "fun",
     "grades": {"3-6": {"act": "Silverwood", "type": "trip", "dep": "12:30", "back": "3:30"}}},
    {"d": "2026-08-12", "act": "Hyland Park", "type": "trip", "dep": "12:10", "back": "3:30"},
    {"d": "2026-08-13", "act": "Edina Aquatic Center", "type": "water", "dep": "12:30", "back": "3:45"},
    {"d": "2026-08-14", "act": "Summer Care Talent Show!", "type": "fun", "note": "Last day of summer care 🎉"},
]


def seed_if_empty() -> None:
    import json

    with Session(engine) as session:
        existing = session.exec(select(ScheduleDay)).first()
        if existing:
            return
        for item in SEED_DAYS:
            session.add(ScheduleDay(
                date=item["d"],
                act=item["act"],
                type=item["type"],
                dep=item.get("dep"),
                back=item.get("back"),
                walk=item.get("walk", False),
                onsite=item.get("onsite", False),
                note=item.get("note"),
                grades_json=json.dumps(item["grades"]) if item.get("grades") else None,
            ))
        session.commit()
