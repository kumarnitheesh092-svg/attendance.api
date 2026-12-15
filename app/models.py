from sqlalchemy import Column, Date, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class Student(Base):
    __tablename__ = 'students'

    id = Column(Integer, primary_key=True)
    roll_no = Column(String(20), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    class_name = Column(String(50), nullable=False)
    records = relationship('Attendance', back_populates='student', cascade='all, delete-orphan')


class Attendance(Base):
    __tablename__ = 'attendance'
    __table_args__ = (UniqueConstraint('student_id', 'attendance_date', name='one_record_per_day'),)

    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False)
    attendance_date = Column(Date, nullable=False)
    status = Column(String(10), nullable=False)
    student = relationship('Student', back_populates='records')
