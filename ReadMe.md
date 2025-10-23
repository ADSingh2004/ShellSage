## Project Documentation: ShellSage

### 1. Project Overview

**ShellSage** is an AI-powered chatbot designed to be a universal assistant for command-line interfaces. It leverages a Retrieval-Augmented Generation (RAG) model to provide accurate and context-aware answers to queries about commands in **Git Bash**, **Windows CMD**, and **PowerShell**.

The primary goal is to eliminate the need for developers and system administrators to memorize hundreds of commands across different environments, allowing them to ask natural language questions and receive precise, executable commands with explanations.

-----

### 2. Core Features

  * **Natural Language Queries:** Ask questions like "how do I find a file containing specific text?" instead of trying to remember the exact syntax for `grep` or `findstr`.
  * **Multi-Platform Support:** Provides correct command syntax and examples for Git Bash, CMD, and PowerShell.
  * **Context-Aware Answers:** Uses a RAG model to ensure answers are grounded in a curated knowledge base of commands, preventing incorrect or "hallucinated" responses.
  * **Simple API:** A clean and simple API for easy integration into various frontends.

-----

### 3. System Architecture (RAG Pipeline)

The core of ShellSage is its RAG pipeline, which ensures accurate, fact-based responses.

1.  **Data Ingestion & Processing:**

      * A collection of documents (JSON, CSV, or Markdown files) contains commands, descriptions, flags, and examples for each shell.
      * A script reads, cleans, and chunks this data into manageable pieces for processing.

2.  **Vectorization & Indexing:**

      * Each chunk of data is converted into a numerical vector (embedding) using a sentence-transformer model like `all-MiniLM-L6-v2`.
      * These vectors are stored and indexed in a **vector database** (e.g., ChromaDB or FAISS) for efficient similarity searching.

3.  **Retrieval & Generation (The Chatbot Logic):**

      * **Query:** A user submits a query (e.g., "how to see all running processes").
      * **Retrieval:** The query is vectorized, and the vector database finds the most relevant command documents based on semantic similarity.
      * **Augmentation:** The retrieved documents (the "context") are combined with the original query into a detailed prompt for a Large Language Model (LLM).
      * **Generation:** The LLM (e.g., Gemini or an open-source model) receives the augmented prompt and generates a concise, human-readable answer based *only* on the context provided.

-----

### 4. Technology Stack

  * **Backend:** Python
  * **AI/ML Framework:** **LangChain** or **LlamaIndex** (to orchestrate the RAG pipeline).
  * **LLM & Embeddings:** **Google Gemini API** / **Hugging Face Transformers**.
  * **Vector Database:** **ChromaDB** (easy setup) or **FAISS** (high performance).
  * **API Framework:** **FastAPI** (modern, fast, and provides automatic API docs).
  * **Web Frontend (Phase 1):** **Streamlit** (for rapid prototyping) or a **React/Vue.js** single-page application.

-----

### 5. Project Structure

A well-organized folder structure is key for future expansion.

```
/shellsage/
|
├── database/
|   ├── raw/                 # Raw command data (e.g., text files, web scrapes)
|   └── processed/           # Cleaned & structured data (e.g., commands.json)
|
├── scripts/
|   └── ingest.py            # Script to process data and build the vector DB
|
├── src/
|   ├── core/
|   |   └── rag_pipeline.py  # Core logic for the RAG chain
|   ├── api/
|   |   └── main.py          # FastAPI application and endpoints
|   └── web/
|       └── app.py           # Streamlit app (if used for MVP)
|
├── .env                     # Environment variables (API keys, etc.)
├── requirements.txt         # Python dependencies
└── README.md                # Project overview and setup instructions
```

-----

### 6. Setup and Installation Guide

1.  **Prerequisites:**

      * Python 3.9+
      * Git

2.  **Clone the Repository:**

    ```bash
    git clone <your-repo-url>
    cd shellsage
    ```

3.  **Create a Virtual Environment:**

    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

4.  **Install Dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

5.  **Set Up Environment Variables:**

      * Create a `.env` file in the root directory.
      * Add your LLM API key:
        ```
        GOOGLE_API_KEY="your_api_key_here"
        ```

6.  **Build the Vector Database:**

      * Run the ingestion script to process your command data and create the local vector store.

    <!-- end list -->

    ```bash
    python scripts/ingest.py
    ```

7.  **Run the Backend API:**

    ```bash
    uvicorn src.api.main:app --reload
    ```

    The API will now be running locally, typically at `http://127.0.0.1:8000`.

-----

### 7. API Endpoints

This is the contract for how your web frontend will talk to the backend.

#### `POST /api/ask`

This endpoint receives a user's query and returns the AI-generated answer.

  * **Request Body:**

    ```json
    {
      "query": "how do I list files sorted by size in linux?",
      "platform_filter": ["Git Bash"] // Optional: filter for specific shells
    }
    ```

  * **Success Response (200 OK):**

    ```json
    {
      "question": "how do I list files sorted by size in linux?",
      "answer": "In Git Bash, you can list files sorted by size using the `ls -lhS` command. The `-l` provides details, `-h` makes file sizes human-readable (e.g., KB, MB), and `-S` sorts by size (largest first).",
      "source_commands": [
        {
          "command": "ls -lhS",
          "platform": "Git Bash",
          "description": "Lists files in a detailed, human-readable format, sorted by size."
        }
      ]
    }
    ```

-----

### 8. Development Roadmap 🚀

This roadmap outlines the planned evolution of the project.

#### Phase 1: Web Application (MVP)

  * **Goal:** Create a functional web-based interface for the chatbot.
  * **Tasks:**
    1.  Implement the core RAG pipeline in Python.
    2.  Develop the FastAPI backend with the `/api/ask` endpoint.
    3.  Build a simple frontend using Streamlit or a basic HTML/CSS/JS page that calls the API.
    4.  Deploy the application to a service like Vercel or Heroku.

#### Phase 2: Browser Extension

  * **Goal:** Allow users to access ShellSage from any webpage.
  * **Tasks:**
    1.  Develop a browser extension (e.g., for Chrome/Firefox).
    2.  The extension's popup window will contain the chat interface.
    3.  The extension will make secure API calls to the deployed backend.
    4.  Add a feature to copy command answers to the clipboard with one click.

#### Phase 3: Desktop Application

  * **Goal:** A powerful, native-feel desktop tool for developers.
  * **Tasks:**
    1.  Build a cross-platform desktop app using a framework like **Electron** or **Tauri**.
    2.  The app will wrap the web interface or interact directly with the API.
    3.  Integrate features like chat history, saving favorite commands, and keyboard shortcuts.