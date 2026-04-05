from typing import List, Optional
from pydantic import BaseModel, Field

class LearningResource(BaseModel):
    type: str
    title: str
    url: Optional[str] = None
    author: Optional[str] = None
    description: str
    difficulty: str

class SkillWithResources(BaseModel):
    skill_name: str
    importance: str
    resources: List[LearningResource] = []

class CareerGapAnalysisRequest(BaseModel):
    resume_data: dict
    additional_skills: List[str] = []
    career_goal: str

class CareerGapAnalysisResponse(BaseModel):
    success: bool
    message: str
    career_goal: str
    current_skills: List[str] = []
    required_skills: List[str] = []
    skill_gap: List[SkillWithResources] = []
    matching_skills: List[str] = []
    gap_percentage: float
    recommendations: str