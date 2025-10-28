# Tests Directory

This directory contains all test scripts for the ShellSage API.

## Files

- **`test_api.py`** - Comprehensive API testing with multiple query types
- **`quick_test.py`** - Quick single-query test for rapid validation

## Usage

### Run Full Test Suite

```bash
cd /workspaces/RAG_MODELS/RAGM
python tests/test_api.py
```

This will test:
- File listing queries
- File finding queries
- Git command queries
- Platform-specific filtering (PowerShell)

### Run Quick Test

```bash
cd /workspaces/RAG_MODELS/RAGM
python tests/quick_test.py
```

Quick single query test to verify API is working.

## Requirements

- API server must be running on `http://localhost:8000`
- Gemini API key configured in `.env` file

## Start API Server

```bash
cd /workspaces/RAG_MODELS/RAGM/src/api
uvicorn main:app --host 0.0.0.0 --port 8000
```
