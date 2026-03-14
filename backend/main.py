import os
import io
import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

from services.analyzer import analyze_dataset, extract_schema
from services.ai_generator import generate_documentation

load_dotenv(override=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Setup code (e.g. check API key)
    if not os.getenv("GEMINI_API_KEY"):
        print("WARNING: GEMINI_API_KEY is not set in the environment.")
    yield
    # Teardown code

app = FastAPI(title="AutoDatasetDoc", lifespan=lifespan)

# Allow CORS for local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Update this with the frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/analyze")
async def api_analyze_dataset(file: UploadFile = File(...)):
    """ Endpoint to upload and analyze the dataset statistically """
    try:
        content = await file.read()
        filename = file.filename
        
        # Analyze the dataset using pandas
        analysis_result = analyze_dataset(content, filename)
        
        return JSONResponse(content=analysis_result)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/generate-docs")
async def api_generate_docs(data: dict = Body(...)):
    """ Endpoint to generate AI documentation from the analysis result """
    try:
        if "metrics" not in data or "schema" not in data:
            raise HTTPException(status_code=400, detail="Invalid data format. Expected metrics and schema.")
        
        docs = generate_documentation(data)
        
        return JSONResponse(content=docs)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
