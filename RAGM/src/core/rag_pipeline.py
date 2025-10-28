"""
RAG Pipeline Core Logic

This module implements the core Retrieval-Augmented Generation pipeline
for ShellSage.
"""

from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
import google.generativeai as genai
import os
from pathlib import Path


class RAGPipeline:
    """Core RAG pipeline for command retrieval and answer generation."""
    
    def __init__(self, vector_db_path: str, model_name: str = "all-MiniLM-L6-v2", api_key: Optional[str] = None):
        """
        Initialize the RAG pipeline.
        
        Args:
            vector_db_path: Path to the vector database
            model_name: Name of the embedding model to use
            api_key: Google Gemini API key (optional, will use env var if not provided)
        """
        self.vector_db_path = vector_db_path
        self.model_name = model_name
        
        # Initialize ChromaDB client
        print(f"📂 Connecting to vector database at: {vector_db_path}")
        self.client = chromadb.PersistentClient(path=str(vector_db_path))
        
        # Get the collection
        try:
            self.collection = self.client.get_collection(name="shellsage_commands")
            print(f"✅ Connected to collection with {self.collection.count()} documents")
        except Exception as e:
            raise Exception(f"Failed to connect to vector database: {e}")
        
        # Initialize Gemini API
        gemini_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not gemini_key:
            print("⚠️  Warning: No Gemini API key found. Using basic retrieval mode only.")
            self.llm = None
        else:
            genai.configure(api_key=gemini_key)
            self.llm = genai.GenerativeModel('gemini-2.0-flash')
            print("✅ Gemini API initialized")
    
    def retrieve_relevant_commands(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Retrieve the most relevant commands for a given query.
        
        Args:
            query: User's natural language query
            top_k: Number of top results to retrieve
            
        Returns:
            List of relevant command documents
        """
        # Query the vector database
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        # Format the results
        relevant_docs = []
        if results['metadatas'] and len(results['metadatas']) > 0:
            for i, metadata in enumerate(results['metadatas'][0]):
                doc = {
                    'command': metadata.get('command', ''),
                    'description': metadata.get('description', ''),
                    'platform': metadata.get('platform', ''),
                    'example': metadata.get('example', ''),
                    'flags': metadata.get('flags', ''),
                    'category': metadata.get('category', ''),
                    'document': results['documents'][0][i] if results['documents'] else '',
                    'distance': results['distances'][0][i] if results.get('distances') else 0
                }
                relevant_docs.append(doc)
        
        return relevant_docs
    
    def generate_answer(self, query: str, context: List[Dict]) -> Dict:
        """
        Generate an answer using the LLM based on retrieved context.
        
        Args:
            query: User's original query
            context: Retrieved command documents
            
        Returns:
            Dictionary containing the answer and source commands
        """
        if not context:
            return {
                "question": query,
                "answer": "I couldn't find any relevant commands for your query. Please try rephrasing your question.",
                "source_commands": []
            }
        
        # If no LLM is available, return basic retrieval results
        if not self.llm:
            answer = f"Here are the most relevant commands I found:\n\n"
            for i, doc in enumerate(context[:3], 1):
                answer += f"{i}. **{doc['command']}** ({doc['platform']})\n"
                answer += f"   {doc['description']}\n"
                if doc['example']:
                    answer += f"   Example: `{doc['example']}`\n"
                answer += "\n"
            
            return {
                "question": query,
                "answer": answer,
                "source_commands": [
                    {
                        "command": doc['command'],
                        "platform": doc['platform'],
                        "description": doc['description']
                    }
                    for doc in context[:5]
                ]
            }
        
        # Build context for LLM
        context_text = "Here are the relevant commands from the knowledge base:\n\n"
        for i, doc in enumerate(context, 1):
            context_text += f"{i}. Command: {doc['command']}\n"
            context_text += f"   Platform: {doc['platform']}\n"
            context_text += f"   Description: {doc['description']}\n"
            if doc['example']:
                context_text += f"   Example: {doc['example']}\n"
            context_text += "\n"
        
        # Create the prompt
        prompt = f"""You are ShellSage, an AI assistant specialized in command-line interfaces (Git Bash, Windows CMD, and PowerShell).

User Question: {query}

{context_text}

Based on the above commands from the knowledge base, provide a clear, concise, and accurate answer to the user's question. 

Guidelines:
1. Focus on the most relevant command(s) from the context provided
2. Explain what the command does and how to use it
3. Include practical examples if available
4. If multiple platforms have similar commands, mention the differences
5. Keep your answer concise but informative
6. Use markdown formatting for better readability

Answer:"""
        
        try:
            # Generate response using Gemini
            response = self.llm.generate_content(prompt)
            answer = response.text
        except Exception as e:
            print(f"⚠️  LLM generation failed: {e}")
            # Fallback to basic retrieval
            answer = f"Here are the most relevant commands:\n\n"
            for doc in context[:3]:
                answer += f"**{doc['command']}** ({doc['platform']}): {doc['description']}\n\n"
        
        return {
            "question": query,
            "answer": answer,
            "source_commands": [
                {
                    "command": doc['command'],
                    "platform": doc['platform'],
                    "description": doc['description']
                }
                for doc in context[:5]
            ]
        }
    
    def ask(self, query: str, platform_filter: Optional[List[str]] = None) -> Dict:
        """
        Main method to process a query and return an answer.
        
        Args:
            query: User's natural language query
            platform_filter: Optional list of platforms to filter by
            
        Returns:
            Dictionary with question, answer, and source commands
        """
        # Retrieve relevant commands
        relevant_docs = self.retrieve_relevant_commands(query)
        
        # Apply platform filter if provided
        if platform_filter:
            relevant_docs = [
                doc for doc in relevant_docs 
                if doc.get("platform") in platform_filter
            ]
        
        # Generate answer
        result = self.generate_answer(query, relevant_docs)
        
        return result
