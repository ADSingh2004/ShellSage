# ShellSage - AI-Powered Command Line Assistant

An intelligent RAG (Retrieval-Augmented Generation) system that helps users find and understand command-line commands across Git Bash, Windows CMD, and PowerShell.

## 📁 Project Structure

```
RAGM/
├── database/           # Data storage
│   ├── processed/      # Processed JSON files (33,819 commands)
│   ├── raw/           # Raw PDF files
│   │   ├── extractable/   # PDFs with extractable text
│   │   └── image-based/   # PDFs requiring OCR
│   └── vector_store/  # ChromaDB vector database
│
├── scripts/           # Data processing scripts
│   ├── combine_json.py              # Combine all JSON files
│   ├── ingest.py                    # Vector database creation
│   ├── parse_extractable_pdfs.py    # Parse text-based PDFs
│   └── parse_image_based_pdfs.py    # Parse image PDFs with OCR
│
├── src/               # Core application
│   ├── api/          # FastAPI backend
│   │   └── main.py
│   ├── core/         # RAG pipeline logic
│   │   └── rag_pipeline.py
│   └── web/          # Streamlit frontend
│       └── app.py
│
├── results/          # Evaluation results
│   ├── evaluate_model.py           # Main evaluation script
│   ├── analyze_results.py          # Detailed analysis
│   ├── generate_report.py          # Report generator
│   ├── evaluation_results.json     # Raw results
│   ├── EVALUATION_REPORT.md        # Full report
│   └── MODEL_ACCURACY_SUMMARY.md   # Summary
│
├── tests/            # Test scripts
│   ├── test_api.py   # Comprehensive API tests
│   └── quick_test.py # Quick validation test
│
├── .env              # Environment variables (API keys)
└── requirements.txt  # Python dependencies
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Create `.env` file:
```bash
GOOGLE_API_KEY=your_gemini_api_key_here
```

### 3. Process Data (Optional - Already Done)

```bash
# Parse PDFs
python scripts/parse_extractable_pdfs.py
python scripts/parse_image_based_pdfs.py

# Combine JSONs
python scripts/combine_json.py

# Create vector database
python scripts/ingest.py
```

### 4. Start API Server

```bash
cd src/api
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 5. Test the API

```bash
python tests/test_api.py
```

## 📊 Current Performance

- **Overall Accuracy**: 46.30% (F1 Score)
- **Precision@5**: 46.67%
- **Recall@5**: 44.44%
- **MRR**: 69.44%
- **Response Time**: ~4.9 seconds
- **Answer Success Rate**: 100%

### Category Performance
- Version Control (Git): 100% ✅
- File Operations: 57% ⚠️
- Navigation: 0% ❌
- System Commands: 0% ❌

## 🛠️ Key Features

- **33,819 Commands** indexed across 3 platforms
- **Semantic Search** using ChromaDB vector database
- **AI-Powered Answers** using Google Gemini 2.0 Flash
- **Platform Filtering** (Git Bash, CMD, PowerShell)
- **RESTful API** built with FastAPI
- **Comprehensive Evaluation** with multiple metrics

## 📝 Usage Examples

### API Request

```bash
curl -X POST "http://localhost:8000/api/ask" \
  -H "Content-Type: application/json" \
  -d '{"query": "how to list files in a directory?"}'
```

### Python Client

```python
import requests

response = requests.post(
    'http://localhost:8000/api/ask',
    json={
        'query': 'how to commit changes in git?',
        'platform_filter': ['Git Bash']
    }
)

result = response.json()
print(result['answer'])
```

## 🔧 Development

### Run Evaluation

```bash
cd results
python evaluate_model.py
python analyze_results.py
python generate_report.py
```

### Run Tests

```bash
# Full test suite
python tests/test_api.py

# Quick test
python tests/quick_test.py
```

## 📈 Roadmap

- [ ] Improve navigation and system command accuracy
- [ ] Reduce response latency to <2 seconds
- [ ] Add caching for frequent queries
- [ ] Build Streamlit web interface
- [ ] Create browser extension
- [ ] Develop desktop application

## 🤝 Contributing

See evaluation results in `results/` directory for areas needing improvement.

## 📄 License

See LICENSE file for details.

## 🔗 Links

- API Documentation: http://localhost:8000/docs (when server is running)
- Health Check: http://localhost:8000/api/health
