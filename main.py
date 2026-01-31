import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Import services
from services.data_service import process_file_upload
from services.ai_service import generate_dataset_insight, generate_full_report
from models import AnalysisRequest, ReportRequest

# Load environment variables
load_dotenv()

app = FastAPI(
    title="InsightFlow Backend",
    description="API for processing datasets and generating AI insights.",
    version="1.0.0"
)

# CORS Configuration (Allow frontend to communicate)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "online", "message": "InsightFlow Backend is running"}

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Accepts CSV or Excel files, parses them using Pandas, 
    and returns statistical metadata (columns, types, missing values).
    """
    if not file.filename.endswith(('.csv', '.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload CSV or Excel.")
    
    try:
        # Pass file to data service
        result = await process_file_upload(file)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/insight")
async def get_insight(request: AnalysisRequest):
    """
    Generates a quick executive summary based on column metadata and samples.
    """
    try:
        insight = await generate_dataset_insight(request.columns, request.sample_data)
        return {"insight": insight}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/report")
async def get_report(request: ReportRequest):
    """
    Generates a detailed, structured report for specific columns.
    """
    try:
        report = await generate_full_report(request.sample_data, request.selected_columns)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
