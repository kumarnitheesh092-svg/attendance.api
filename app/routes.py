import datetime as dt

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix='/api/v1')


def get_student_or_404(db: Session, student_id: int):
    student = db.get(models.Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail='Student not found')
    return student


# ---------- students ----------
@router.post('/students', response_model=schemas.StudentOut, status_code=201, tags=['students'])
def add_student(data: schemas.StudentIn, db: Session = Depends(get_db)):
    student = models.Student(**data.model_dump())
    db.add(student)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail='Roll number already exists')
    db.refresh(student)
    return student


@router.get('/students', response_model=list[schemas.StudentOut], tags=['students'])
def list_students(db: Session = Depends(get_db)):
    return db.scalars(select(models.Student).order_by(models.Student.roll_no)).all()


@router.get('/students/{student_id}', response_model=schemas.StudentOut, tags=['students'])
def get_student(student_id: int, db: Session = Depends(get_db)):
    return get_student_or_404(db, student_id)


@router.delete('/students/{student_id}', status_code=204, tags=['students'])
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = get_student_or_404(db, student_id)
    db.delete(student)
    db.commit()
    return Response(status_code=204)


# ---------- attendance ----------
@router.post('/attendance', response_model=schemas.AttendanceOut, tags=['attendance'])
def mark_attendance(data: schemas.AttendanceIn, response: Response, db: Session = Depends(get_db)):
    # Marking the same student and day again just changes the status.
    get_student_or_404(db, data.student_id)
    record = db.scalar(
        select(models.Attendance).where(
            models.Attendance.student_id == data.student_id,
            models.Attendance.attendance_date == data.attendance_date,
        )
    )
    if record is None:
        record = models.Attendance(**data.model_dump())
        db.add(record)
        response.status_code = 201
    else:
        record.status = data.status
    db.commit()
    db.refresh(record)
    return record


@router.get('/attendance', response_model=list[schemas.AttendanceOut], tags=['attendance'])
def attendance_on_day(day: dt.date | None = None, db: Session = Depends(get_db)):
    day = day or dt.date.today()
    return db.scalars(
        select(models.Attendance).where(models.Attendance.attendance_date == day)
    ).all()


@router.get(
    '/students/{student_id}/attendance',
    response_model=list[schemas.AttendanceOut],
    tags=['attendance'],
)
def student_attendance(student_id: int, db: Session = Depends(get_db)):
    get_student_or_404(db, student_id)
    return db.scalars(
        select(models.Attendance)
        .where(models.Attendance.student_id == student_id)
        .order_by(models.Attendance.attendance_date)
    ).all()


@router.get('/students/{student_id}/summary', response_model=schemas.Summary, tags=['attendance'])
def student_summary(student_id: int, db: Session = Depends(get_db)):
    student = get_student_or_404(db, student_id)
    base = select(func.count()).select_from(models.Attendance).where(
        models.Attendance.student_id == student_id
    )
    total = db.scalar(base)
    present = db.scalar(base.where(models.Attendance.status == 'present'))
    percentage = round(present * 100 / total, 2) if total else 0.0
    return schemas.Summary(
        student_id=student.id,
        name=student.name,
        total_days=total,
        present=present,
        absent=total - present,
        percentage=percentage,
    )
