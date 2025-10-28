"""
FastAPI Application for ShellSage

This module provides the REST API endpoints for the ShellSage chatbot.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import os
from pathlib import Path
from dotenv import load_dotenv

# Import RAGPipeline
import sys
sys.path.append(str(Path(__file__).parent.parent))
from core.rag_pipeline import RAGPipeline

# Load environment variables
load_dotenv()

app = FastAPI(
    title="ShellSage API",
    description="AI-powered chatbot for command-line interfaces",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    """Request model for the ask endpoint."""
    query: str
    platform_filter: Optional[List[str]] = None


class CommandSource(BaseModel):
    """Model for source command information."""
    command: str
    platform: str
    description: str


class QueryResponse(BaseModel):
    """Response model for the ask endpoint."""
    question: str
    answer: str
    source_commands: List[CommandSource]


# Initialize RAG pipeline
vector_db_path = Path(__file__).parent.parent.parent / "database" / "vector_store_cleaned"
rag_pipeline = None

@app.on_event("startup")
async def startup_event():
    """Initialize the RAG pipeline on startup."""
    global rag_pipeline
    try:
        print("🚀 Initializing RAG pipeline...")
        rag_pipeline = RAGPipeline(
            vector_db_path=str(vector_db_path),
            api_key=os.getenv("GOOGLE_API_KEY")
        )
        print("✅ RAG pipeline initialized successfully!")
    except Exception as e:
        print(f"❌ Failed to initialize RAG pipeline: {e}")
        raise


@app.get("/")
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "Welcome to ShellSage API",
        "status": "active",
        "version": "1.0.0",
        "rag_pipeline_status": "initialized" if rag_pipeline else "not initialized"
    }


@app.post("/api/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    """
    Process a user query and return an AI-generated answer.
    
    Args:
        request: QueryRequest containing the user's query and optional filters
        
    Returns:
        QueryResponse with the answer and source commands
    """
    if not rag_pipeline:
        raise HTTPException(status_code=503, detail="RAG pipeline not initialized")
    
    try:
        # Use RAG pipeline to get answer
        result = rag_pipeline.ask(request.query, request.platform_filter)
        
        return QueryResponse(
            question=result["question"],
            answer=result["answer"],
            source_commands=[
                CommandSource(
                    command=cmd["command"],
                    platform=cmd["platform"],
                    description=cmd["description"]
                )
                for cmd in result["source_commands"]
            ]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
