from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from backend.app.core.config import settings
from backend.app.db.session import Base, engine, get_db
from backend.app.models import Workflow, Execution
from backend.app.schemas import CompileRequest, RunRequest
from backend.app.services.compiler import compile_events
from backend.app.services.runner import run_workflow

Base.metadata.create_all(bind=engine)

app = FastAPI(title="OneClick AI API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_origin_regex=r"chrome-extension://[a-p]{32}",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok", "service": "oneclick-api"}

@app.get("/")
def home():
    return {
        "message": "OneClick AI Backend is running",
        "status": "healthy",
        "docs": "/docs"
    }

@app.get("/api/v1/workflows")
def list_workflows(db: Session = Depends(get_db)):
    items = db.query(Workflow).order_by(Workflow.created_at.desc()).all()
    return [{
        "id": item.id,
        "name": item.name,
        "definition": item.definition,
        "created_at": item.created_at.isoformat()
    } for item in items]

@app.post("/api/v1/workflows/from-events")
def create_workflow(request: CompileRequest, db: Session = Depends(get_db)):
    try:
        definition = compile_events(
            request.name,
            [event.model_dump() for event in request.events]
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    workflow = Workflow(name=request.name, definition=definition)
    db.add(workflow)
    db.commit()
    db.refresh(workflow)
    return {
        "id": workflow.id,
        "name": workflow.name,
        "definition": workflow.definition,
        "created_at": workflow.created_at.isoformat()
    }

@app.post("/api/v1/workflows/{workflow_id}/run")
async def execute_workflow(workflow_id: str, request: RunRequest, db: Session = Depends(get_db)):
    workflow = db.get(Workflow, workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    execution = Execution(workflow_id=workflow.id, status="running", result={})
    db.add(execution)
    db.commit()
    db.refresh(execution)

    try:
        result = await run_workflow(workflow.definition, headless=request.headless)
        execution.status = "completed"
        execution.result = result
        db.commit()
        return {"execution_id": execution.id, "status": execution.status, "result": result}
    except Exception as exc:
        execution.status = "failed"
        execution.error = str(exc)[:2000]
        db.commit()
        raise HTTPException(status_code=422, detail=f"Execution failed: {exc}")

@app.get("/api/v1/executions")
def list_executions(db: Session = Depends(get_db)):
    items = db.query(Execution).order_by(Execution.created_at.desc()).limit(50).all()
    return [{
        "id": item.id,
        "workflow_id": item.workflow_id,
        "status": item.status,
        "result": item.result,
        "error": item.error,
        "created_at": item.created_at.isoformat()
    } for item in items]
