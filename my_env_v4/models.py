from pydantic import BaseModel
from typing import Dict, Optional


class StudyObservation(BaseModel):
    day: int
    subjects: Dict[str, Dict]
    available_hours: int
    upcoming_exam_days: Dict[str, int]
    last_action_feedback: Optional[str] = None


class StudyAction(BaseModel):
    plan: Dict[str, int]


class StudyReward(BaseModel):
    reward: float