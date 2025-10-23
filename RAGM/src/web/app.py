"""
Streamlit Web Application for ShellSage

This module provides a simple web interface for the ShellSage chatbot.
"""

import streamlit as st
import requests
from typing import Optional

# Configure Streamlit page
st.set_page_config(
    page_title="ShellSage - Command Line Assistant",
    page_icon="🐚",
    layout="wide"
)

# API endpoint configuration
API_URL = "http://localhost:8000/api/ask"


def query_api(query: str, platform_filter: Optional[list] = None) -> dict:
    """
    Send a query to the ShellSage API.
    
    Args:
        query: User's natural language query
        platform_filter: Optional list of platforms to filter by
        
    Returns:
        API response dictionary
    """
    payload = {"query": query}
    if platform_filter:
        payload["platform_filter"] = platform_filter
    
    try:
        response = requests.post(API_URL, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to API: {e}")
        return None


def main():
    """Main Streamlit application."""
    
    # Header
    st.title("🐚 ShellSage")
    st.markdown("### Your AI-powered Command Line Assistant")
    st.markdown("Ask questions about Git Bash, CMD, and PowerShell commands in natural language.")
    
    # Sidebar for platform filtering
    st.sidebar.header("Settings")
    platforms = st.sidebar.multiselect(
        "Filter by platform:",
        ["Git Bash", "CMD", "PowerShell"],
        default=[]
    )
    
    # Main query input
    st.markdown("---")
    query = st.text_input(
        "Ask your question:",
        placeholder="e.g., How do I list files sorted by size?"
    )
    
    if st.button("Get Answer", type="primary"):
        if query:
            with st.spinner("Thinking..."):
                result = query_api(query, platforms if platforms else None)
                
                if result:
                    # Display answer
                    st.markdown("### Answer:")
                    st.success(result.get("answer", "No answer available"))
                    
                    # Display source commands
                    if result.get("source_commands"):
                        st.markdown("### Source Commands:")
                        for cmd in result["source_commands"]:
                            with st.expander(f"📝 {cmd['platform']}: `{cmd['command']}`"):
                                st.write(cmd["description"])
        else:
            st.warning("Please enter a question!")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: gray;'>"
        "ShellSage v1.0.0 | Built with ❤️ using RAG"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
