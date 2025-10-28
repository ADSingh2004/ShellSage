"""
Quick evaluation script for cleaned database
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.rag_pipeline import RAGPipeline
import os
from dotenv import load_dotenv

# Load environment
load_dotenv(Path(__file__).parent.parent / ".env")

# Initialize with cleaned database
vector_db_path = Path(__file__).parent.parent / "database" / "vector_store_cleaned"
pipeline = RAGPipeline(
    vector_db_path=str(vector_db_path),
    api_key=os.getenv("GOOGLE_API_KEY")
)

# Quick test queries
test_queries = [
    "how to list files in a directory",
    "how to copy files",
    "how to commit changes in git",
]

print("=" * 70)
print("QUICK EVALUATION - Cleaned Database")
print(f"Database: {vector_db_path}")
print(f"Total documents: {pipeline.collection.count()}")
print("=" * 70)

for i, query in enumerate(test_queries, 1):
    print(f"\n[{i}/{len(test_queries)}] Query: {query}")
    
    # Get relevant docs
    relevant_docs = pipeline.retrieve_relevant_commands(query, top_k=5)
    
    print(f"  Retrieved {len(relevant_docs)} commands:")
    for j, doc in enumerate(relevant_docs[:3], 1):
        print(f"    {j}. {doc['command']} ({doc['platform']})")
        print(f"       Distance: {doc.get('distance', 0):.4f}")

print("\n" + "=" * 70)
print("✅ Quick evaluation complete!")
print("=" * 70)
