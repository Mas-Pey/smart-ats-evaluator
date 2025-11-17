from fastapi import FastAPI
from features import upload, evaluate,result

app = FastAPI(
    title="Smart ATS Evaluator",
    description="Backend API using direct asyncpg connections.",
    version="0.1.0"
)

# ----- ROUTES ------
@app.get("/")
async def read_root():
    return {"message": "Welcome to the ATS Evaluator API!"}

app.include_router(upload.router)
app.include_router(evaluate.router)
app.include_router(result.router)

