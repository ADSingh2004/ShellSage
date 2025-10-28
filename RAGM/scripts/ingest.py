"""
Data Ingestion Script for ShellSage

This script processes the all_commands.json data and builds the vector database
for the RAG pipeline using ChromaDB.
"""

import os
import json
from pathlib import Path
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer


def load_processed_data():
    """Load processed command data from all_commands_cleanerr.json."""
    data_path = Path(__file__).parent.parent / "database" / "processed" / "all_commands_cleanerr.json"
    print(f"📂 Loading data from: {data_path}")
    
    if not data_path.exists():
        raise FileNotFoundError(f"Data file not found at {data_path}")
    
    with open(data_path, 'r', encoding='utf-8') as f:
        commands = json.load(f)
    
    print(f"✅ Loaded {len(commands)} commands")
    return commands


def prepare_documents(commands):
    """
    Prepare command data for vector database ingestion.
    Creates document text, metadata, and IDs for each command.
    """
    print("🔧 Preparing documents for vectorization...")
    
    documents = []
    metadatas = []
    ids = []
    
    for idx, cmd in enumerate(commands):
        # Create a rich text representation of the command
        doc_text = f"Command: {cmd.get('command', 'N/A')}\n"
        doc_text += f"Description: {cmd.get('description', 'N/A')}\n"
        doc_text += f"Platform: {cmd.get('platform', 'N/A')}\n"
        
        if cmd.get('example'):
            doc_text += f"Example: {cmd.get('example', 'N/A')}\n"
        
        if cmd.get('flags') and len(cmd.get('flags', [])) > 0:
            doc_text += f"Flags: {', '.join(cmd.get('flags', []))}\n"
        
        if cmd.get('category'):
            doc_text += f"Category: {cmd.get('category', 'N/A')}"
        
        documents.append(doc_text)
        
        # Store metadata for filtering and retrieval
        metadatas.append({
            "command": cmd.get('command', 'unknown'),
            "platform": cmd.get('platform', 'unknown'),
            "category": cmd.get('category', 'general'),
            "description": cmd.get('description', '')[:500]  # Truncate long descriptions
        })
        
        # Create unique ID for each command
        ids.append(f"cmd_{idx}")
    
    print(f"✅ Prepared {len(documents)} documents")
    return documents, metadatas, ids


def build_vector_database(documents, metadatas, ids):
    """Build and persist the vector database using ChromaDB."""
    print("🚀 Building vector database with ChromaDB...")
    
    # Define the path for the NEW cleaned vector database
    vector_db_path = Path(__file__).parent.parent / "database" / "vector_store_cleaned"
    vector_db_path.mkdir(parents=True, exist_ok=True)
    
    print(f"📍 Vector database location: {vector_db_path}")
    print(f"   (Separate from original vector_store)")
    
    # Initialize ChromaDB client with persistent storage
    client = chromadb.PersistentClient(path=str(vector_db_path))
    
    # Delete existing collection if it exists (for fresh start)
    try:
        client.delete_collection(name="shellsage_commands")
        print("🗑️  Deleted existing collection")
    except:
        pass
    
    # Create a new collection
    collection = client.create_collection(
        name="shellsage_commands",
        metadata={"description": "Cleaned command line commands for Git Bash, CMD, and PowerShell"}
    )
    
    # Add documents to the collection in batches (ChromaDB has limits)
    batch_size = 5000
    total_batches = (len(documents) + batch_size - 1) // batch_size
    
    print(f"📦 Adding documents in {total_batches} batches...")
    
    for i in range(0, len(documents), batch_size):
        batch_docs = documents[i:i + batch_size]
        batch_metas = metadatas[i:i + batch_size]
        batch_ids = ids[i:i + batch_size]
        
        collection.add(
            documents=batch_docs,
            metadatas=batch_metas,
            ids=batch_ids
        )
        
        batch_num = (i // batch_size) + 1
        print(f"  ✓ Batch {batch_num}/{total_batches} added ({len(batch_docs)} documents)")
    
    print(f"✅ Vector database built successfully!")
    print(f"   Total documents: {collection.count()}")
    print(f"   Location: {vector_db_path}")
    
    return collection


def test_vector_database(collection):
    """Test the vector database with a sample query."""
    print("\n🧪 Testing vector database with sample queries...")
    
    test_queries = [
        "how to list files",
        "copy files command",
        "git commit changes"
    ]
    
    for query in test_queries:
        results = collection.query(
            query_texts=[query],
            n_results=3
        )
        
        print(f"\n📝 Query: '{query}'")
        print("   Top 3 results:")
        for i, (doc, meta) in enumerate(zip(results['documents'][0], results['metadatas'][0]), 1):
            print(f"   {i}. {meta['command']} ({meta['platform']})")
            print(f"      {meta['description'][:80]}...")


def main():
    """Main execution function."""
    print("=" * 60)
    print("🐚 ShellSage Data Ingestion Pipeline")
    print("=" * 60)
    
    try:
        # Step 1: Load processed data
        commands = load_processed_data()
        
        # Step 2: Prepare documents for vectorization
        documents, metadatas, ids = prepare_documents(commands)
        
        # Step 3: Build vector database
        collection = build_vector_database(documents, metadatas, ids)
        
        # Step 4: Test the database
        test_vector_database(collection)
        
        print("\n" + "=" * 60)
        print("✅ Data ingestion complete!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error during ingestion: {e}")
        raise


if __name__ == "__main__":
    main()
