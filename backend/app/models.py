from typing import List, Optional
from pydantic import BaseModel, Field


class Course(BaseModel):
    id: str
    title: str
    level: str
    tags: List[str] = Field(default_factory=list)
    duration_hours: float
    prerequisites: List[str] = Field(default_factory=list)
    summary: str


class StudentProfile(BaseModel):
    name: str
    level: str = "intermediate"
    goals: List[str] = Field(default_factory=list)
    completed_courses: List[str] = Field(default_factory=list)
    available_hours_per_day: float = 1.0
    focus_tags: List[str] = Field(default_factory=list)


class RecommendationRequest(BaseModel):
    profile: StudentProfile
    days: int = 7
    target_level: Optional[str] = None


class DailyPlanItem(BaseModel):
    course_id: str
    title: str
    hours: float
    reason: str


class DailyPlan(BaseModel):
    day: int
    items: List[DailyPlanItem] = Field(default_factory=list)
    total_hours: float = 0.0


class RecommendationResponse(BaseModel):
    days: int
    total_hours: float
    plan: List[DailyPlan]
    compressed_catalog: List[dict]
    progress_summary: dict
    notes: List[str] = Field(default_factory=list)
