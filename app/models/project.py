from enum import Enum
from typing import Optional
from pydantic import BaseModel


class Methodology(str, Enum):
    quantitative = "quantitative"
    qualitative = "qualitative"
    mixed_methods = "mixed_methods"


class ProjectCreate(BaseModel):
    title: str
    research_topic: str
    methodology: Methodology
    primary_keywords: list[str] = []


class Project(ProjectCreate):
    id: str
    progress_percent: float = 0.0
    papers_found: int = 0
    papers_selected: int = 0
    evidence_chunks: int = 0
