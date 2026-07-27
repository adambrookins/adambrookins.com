from typing import Optional

from sqlmodel import Field, SQLModel


class ScheduleDay(SQLModel, table=True):
    __tablename__ = "schedule_days"

    date: str = Field(primary_key=True)  # 'YYYY-MM-DD'
    act: str
    type: str  # golf | trip | water | fun | choice | closed
    dep: Optional[str] = None
    back: Optional[str] = None
    walk: bool = False
    onsite: bool = False
    note: Optional[str] = None
    grades_json: Optional[str] = None  # JSON-encoded {"1-2": {...}, "3-6": {...}}


class ScheduleDayIn(SQLModel):
    date: str
    act: str
    type: str
    dep: Optional[str] = None
    back: Optional[str] = None
    walk: bool = False
    onsite: bool = False
    note: Optional[str] = None
    grades: Optional[dict] = None
