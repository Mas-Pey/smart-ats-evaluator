import uuid
import database
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Union, Optional, Any

router = APIRouter(
    tags=["Result (Get Status)"]
)

class JobStatusResponse(BaseModel):
    id: uuid.UUID
    status: str

class EvaluationResultDetail(BaseModel):
    cv_match_rate: float
    cv_feedback: str
    project_score: float
    project_feedback: str
    overall_summary: str

class JobCompletedResponse(BaseModel):
    id: uuid.UUID
    status: str = "completed"
    result: EvaluationResultDetail

@router.get(
    "/result/{job_id}",
    response_model=Union[JobCompletedResponse, JobStatusResponse],
    summary="Retrieves the status and result of an evaluation"
)
async def get_evaluation_result(job_id: uuid.UUID):
    try:
        async with database.get_db_conn() as conn:
            query = "SELECT id, status, result FROM evals WHERE id = $1"
            job_record = await conn.fetchrow(query, job_id)

            if not job_record:
                raise HTTPException(
                    status_code=404, 
                    detail="Job not found."
                )

            if job_record['status'] == 'completed':
                if job_record['result']:
                    return JobCompletedResponse(
                        id=job_record['id'],
                        result=job_record['result']
                    )
                else:
                    return JobStatusResponse(
                        id=job_record['id'],
                        status="completed_no_result"
                    )
            else:
                return JobStatusResponse(
                    id=job_record['id'],
                    status=job_record['status']
                )

    except Exception as e:
        print(f"Error fetching job result: {e}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to fetch job result: {str(e)}"
        )