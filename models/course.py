# models/course.py
from __future__ import annotations

from datetime import datetime
from typing import Optional, Annotated, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, StringConstraints

# Example course codes: "CSCI-1010", "COMS-4111"
CourseCode = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2,6}-\d{3,4}$")]
Term = Literal["Spring", "Summer", "Fall", "Winter"]


class CourseBase(BaseModel):
    course_code: CourseCode = Field(
        ...,
        description="Department code + number (e.g., CSCI-1010, COMS-4111).",
        json_schema_extra={"example": "COMS-4111"},
    )
    title: str = Field(..., description="Course title.", json_schema_extra={"example": "Introduction to Databases"})
    credits: int = Field(..., ge=0, le=10, description="Credit hours.", json_schema_extra={"example": 3})
    instructor: str = Field(..., description="Primary instructor.", json_schema_extra={"example": "Dr. Jane Smith"})
    term: Term = Field(..., description="Academic term.", json_schema_extra={"example": "Fall"})
    year: int = Field(..., ge=1900, le=2100, description="Academic year.", json_schema_extra={"example": 2025})
    description: Optional[str] = Field(
        None, description="Optional short description.", json_schema_extra={"example": "Relational models, SQL, transactions."}
    )
    capacity: Optional[int] = Field(None, ge=1, le=1000, description="Enrollment cap.", json_schema_extra={"example": 120})

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "course_code": "COMS-4111",
                    "title": "Introduction to Databases",
                    "credits": 3,
                    "instructor": "Dr. Jane Smith",
                    "term": "Fall",
                    "year": 2025,
                    "description": "Relational models, SQL, transactions.",
                    "capacity": 120,
                }
            ]
        }
    }


class CourseCreate(CourseBase):
    """Creation payload; client does NOT send 'id' (server generates it)."""
    pass


class CourseUpdate(BaseModel):
    """Partial update; course ID is taken from the path, not the body."""
    course_code: Optional[CourseCode] = Field(None, description="Department code + number.", json_schema_extra={"example": "COMS-4111"})
    title: Optional[str] = Field(None, description="Course title.", json_schema_extra={"example": "Advanced Databases"})
    credits: Optional[int] = Field(None, ge=0, le=10, description="Credit hours.", json_schema_extra={"example": 4})
    instructor: Optional[str] = Field(None, description="Primary instructor.", json_schema_extra={"example": "Prof. Alex Johnson"})
    term: Optional[Term] = Field(None, description="Academic term.", json_schema_extra={"example": "Spring"})
    year: Optional[int] = Field(None, ge=1900, le=2100, description="Academic year.", json_schema_extra={"example": 2026})
    description: Optional[str] = Field(None, description="Short description.", json_schema_extra={"example": "Query optimization and NoSQL."})
    capacity: Optional[int] = Field(None, ge=1, le=1000, description="Enrollment cap.", json_schema_extra={"example": 150})

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"title": "Advanced Databases"},
                {"credits": 4, "term": "Spring", "year": 2026},
                {"capacity": 150},
            ]
        }
    }


class CourseRead(CourseBase):
    id: UUID = Field(
        default_factory=uuid4,
        description="Persistent Course ID (server-generated).",
        json_schema_extra={"example": "123e4567-e89b-12d3-a456-426614174000"},
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Creation timestamp (UTC).",
        json_schema_extra={"example": "2025-01-15T10:20:30Z"},
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Last update timestamp (UTC).",
        json_schema_extra={"example": "2025-01-16T12:00:00Z"},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "course_code": "COMS-4111",
                    "title": "Introduction to Databases",
                    "credits": 3,
                    "instructor": "Dr. Jane Smith",
                    "term": "Fall",
                    "year": 2025,
                    "description": "Relational models, SQL, transactions.",
                    "capacity": 120,
                    "created_at": "2025-01-15T10:20:30Z",
                    "updated_at": "2025-01-16T12:00:00Z",
                }
            ]
        }
    }