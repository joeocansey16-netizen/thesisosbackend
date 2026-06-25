import uuid

from fastapi import APIRouter, HTTPException

from app.models.project import Project, ProjectCreate

router = APIRouter()

# In-memory store for now — swap for Supabase calls once the DB schema is wired up.
# Keeping this isolated in one dict makes that swap a one-file change.
_PROJECTS: dict[str, Project] = {}


@router.post("", response_model=Project)
def create_project(payload: ProjectCreate) -> Project:
    """Step 1 + 2: create a project and set its methodology in one call."""
    project_id = str(uuid.uuid4())
    project = Project(id=project_id, **payload.model_dump())
    _PROJECTS[project_id] = project
    return project


@router.get("/{project_id}", response_model=Project)
def get_project(project_id: str) -> Project:
    project = _PROJECTS.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("", response_model=list[Project])
def list_projects() -> list[Project]:
    return list(_PROJECTS.values())
