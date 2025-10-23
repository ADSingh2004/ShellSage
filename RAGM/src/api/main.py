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

# TODO: Import RAGPipeline when implemented
# from ..core.rag_pipeline import RAGPipeline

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


# TODO: Initialize RAG pipeline
# rag_pipeline = RAGPipeline(vector_db_path="path/to/vector/db")


@app.get("/")
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "Welcome to ShellSage API",
        "status": "active",
        "version": "1.0.0"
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
    try:
        # TODO: Implement actual RAG pipeline call
        # result = rag_pipeline.ask(request.query, request.platform_filter)
        
        # Placeholder response
        return QueryResponse(
            question=request.query,
            answer="This is a placeholder response. The RAG pipeline needs to be implemented.",
            source_commands=[
                CommandSource(
                    command="placeholder",
                    platform="Git Bash",
                    description="Placeholder command"
                )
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
