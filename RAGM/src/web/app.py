"""
Streamlit Web Application for ShellSage

This module provides a simple web interface for the ShellSage chatbot.
"""

import streamlit as st
import requests
from typing import Optional
import sys
from pathlib import Path

# Configure Streamlit page
st.set_page_config(
    page_title="ShellSage - Command Line Assistant",
    page_icon="🐚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Add parent directory to path for direct model access
sys.path.append(str(Path(__file__).parent.parent.parent))

# API endpoint configuration
API_URL = "http://localhost:8000/api/ask"


def query_api(query: str, platform_filter: Optional[list] = None, api_url: str = API_URL) -> dict:
    """
    Send a query to the ShellSage API.
    
    Args:
        query: User's natural language query
        platform_filter: Optional list of platforms to filter by
        api_url: API endpoint URL
        
    Returns:
        API response dictionary
    """
    payload = {"query": query}
    if platform_filter:
        payload["platform_filter"] = platform_filter
    
    try:
        response = requests.post(api_url, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        st.error("⏱️ Request timed out. The API might be processing a complex query.")
        return None
    except requests.exceptions.ConnectionError:
        st.error("🔌 Cannot connect to API. Make sure the server is running.")
        return None
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Error connecting to API: {e}")
        return None


@st.cache_resource
def get_rag_pipeline():
    """Initialize and cache the RAG pipeline for direct model access."""
    try:
        # Fix import path - add project root to sys.path
        import sys
        import os
        from pathlib import Path
        
        # Get the absolute path to project root (RAGM directory)
        current_file = Path(__file__).resolve()
        project_root = current_file.parent.parent.parent
        
        # Add to sys.path if not already there
        project_root_str = str(project_root)
        if project_root_str not in sys.path:
            sys.path.insert(0, project_root_str)
        
        # Also add the RAGM directory explicitly
        ragm_path = "/workspaces/RAG_MODELS/RAGM"
        if ragm_path not in sys.path:
            sys.path.insert(0, ragm_path)
        
        # Now import from the correct location
        from src.core.rag_pipeline import RAGPipeline
        from dotenv import load_dotenv
        
        # Load environment variables
        env_path = os.path.join(ragm_path, ".env")
        load_dotenv(env_path)
        
        # Initialize pipeline with cleaned vector database
        vector_db_path = os.path.join(ragm_path, "database", "vector_store_cleaned")
        pipeline = RAGPipeline(
            vector_db_path=vector_db_path,
            api_key=os.getenv("GOOGLE_API_KEY")
        )
        return pipeline
    except Exception as e:
        st.error(f"Failed to initialize RAG pipeline: {e}")
        import traceback
        st.error(f"Traceback: {traceback.format_exc()}")
        return None


def query_direct(query: str, platform_filter: Optional[list] = None, top_k: int = 5) -> dict:
    """
    Query the RAG model directly without API.
    
    Args:
        query: User's natural language query
        platform_filter: Optional list of platforms to filter by
        top_k: Number of results to retrieve
        
    Returns:
        Response dictionary
    """
    pipeline = get_rag_pipeline()
    if not pipeline:
        st.error("RAG pipeline not available. Please use API mode.")
        return None
    
    try:
        result = pipeline.ask(query, platform_filter)
        return result
    except Exception as e:
        st.error(f"Error querying model: {e}")
        return None


def main():
    """Main Streamlit application."""
    
    # Header with custom styling
    st.markdown("""
        <style>
        .big-font {
            font-size:50px !important;
            font-weight: bold;
        }
        .stButton>button {
            width: 100%;
        }
        </style>
        """, unsafe_allow_html=True)
    
    # Header
    col1, col2 = st.columns([1, 5])
    with col1:
        st.markdown("# 🐚")
    with col2:
        st.markdown("# ShellSage")
        st.markdown("#### Your AI-powered Command Line Assistant")
    
    st.markdown("Ask questions about **Git Bash**, **CMD**, and **PowerShell** commands in natural language.")
    st.markdown("---")
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Connection mode
        st.subheader("Connection Mode")
        use_api = st.radio(
            "How to connect:",
            ["API Server", "Direct Model"],
            help="API Server: Connect to running API. Direct Model: Use model directly (slower but no server needed)"
        )
        
        # Platform filtering
        st.subheader("Platform Filter")
        platforms = st.multiselect(
            "Filter by platform:",
            ["Git Bash", "CMD", "PowerShell", "Bash"],
            default=[],
            help="Leave empty to search all platforms"
        )
        
        # Advanced settings
        with st.expander("🔧 Advanced Settings"):
            api_url = st.text_input(
                "API URL:",
                value=API_URL,
                help="Custom API endpoint URL"
            )
            top_k = st.slider(
                "Number of results:",
                min_value=3,
                max_value=10,
                value=5,
                help="Number of similar commands to retrieve"
            )
        
        # Status indicators
        st.markdown("---")
        st.subheader("📊 Status")
        
        # Check API status
        if use_api == "API Server":
            try:
                response = requests.get(f"{api_url.rstrip('/api/ask')}/", timeout=2)
                if response.status_code == 200:
                    st.success("✅ API Connected")
                    data = response.json()
                    if data.get("rag_pipeline_status") == "initialized":
                        st.info("🧠 RAG Model: Active")
                else:
                    st.error("❌ API Not Connected")
            except:
                st.error("❌ API Not Available")
                st.warning("Start server: `cd src/api && uvicorn main:app --port 8000`")
        else:
            st.info("🔗 Direct Model Mode")
    
    # Main content area
    st.markdown("### 💬 Ask Your Question")
    
    # Example queries
    st.markdown("**Try these examples:**")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("📁 List files"):
            st.session_state.query = "How do I list files in a directory?"
    with col2:
        if st.button("🔍 Find files"):
            st.session_state.query = "How to find a file by name?"
    with col3:
        if st.button("💾 Git commit"):
            st.session_state.query = "How do I commit changes in git?"
    
    # Query input
    query = st.text_area(
        "Your question:",
        value=st.session_state.get("query", ""),
        placeholder="e.g., How do I list files sorted by size?",
        height=100,
        key="query_input"
    )
    
    # Submit button
    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        submit_button = st.button("🚀 Get Answer", type="primary", use_container_width=True)
    
    # Process query
    if submit_button and query:
        with st.spinner("🤔 Thinking..."):
            if use_api == "API Server":
                result = query_api(query, platforms if platforms else None, api_url)
            else:
                result = query_direct(query, platforms if platforms else None, top_k)
            
            if result:
                # Display answer
                st.markdown("---")
                st.markdown("### 💡 Answer")
                st.markdown(result.get("answer", "No answer available"))
                
                # Display source commands
                if result.get("source_commands"):
                    st.markdown("---")
                    st.markdown(f"### 📚 Source Commands ({len(result['source_commands'])})")
                    
                    for i, cmd in enumerate(result["source_commands"], 1):
                        with st.expander(f"**{i}. {cmd['platform']}:** `{cmd['command']}`", expanded=(i==1)):
                            st.markdown(f"**Description:** {cmd['description']}")
                            st.code(cmd['command'], language="bash")
                
                # Feedback section
                st.markdown("---")
                st.markdown("### 📝 Was this helpful?")
                col1, col2, col3 = st.columns([1, 1, 4])
                with col1:
                    if st.button("👍 Yes"):
                        st.success("Thanks for your feedback!")
                with col2:
                    if st.button("👎 No"):
                        st.info("We'll work on improving!")
    
    elif submit_button:
        st.warning("⚠️ Please enter a question!")
    
    # Footer
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; color: gray; padding: 20px;'>
            <p><strong>ShellSage v1.0.0</strong> | Built with ❤️ using RAG</p>
            <p>📊 33,819 commands indexed | 🤖 Powered by Gemini AI</p>
            <p style='font-size: 12px;'>Made by Aditya Singh</p>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
