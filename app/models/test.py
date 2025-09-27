import datetime
import random
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import DeclarativeBase
from .models import Student, Teacher, Class, Attendance, Base, Enrollment
from sqlalchemy.exc import IntegrityError
from dotenv import load_dotenv
import os


load_dotenv()


print(os.environ.get("DATABASE_URI"))
engine = create_engine(os.environ.get("DATABASE_URI"), echo=True)


Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

# student = Student(name="xyz", email="xyz@nist.edu", password="gandukabaccha")

# teacher = Teacher(name="abc", email="abc@nist.edu", password="sjsisji")

# try:
#     session.add_all([student,teacher])
#     session.commit()
# except IntegrityError:
#     print("integrity error")

# print(student.student_id)
# print(teacher.teacher_id)

# class_a = Class(teacher_id=teacher.teacher_id,class_name="class 1")

# try:
#     session.add(class_a)
#     session.commit()
# except IntegrityError:
#     print("error")


# attendance_a = Attendance(student_id=student.student_id,class_id=class_a.class_id)
# try:
#     session.add(attendance_a)
#     session.commit()
# except IntegrityError:
#     print("error")

# enrollment_a = Enrollment(student_id=student.student_id,class_id=class_a.class_id)
# try:
#     session.add(enrollment_a)
#     session.commit()
# except IntegrityError:
#     print("error")

# create 10 students
# students = []
# for i in range(1, 11):
#     student_obj = Student(
#         name=f"student{i}", rollno=i, email=f"student{i}@nist.edu", password="password"
#     )

#     students.append(student_obj)

# for student in students:
#     print(repr(student))
# print(repr(student for student in students))
# try:
#     session.add_all(students)
#     session.commit()
# except IntegrityError:
#     print("integrity error")

# # create 5 teachers
# teachers = []
# for i in range(1, 6):
#     student_obj = Teacher(
#         name=f"teacher{i}", email=f"teacher{i}@nist.edu", password="password"
#     )

#     teachers.append(student_obj)

# print("Adding teachers")
# for teacher in teachers:
#     print(repr(teacher))
# try:
#     session.add_all(teachers)
#     session.commit()
# except IntegrityError:
#     print("integrity error")


# for each teacher: create 2 classes
# stmt1 = select(Teacher.teacher_id)
# teachers = session.scalars(stmt1).all()
# classes = []
# for count, teacher in enumerate(teachers):
#     for i in range(2):
#         class_obj = Class(teacher_id=teacher, class_name=f"teacher{count}-{i}")
#         classes.append(class_obj)

# for classa in classes:
#     print(repr(classa))

# try:
#     session.add_all(classes)
#     session.commit()
# except IntegrityError:
#     print("integrity error")

# enroll students
# get all student ids
stmt1 = select(Student.student_id)
all_student_ids = session.scalars(stmt1).all()

stmt2 = select(Class.class_id)
all_class_ids = session.scalars(stmt2).all()

# class_half_1 = all_student_ids[0 : len(all_student_ids) // 2]
# class_half_2 = all_student_ids[len(all_student_ids) // 2 :]

# id_half_1 = all_class_ids[0 : len(all_class_ids) // 2]
# id_half_2 = all_class_ids[len(all_class_ids) // 2 :]


# enrollments = []

# for student in all_student_ids:
#     for classe in all_class_ids:
#         enrollment_a = Enrollment(student_id=student, class_id=classe)
#         enrollments.append(enrollment_a)

# try:
#     session.add_all(enrollments)
#     session.commit()
# except IntegrityError:
#     print("integrity error")

# create attendance:
# for each day
# for each student:
# for each class:
# make a choice if to attend that class for that day
# if yes:

attendances = []
for i in range(2):
    end_date = datetime.datetime.now()
    start_date = end_date - datetime.timedelta(days=i)

    for student in all_student_ids:
        for classe in all_class_ids:
            choice = random.choice([0, 1])
            print(choice)
            if choice == 0:
                continue

            time_difference = end_date - start_date
            total_seconds = int(time_difference.total_seconds())

            # 3. Generate a random number of seconds to add to the start date
            random_seconds_offset = random.randint(0, total_seconds)

            # 4. Create the final random timestamp by adding the offset
            random_timestamp = start_date + datetime.timedelta(
                seconds=random_seconds_offset
            )

            attendance_a = Attendance(
                class_id=classe, student_id=student, timestamp=start_date
            )

            attendances.append(attendance_a)
    

            try:
                session.add_all(attendances)
                session.commit()
            except IntegrityError:
                print("integrity error")

print(len(attendances))



# for student_id, class_id in zip(class_half_1, id_half_1):
#     enrollment_a = Enrollment(student_id=student_id, class_id=class_id)
#     enrollments.append(enrollment_a)

# for student_id, class_id in zip(class_half_2, id_half_2):
#     enrollment_a = Enrollment(student_id=student_id, class_id=class_id)
#     enrollments.append(enrollment_a)

# for enroll in enrollments:
#     print(repr(enroll))

# try:
#     session.add_all(classes)
#     session.commit()
# except IntegrityError:
#     print("integrity error")
