import uuid
import os
import aiofiles
import database
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel, Field

FILES_DIRECTORY = "files"

router = APIRouter(
    prefix="/upload",
    tags=["Upload Files"]
)

class UploadResponse(BaseModel):
    cv_id: uuid.UUID = Field(..., description="Unique ID for CV")
    report_id: uuid.UUID = Field(..., description="Unique ID for Project Report")
    message: str = "Files uploaded succesfully"
    
@router.post("", response_model=UploadResponse)
async def upload_cv_and_report(
    cv_file: UploadFile = File(..., description="CV file (PDF)"),
    report_file: UploadFile = File(..., description="Project Report file (PDF)")
):
    os.makedirs(FILES_DIRECTORY, exist_ok=True)
    cv_id = uuid.uuid4()
    cv_path = os.path.join(FILES_DIRECTORY, f"{cv_id}.pdf")
    
    report_id = uuid.uuid4()
    report_path = os.path.join(FILES_DIRECTORY, f"{report_id}.pdf")
    
    try:
        async with aiofiles.open(cv_path, 'wb') as out_cv:
            content = await cv_file.read()
            await out_cv.write(content)
            
        async with aiofiles.open(report_path, 'wb') as out_report:
            content = await report_file.read()
            await out_report.write(content)
            
        async with database.get_db_conn() as conn:
            query = "INSERT INTO documents (id, filename, storage_path, document_type) VALUES ($1, $2, $3, $4)"
            await conn.execute(
                query,
                cv_id,
                cv_file.filename,
                cv_path,
                'cv'
            )
            await conn.execute(
                query,
                report_id,
                report_file.filename,
                report_path,
                'project_report'
            )
            
        return UploadResponse(cv_id=cv_id, report_id=report_id)
    
    except Exception as e:
        print(f"Error during file upload: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred: {str(e)}"
        )
    
    finally:
        await cv_file.close()
        await report_file.close()