from __future__ import annotations

from datetime import datetime
from typing import Optional, Annotated, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, EmailStr, StringConstraints

# Columbia UNI: 2–3 lowercase letters + 1–4 digits (e.g., abc1234)
UNIType = Annotated[str, StringConstraints(pattern=r"^[a-z]{2,3}\d{1,4}$")]
DegreeType = Literal["BS", "BA", "BE", "MS", "MEng", "MA", "MBA", "PhD"]


class StudentBase(BaseModel):
    uni: UNIType = Field(
        ...,
        description="Columbia University UNI (2–3 lowercase letters + 1–4 digits).",
        json_schema_extra={"example": "abc1234"},
    )
    first_name: str = Field(..., description="First name.", json_schema_extra={"example": "Liv"})
    last_name: str = Field(..., description="Last name.", json_schema_extra={"example": "Smith"})
    email: EmailStr = Field(
        ..., description="Columbia email address.", json_schema_extra={"example": "livsmith@columbia.edu"}
    )
    graduation_year: int = Field(
        ...,  description="Year of graduation.", json_schema_extra={"example": 2025}
    )
    degree: DegreeType = Field(..., description="Degree type.", json_schema_extra={"example": "MS"})
    major: str = Field(..., description="Major/Program.", json_schema_extra={"example": "Computer Science"})


    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "uni": "abc1234",
                    "first_name": "Liv",
                    "last_name": "Smith",
                    "email": "livsmith@columbia.edu",
                    "graduation_year": 2025,
                    "degree": "MS",
                    "major": "Computer Science",
                    "course_id": "123e4567-e89b-12d3-a456-426614174000",
                    "course_code": "COMS-4111",
                }
            ]
        }
    }


class StudentCreate(StudentBase):
    """Creation payload; client does NOT send 'id' (server generates it)."""
    pass


class StudentUpdate(BaseModel):
    """Partial update; student ID is taken from the path, not the body."""
    uni: Optional[UNIType] = Field(None, description="Columbia UNI.", json_schema_extra={"example": "ac567"})
    first_name: Optional[str] = Field(None, description="First name.", json_schema_extra={"example": "Olivia"})
    last_name: Optional[str] = Field(None, description="Last name.", json_schema_extra={"example": "Smythe"})
    email: Optional[EmailStr] = Field(None, description="Student email.", json_schema_extra={"example": "olivia@columbia.edu"})
    graduation_year: Optional[int] = Field(None, ge=1900, le=2100, description="Expected graduation year.", json_schema_extra={"example": 2026})
    degree: Optional[DegreeType] = Field(None, description="Degree type.", json_schema_extra={"example": "PhD"})
    major: Optional[str] = Field(None, description="Major/Program.", json_schema_extra={"example": "Data Science"})
    course_id: Optional[UUID] = Field(
        None,
        description="Change the student's course (UUID).",
        json_schema_extra={"example": "123e4567-e89b-12d3-a456-426614174000"},
    )
    course_code: Optional[str] = Field(
        None,
        description="Change the student's course (code).",
        json_schema_extra={"example": "COMS-4111"},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"first_name": "Olivia"},
                {"major": "Data Science"},
                {
                    "course_id": "123e4567-e89b-12d3-a456-426614174000",
                    "course_code": "COMS-4111"
                },
            ]
        }
    }


class StudentRead(StudentBase):
    id: UUID = Field(
        default_factory=uuid4,
        description="Persistent Student ID (server-generated).",
        json_schema_extra={"example": "550e8400-e29b-41d4-a716-446655440000"},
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
    course_id: Optional[UUID] = Field(
        None, description="Linked course UUID.", 
        json_schema_extra={"example": "123e4567-e89b-12d3-a456-426614174000"}
        )
    course_code: Optional[str] = Field(
        None, description="Linked course code.", 
        json_schema_extra={"example": "COMS-4111"}
        )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "55118400-3333-2323-0716-111335840000",
                    "uni": "abc1234",
                    "first_name": "Liv",
                    "last_name": "Smith",
                    "email": "livsmith@columbia.edu",
                    "graduation_year": 2025,
                    "degree": "MS",
                    "major": "Computer Science",
                    "course_id": "123e4567-e89b-12d3-a456-426614174000",
                    "course_code": "COMS-4111",
                    "created_at": "2025-01-15T10:20:30Z",
                    "updated_at": "2025-01-16T12:00:00Z",
                }
            ]
        }
    }