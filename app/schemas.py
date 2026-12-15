import datetime as dt
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StudentIn(BaseModel):
    roll_no: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1, max_length=100)
    class_name: str = Field(min_length=1, max_length=50)


class StudentOut(StudentIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class AttendanceIn(BaseModel):
    student_id: int
    attendance_date: dt.date = Field(default_factory=dt.date.today)
    status: Literal['present', 'absent']


class AttendanceOut(AttendanceIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class Summary(BaseModel):
    student_id: int
    name: str
    total_days: int
    present: int
    absent: int
    percentage: float
