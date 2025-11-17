import uuid
import asyncio
import database
from fastapi import APIRouter, Body, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field

router = APIRouter(
    tags=["Evaluation"]
)

class EvaluateRequest(BaseModel):
    cv_id: uuid.UUID
    report_id: uuid.UUID

class EvaluateResponse(BaseModel):
    id: uuid.UUID = Field(..., description="New Job ID")
    status: str = Field("queued", description="Default status")

async def run_ai_pipeline(job_id: uuid.UUID):
    print(f"--- 💡 [Pipeline Dimulai] untuk Job: {job_id} ---")
    
    # (Komentar: Berpura-pura bekerja keras selama 10 detik)
    await asyncio.sleep(15)
    
    # (Komentar: Nanti, di sinilah kita akan UPDATE status
    # di DB menjadi 'completed')
    print(f"--- ✅ [Pipeline Selesai] untuk Job: {job_id} ---")

@router.post("/evaluate", response_model=EvaluateResponse)
async def trigger_evaluation(
    request_data: EvaluateRequest,
    background_tasks: BackgroundTasks,
):
    new_job_id = uuid.uuid4()
    try:
        async with database.get_db_conn() as conn:
            query = "INSERT INTO evals (id, cv_id, report_id) VALUES ($1, $2, $3)"
            await conn.execute(
                query,
                new_job_id,
                request_data.cv_id,
                request_data.report_id
            )
            
        background_tasks.add_task(run_ai_pipeline, new_job_id)
            
        return EvaluateResponse(id=new_job_id, status="queued")

    except Exception as e:
        print(f"Error creating evaluation job: {e}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to create evaluation job: {str(e)}"
        )