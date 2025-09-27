import uuid
import datetime
from ..utils import small_uuid
from sqlalchemy import String, ForeignKey, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base, engine_options={"echo": True})


class Student(db.Model):
    __tablename__ = "students"
    student_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    name: Mapped[str] = mapped_column(String, nullable=False)

    email: Mapped[str] = mapped_column(String, nullable=False, unique=True)

    password: Mapped[str] = mapped_column(String, nullable=False)

    # rollno: Mapped[int] = mapped_column(Integer, nullable=False)

    attendances: Mapped[list["Attendance"]] = relationship(back_populates="student")

    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="student")

    face: Mapped["Face"] = relationship(
        back_populates="student", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"Student: {self.name} {self.email}"


class Teacher(db.Model):
    __tablename__ = "teachers"
    teacher_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    name: Mapped[str] = mapped_column(String, nullable=False)

    email: Mapped[str] = mapped_column(String, nullable=False, unique=True)

    password: Mapped[str] = mapped_column(String, nullable=False)

    classes: Mapped[list["Class"]] = relationship(back_populates="teacher")

    def __repr__(self) -> str:
        return f"Teacher: {self.name} {self.email}"


class Class(db.Model):
    """
    Represents a class in the database.
    Maps to the 'classes' table.
    """

    __tablename__ = "classes"

    class_id: Mapped[str] = mapped_column(
        String, primary_key=True, default=small_uuid.make_small_uuid
    )

    class_name: Mapped[str] = mapped_column(String)

    teacher_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("teachers.teacher_id"))

    teacher: Mapped["Teacher"] = relationship(back_populates="classes")

    # Relationship to the Attendance table
    attendances: Mapped[list["Attendance"]] = relationship(back_populates="class_obj")

    # Relationship to the Enrollment table
    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="class_obj")

    def __repr__(self) -> str:
        """Provides a developer-friendly string representation of the Class object."""
        return f"<Class(class_id='{self.class_id}')>"


class Attendance(db.Model):
    """
    Represents an attendance record, linking a student to a class at a specific time.
    This is an association table for the many-to-many relationship between students and classes.
    """

    __tablename__ = "attendances"

    # Foreign key to the student
    student_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("students.student_id"), primary_key=True
    )

    # Foreign key to the class
    class_id: Mapped[str] = mapped_column(
        ForeignKey("classes.class_id"), nullable=False,primary_key=True
    )

    # The UTC timestamp of when the attendance was recorded.
    # We use a lambda to ensure the current time is fetched upon insertion.
    timestamp: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), primary_key=True, default=func.now()
    )

    # Relationships to easily navigate back to Student and Class objects
    student: Mapped["Student"] = relationship(back_populates="attendances")
    class_obj: Mapped["Class"] = relationship(back_populates="attendances")

    def __repr__(self):
        return f"<Attendance(student_id={self.student_id}, class_id='{self.class_id}', time={self.timestamp})>"


class Enrollment(Base):
    """
    Represents a student's enrollment in a class.
    This acts as a many-to-many association table between students and classes.
    """

    __tablename__ = "enrollments"

    # Foreign key to the class. Part of the composite primary key.
    class_id: Mapped[str] = mapped_column(
        ForeignKey("classes.class_id"), primary_key=True
    )

    # Foreign key to the student. Part of the composite primary key.
    student_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("students.student_id"), primary_key=True
    )

    # Relationships to navigate back to the Class and Student objects
    class_obj: Mapped["Class"] = relationship(back_populates="enrollments")
    student: Mapped["Student"] = relationship(back_populates="enrollments")

    def __repr__(self):
        return f"<Enrollment(student_id={self.student_id}, class_id='{self.class_id}')>"


class Face(Base):
    """
    Represents the facial verification data for a single student.
    Forms a one-to-one relationship with the Student model.
    """

    __tablename__ = "faces"

    # The student_id is both the Primary Key and a Foreign Key to the students table.
    # This enforces a one-to-one relationship at the database level.
    student_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("students.student_id"), primary_key=True
    )

    # Path to the photo on the filesystem (e.g., '/uploads/faces/student_uuid.jpg')
    photos_url: Mapped[str] = mapped_column(String, nullable=False)

    # Relationship to navigate back to the Student object
    student: Mapped["Student"] = relationship(back_populates="face")

    def __repr__(self):
        return f"<Face(student_id={self.student_id}, url='{self.photos_url}')>"
