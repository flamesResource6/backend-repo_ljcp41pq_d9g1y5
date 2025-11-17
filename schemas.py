"""
Database Schemas for OMA (Online Money Academy)

Each Pydantic model represents a MongoDB collection. The collection name is the
lowercased class name. Example: class User -> collection "user".

These schemas are used for validation in API endpoints and by the database
viewer tooling (via GET /schema).
"""

from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime

# --------------------------------------------------
# Core user schema
# --------------------------------------------------
class User(BaseModel):
    name: str = Field(..., description="Full name")
    email: EmailStr = Field(..., description="Email address")
    role: str = Field("student", description="user role: student | teacher | admin")
    avatar_url: Optional[str] = Field(None, description="Profile image URL")
    bio: Optional[str] = Field("", description="Short bio")
    is_active: bool = Field(True, description="Active status")

# --------------------------------------------------
# Catalog: Categories and Courses (simplified for demo)
# --------------------------------------------------
class Category(BaseModel):
    title: str = Field(..., description="Category display title")
    slug: str = Field(..., description="Unique slug for routing")
    description: Optional[str] = Field(None, description="Short description")
    color: Optional[str] = Field(None, description="Theme color for UI chips")
    icon: Optional[str] = Field(None, description="Icon name for UI")

class Course(BaseModel):
    title: str
    slug: str
    description: Optional[str] = None
    category_slug: str = Field(..., description="Slug of parent category")
    level: str = Field("beginner", description="beginner | intermediate | advanced")
    author_id: Optional[str] = None

# --------------------------------------------------
# Live Sessions
# --------------------------------------------------
class LiveSession(BaseModel):
    title: str
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    host_name: str
    category_slug: str
    meeting_url: Optional[str] = None
    recording_url: Optional[str] = None
    tags: List[str] = []

# --------------------------------------------------
# Community Threads
# --------------------------------------------------
class Thread(BaseModel):
    title: str
    content: str
    category_slug: str
    author_name: str
    author_id: Optional[str] = None
    tags: List[str] = []
    upvotes: int = 0

class Reply(BaseModel):
    thread_id: str
    content: str
    author_name: str
    author_id: Optional[str] = None

# --------------------------------------------------
# Certificates (placeholder schema for future steps)
# --------------------------------------------------
class Certificate(BaseModel):
    user_id: str
    course_slug: str
    issued_at: datetime
    certificate_id: str
    verification_url: Optional[str] = None
