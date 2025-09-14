from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager
import uvicorn
import os
import shutil
import tempfile
from retrieval import ResumeSearchEngine
from custom_retrieval import CustomResumeSearchEngine
from custom_indexing import CustomResumeIndexer

# Initialize search engines
search_engine = None
custom_search_engine = None
use_custom_index = False

class JobDescriptionRequest(BaseModel):
    description: str
    top_k: int = 5

class SearchResponse(BaseModel):
    results: List[Dict[str, Any]]
    total_results: int

class IndexingRequest(BaseModel):
    folder_path: str
    embedding_model: Optional[str] = "BAAI/bge-large-en-v1.5"

class IndexingResponse(BaseModel):
    success: bool
    message: str
    total_resumes: int
    embedding_model: str
    index_path: str
    metadata_path: str

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan events."""
    # Startup
    global search_engine, custom_search_engine, use_custom_index
    
    # Try to load custom index first
    if os.path.exists("custom_resume_index.faiss") and os.path.exists("custom_resume_metadata.json"):
        try:
            custom_search_engine = CustomResumeSearchEngine()
            use_custom_index = True
            print("✅ Custom search engine initialized successfully!")
        except Exception as e:
            print(f"❌ Failed to initialize custom search engine: {e}")
    
    # Fallback to default search engine
    if not use_custom_index:
        try:
            search_engine = ResumeSearchEngine()
            print("✅ Default search engine initialized successfully!")
        except Exception as e:
            print(f"❌ Failed to initialize default search engine: {e}")
    
    yield
    
    # Shutdown (cleanup if needed)
    print("🔄 Shutting down search engines...")

app = FastAPI(title="Resume Search API", version="1.0.0", lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def read_root():
    """Serve the HTML interface."""
    return FileResponse("index.html")

@app.post("/search", response_model=SearchResponse)
async def search_resumes(request: JobDescriptionRequest):
    """Search for resumes matching the job description."""
    global use_custom_index, custom_search_engine, search_engine
    
    if use_custom_index and custom_search_engine is not None:
        current_engine = custom_search_engine
        engine_type = "custom"
    elif search_engine is not None:
        current_engine = search_engine
        engine_type = "default"
    else:
        raise HTTPException(status_code=500, detail="No search engine initialized")
    
    if not request.description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty")
    
    try:
        results = current_engine.search_resumes(request.description, top_k=request.top_k)
        
        # Add engine type to results for frontend
        for result in results:
            result['engine_type'] = engine_type
        
        return SearchResponse(
            results=results,
            total_results=len(results)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.get("/person/{person_id}")
async def get_person_details(person_id: int):
    """Get detailed information for a specific person."""
    if search_engine is None:
        raise HTTPException(status_code=500, detail="Search engine not initialized")
    
    try:
        person_details = search_engine.get_person_details(person_id)
        return person_details
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Person not found: {str(e)}")

@app.post("/index-folder", response_model=IndexingResponse)
async def index_resume_folder(request: IndexingRequest):
    """Index resumes from a specified folder."""
    global custom_search_engine, use_custom_index
    
    if not os.path.exists(request.folder_path):
        raise HTTPException(status_code=400, detail=f"Folder not found: {request.folder_path}")
    
    try:
        # Initialize indexer
        indexer = CustomResumeIndexer(embedding_model_name=request.embedding_model)
        
        # Index the folder
        result = indexer.index_folder(request.folder_path)
        
        # Reload the custom search engine
        custom_search_engine = CustomResumeSearchEngine()
        use_custom_index = True
        
        return IndexingResponse(
            success=True,
            message="Resumes indexed successfully!",
            total_resumes=result['total_resumes'],
            embedding_model=result['embedding_model'],
            index_path=result['index_path'],
            metadata_path=result['metadata_path']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Indexing failed: {str(e)}")

@app.post("/upload-folder")
async def upload_resume_folder(files: List[UploadFile] = File(...)):
    """Upload multiple resume files and create a temporary folder for indexing."""
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
    
    # Create temporary directory
    temp_dir = tempfile.mkdtemp(prefix="resume_upload_")
    
    try:
        # Save uploaded files
        for file in files:
            if file.filename:
                file_path = os.path.join(temp_dir, file.filename)
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)
        
        # Return the temporary folder path for indexing
        return {
            "temp_folder_path": temp_dir,
            "file_count": len(files),
            "message": "Files uploaded successfully. Use the folder path for indexing."
        }
        
    except Exception as e:
        # Clean up on error
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.get("/system-info")
async def get_system_info():
    """Get information about the current system."""
    global use_custom_index, custom_search_engine, search_engine
    
    if use_custom_index and custom_search_engine is not None:
        info = custom_search_engine.get_system_info()
        info['engine_type'] = 'custom'
    elif search_engine is not None:
        info = {
            'engine_type': 'default',
            'status': 'loaded'
        }
    else:
        info = {
            'engine_type': 'none',
            'status': 'not_loaded'
        }
    
    return info

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    global use_custom_index, custom_search_engine, search_engine
    
    engine_ready = False
    engine_type = "none"
    
    if use_custom_index and custom_search_engine is not None:
        engine_ready = True
        engine_type = "custom"
    elif search_engine is not None:
        engine_ready = True
        engine_type = "default"
    
    return {
        "status": "healthy", 
        "search_engine_ready": engine_ready,
        "engine_type": engine_type
    }

if __name__ == "__main__":
    # Check if any index files exist
    has_default_index = os.path.exists("resume_index_all_info.faiss") and os.path.exists("resume_ids.json")
    has_custom_index = os.path.exists("custom_resume_index.faiss") and os.path.exists("custom_resume_metadata.json")
    
    if not has_default_index and not has_custom_index:
        print("⚠️  No index files found. You can:")
        print("   1. Run indexing.py to create a default index from Kaggle dataset")
        print("   2. Use the web interface to upload and index your own resume files")
        print("   3. The API will start but search functionality will be limited")
    
    print("🚀 Starting Resume Search API...")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
