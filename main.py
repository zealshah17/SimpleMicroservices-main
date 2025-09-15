from __future__ import annotations

import os
import socket
from datetime import datetime

from typing import Dict, List
from uuid import UUID

from fastapi import FastAPI, HTTPException
from fastapi import Query, Path
from typing import Optional


from models.course import CourseCreate, CourseRead, CourseUpdate
from models.student import StudentCreate, StudentRead, StudentUpdate
from models.health import Health

port = int(os.environ.get("FASTAPIPORT", 8000))

# -----------------------------------------------------------------------------
# Fake in-memory "databases"
# -----------------------------------------------------------------------------
courses: Dict[UUID, CourseRead] = {}
students: Dict[UUID, StudentRead] = {}

app = FastAPI(
    title="Student/Course API",
    description="Demo FastAPI app using Pydantic v2 models for Students and Courses",
    version="0.1.0",
)

# -----------------------------------------------------------------------------
# Address endpoints
# -----------------------------------------------------------------------------
@app.post("/courses", response_model=CourseRead, status_code=201)
def create_course(course: CourseCreate):
    course_read = CourseRead(**course.model_dump())
    courses[course_read.id] = course_read
    return course_read

@app.get("/courses", response_model=List[CourseRead])
def list_courses(
    course_code: Optional[str] = Query(None, description="Filter by course code (e.g., COMS-4111)"),
    instructor: Optional[str] = Query(None, description="Filter by instructor"),
    term: Optional[str] = Query(None, description="Filter by term (Spring/Summer/Fall/Winter)"),
    year: Optional[int] = Query(None, description="Filter by year"),
):
    res = list(courses.values())
    if course_code is not None:
        res = [c for c in res if c.course_code == course_code]
    if instructor is not None:
        res = [c for c in res if c.instructor == instructor]
    if term is not None:
        res = [c for c in res if c.term == term]
    if year is not None:
        res = [c for c in res if c.year == year]
    return res

@app.get("/courses/{course_id}", response_model=CourseRead)
def get_course(course_id: UUID):
    c = courses.get(course_id)
    if not c:
        raise HTTPException(status_code=404, detail="Course not found")
    return c

@app.put("/courses/{course_id}", response_model=CourseRead)
def replace_course(course_id: UUID, course: CourseCreate):
    now = datetime.utcnow()
    prev = courses.get(course_id)
    created_at = prev.created_at if prev else now
    data = {**course.model_dump(), "id": course_id, "created_at": created_at, "updated_at": now}
    course_read = CourseRead(**data)
    courses[course_id] = course_read
    return course_read

@app.delete("/courses/{course_id}", status_code=204)
def delete_course(course_id: UUID):
    if course_id not in courses:
        raise HTTPException(status_code=404, detail="Course not found")
    # If deleting a course, wipe it from any students referencing it
    for sid, s in list(students.items()):
        if s.course_id == course_id:
            students[sid] = StudentRead(
                **{
                    **s.model_dump(),
                    "course_id": None,
                    "course_code": None,
                    "updated_at": datetime.utcnow(),
                }
            )
    del courses[course_id]
    return

# -----------------------------------------------------------------------------
# Students endpoints
# -----------------------------------------------------------------------------
@app.post("/students", response_model=StudentRead, status_code=201)
def create_student(student: StudentCreate):
    data = student.model_dump()
    if data.get("course_id") is not None:
        c = courses.get(data["course_id"])
        if not c:
            raise HTTPException(status_code=400, detail="Invalid course_id: course not found")
        data["course_code"] = c.course_code

    student_read = StudentRead(**data)

    #check UNI uniqueness
    if any(s.uni == student_read.uni for s in students.values()):
        raise HTTPException(status_code=400, detail="A student with this UNI already exists")

    students[student_read.id] = student_read
    return student_read

@app.get("/students", response_model=List[StudentRead])
def list_students(
    uni: Optional[str] = Query(None, description="Filter by UNI"),
    first_name: Optional[str] = Query(None, description="Filter by first name"),
    last_name: Optional[str] = Query(None, description="Filter by last name"),
    email: Optional[str] = Query(None, description="Filter by email"),
    graduation_year: Optional[int] = Query(None, description="Filter by graduation year"),
    degree: Optional[str] = Query(None, description="Filter by degree"),
    major: Optional[str] = Query(None, description="Filter by major"),
    course_id: Optional[UUID] = Query(None, description="Filter by linked course UUID"),
    course_code: Optional[str] = Query(None, description="Filter by linked course code (e.g., COMS-4111)"),
):
    res = list(students.values())
    if uni is not None:
        res = [s for s in res if s.uni == uni]
    if first_name is not None:
        res = [s for s in res if s.first_name == first_name]
    if last_name is not None:
        res = [s for s in res if s.last_name == last_name]
    if email is not None:
        res = [s for s in res if s.email == email]
    if graduation_year is not None:
        res = [s for s in res if s.graduation_year == graduation_year]
    if degree is not None:
        res = [s for s in res if s.degree == degree]
    if major is not None:
        res = [s for s in res if s.major == major]
    if course_id is not None:
        res = [s for s in res if s.course_id == course_id]
    if course_code is not None:
        res = [s for s in res if s.course_code == course_code]
    return res

@app.get("/students/{student_id}", response_model=StudentRead)
def get_student(student_id: UUID):
    s = students.get(student_id)
    if not s:
        raise HTTPException(status_code=404, detail="Student not found")
    return s

@app.put("/students/{student_id}", response_model=StudentRead)
def replace_student(student_id: UUID, student: StudentCreate):
    now = datetime.utcnow()
    data = student.model_dump()

    if data.get("course_id") is not None:
        c = courses.get(data["course_id"])
        if not c:
            raise HTTPException(status_code=400, detail="Invalid course_id: course not found")
        data["course_code"] = c.course_code

    prev = students.get(student_id)
    created_at = prev.created_at if prev else now

    # UNI uniqueness
    if any(s.id != student_id and s.uni == data["uni"] for s in students.values()):
        raise HTTPException(status_code=400, detail="A student with this UNI already exists")

    student_read = StudentRead(**{**data, "id": student_id, "created_at": created_at, "updated_at": now})
    students[student_id] = student_read
    return student_read

@app.delete("/students/{student_id}", status_code=204)
def delete_student(student_id: UUID):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")
    del students[student_id]
    return



# -----------------------------------------------------------------------------
# Root
# -----------------------------------------------------------------------------
@app.get("/")
def root():
    return {"message": "Welcome to the Student/Courses API. See /docs for OpenAPI UI."}

# -----------------------------------------------------------------------------
# Entrypoint for `python main.py`
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
