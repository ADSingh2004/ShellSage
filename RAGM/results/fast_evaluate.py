"""
Fast evaluation script for cleaned database - focuses on retrieval metrics
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.rag_pipeline import RAGPipeline
import os
from dotenv import load_dotenv
import time
import json
from datetime import datetime

# Load environment
load_dotenv(Path(__file__).parent.parent / ".env")

# Test queries with ground truth
TEST_QUERIES = [
    {
        "query": "how to list files in a directory",
        "category": "File Operations",
        "expected_commands": ["DIR", "dir", "ls", "Get-ChildItem"],
        "expected_platforms": ["CMD", "Bash", "PowerShell"]
    },
    {
        "query": "how to change directory",
        "category": "Navigation",
        "expected_commands": ["cd", "chdir", "Set-Location"],
        "expected_platforms": ["CMD", "Bash", "PowerShell", "Git Bash"]
    },
    {
        "query": "how to copy files",
        "category": "File Operations",
        "expected_commands": ["COPY", "cp", "xcopy", "Copy-Item", "robocopy"],
        "expected_platforms": ["CMD", "Bash", "PowerShell"]
    },
    {
        "query": "how to delete a file",
        "category": "File Operations",
        "expected_commands": ["DEL", "rm", "Remove-Item", "erase"],
        "expected_platforms": ["CMD", "Bash", "PowerShell"]
    },
    {
        "query": "how to find text in files",
        "category": "Search",
        "expected_commands": ["FINDSTR", "grep", "Select-String", "find"],
        "expected_platforms": ["CMD", "Bash", "PowerShell"]
    },
    {
        "query": "how to see running processes",
        "category": "System",
        "expected_commands": ["tasklist", "ps", "Get-Process"],
        "expected_platforms": ["CMD", "Bash", "PowerShell"]
    },
    {
        "query": "how to commit changes in git",
        "category": "Version Control",
        "expected_commands": ["git commit", "commit"],
        "expected_platforms": ["Git Bash", "CMD", "PowerShell", "Bash"]
    },
    {
        "query": "how to create a new directory",
        "category": "File Operations",
        "expected_commands": ["MKDIR", "mkdir", "md", "New-Item"],
        "expected_platforms": ["CMD", "Bash", "PowerShell"]
    },
    {
        "query": "how to display file contents",
        "category": "File Operations",
        "expected_commands": ["TYPE", "cat", "Get-Content", "more"],
        "expected_platforms": ["CMD", "Bash", "PowerShell"]
    },
    {
        "query": "how to check disk space",
        "category": "System",
        "expected_commands": ["df", "du", "Get-PSDrive", "fsutil"],
        "expected_platforms": ["Bash", "PowerShell", "CMD"]
    },
    {
        "query": "how to move files",
        "category": "File Operations",
        "expected_commands": ["MOVE", "mv", "Move-Item"],
        "expected_platforms": ["CMD", "Bash", "PowerShell"]
    },
    {
        "query": "how to search for files",
        "category": "Search",
        "expected_commands": ["dir", "find", "Get-ChildItem", "where"],
        "expected_platforms": ["CMD", "Bash", "PowerShell"]
    }
]

def calculate_precision_at_k(retrieved_commands, expected_commands, k):
    """Calculate Precision@K"""
    retrieved_k = retrieved_commands[:k]
    relevant_count = sum(1 for cmd in retrieved_k 
                        if any(exp.lower() in cmd.lower() for exp in expected_commands))
    return relevant_count / k if k > 0 else 0

def calculate_recall_at_k(retrieved_commands, expected_commands, k):
    """Calculate Recall@K"""
    retrieved_k = retrieved_commands[:k]
    relevant_in_retrieved = sum(1 for cmd in retrieved_k 
                               if any(exp.lower() in cmd.lower() for exp in expected_commands))
    return relevant_in_retrieved / len(expected_commands) if expected_commands else 0

def calculate_mrr(retrieved_commands, expected_commands):
    """Calculate Mean Reciprocal Rank"""
    for idx, cmd in enumerate(retrieved_commands, 1):
        if any(exp.lower() in cmd.lower() for exp in expected_commands):
            return 1.0 / idx
    return 0.0

def evaluate_query(pipeline, test_case, k=5):
    """Evaluate a single query"""
    query = test_case["query"]
    expected_commands = test_case["expected_commands"]
    
    # Measure retrieval time
    start_time = time.time()
    relevant_docs = pipeline.retrieve_relevant_commands(query, top_k=k)
    retrieval_time = (time.time() - start_time) * 1000  # ms
    
    # Extract retrieved command names
    retrieved_commands = [doc['command'] for doc in relevant_docs]
    
    # Calculate metrics
    precision_1 = calculate_precision_at_k(retrieved_commands, expected_commands, 1)
    precision_3 = calculate_precision_at_k(retrieved_commands, expected_commands, 3)
    precision_5 = calculate_precision_at_k(retrieved_commands, expected_commands, k)
    
    recall_1 = calculate_recall_at_k(retrieved_commands, expected_commands, 1)
    recall_3 = calculate_recall_at_k(retrieved_commands, expected_commands, 3)
    recall_5 = calculate_recall_at_k(retrieved_commands, expected_commands, k)
    
    mrr = calculate_mrr(retrieved_commands, expected_commands)
    
    # Calculate F1 Score
    f1_score = 0
    if precision_5 + recall_5 > 0:
        f1_score = 2 * (precision_5 * recall_5) / (precision_5 + recall_5)
    
    return {
        "query": query,
        "category": test_case["category"],
        "retrieval_time_ms": retrieval_time,
        "precision_1": precision_1,
        "precision_3": precision_3,
        "precision_5": precision_5,
        "recall_1": recall_1,
        "recall_3": recall_3,
        "recall_5": recall_5,
        "mrr": mrr,
        "f1_score": f1_score,
        "retrieved_commands": retrieved_commands[:5],
        "distances": [doc.get('distance', 0) for doc in relevant_docs[:5]]
    }

def main():
    # Initialize pipeline
    vector_db_path = Path(__file__).parent.parent / "database" / "vector_store_cleaned"
    print("=" * 70)
    print("🔍 FAST EVALUATION - Cleaned Database")
    print("=" * 70)
    print(f"Database: {vector_db_path}")
    
    pipeline = RAGPipeline(
        vector_db_path=str(vector_db_path),
        api_key=os.getenv("GOOGLE_API_KEY")
    )
    
    print(f"Total documents: {pipeline.collection.count()}")
    print(f"Total test queries: {len(TEST_QUERIES)}\n")
    
    # Evaluate all queries
    results = []
    category_results = {}
    
    for i, test_case in enumerate(TEST_QUERIES, 1):
        print(f"[{i}/{len(TEST_QUERIES)}] Testing: {test_case['query']}")
        result = evaluate_query(pipeline, test_case)
        results.append(result)
        
        # Group by category
        category = result['category']
        if category not in category_results:
            category_results[category] = []
        category_results[category].append(result)
    
    # Calculate overall metrics
    avg_precision_1 = sum(r['precision_1'] for r in results) / len(results)
    avg_precision_3 = sum(r['precision_3'] for r in results) / len(results)
    avg_precision_5 = sum(r['precision_5'] for r in results) / len(results)
    
    avg_recall_1 = sum(r['recall_1'] for r in results) / len(results)
    avg_recall_3 = sum(r['recall_3'] for r in results) / len(results)
    avg_recall_5 = sum(r['recall_5'] for r in results) / len(results)
    
    avg_mrr = sum(r['mrr'] for r in results) / len(results)
    avg_f1 = sum(r['f1_score'] for r in results) / len(results)
    avg_retrieval_time = sum(r['retrieval_time_ms'] for r in results) / len(results)
    
    # Print results
    print("\n" + "=" * 70)
    print("📊 OVERALL RESULTS")
    print("=" * 70)
    print(f"Average Precision@1: {avg_precision_1:.4f} ({avg_precision_1*100:.2f}%)")
    print(f"Average Precision@3: {avg_precision_3:.4f} ({avg_precision_3*100:.2f}%)")
    print(f"Average Precision@5: {avg_precision_5:.4f} ({avg_precision_5*100:.2f}%)")
    print(f"\nAverage Recall@1: {avg_recall_1:.4f} ({avg_recall_1*100:.2f}%)")
    print(f"Average Recall@3: {avg_recall_3:.4f} ({avg_recall_3*100:.2f}%)")
    print(f"Average Recall@5: {avg_recall_5:.4f} ({avg_recall_5*100:.2f}%)")
    print(f"\nAverage F1 Score: {avg_f1:.4f} ({avg_f1*100:.2f}%)")
    print(f"Mean Reciprocal Rank: {avg_mrr:.4f}")
    print(f"Average Retrieval Time: {avg_retrieval_time:.2f} ms")
    
    # Category-wise results
    print("\n" + "=" * 70)
    print("📁 CATEGORY-WISE RESULTS")
    print("=" * 70)
    for category, cat_results in category_results.items():
        cat_p5 = sum(r['precision_5'] for r in cat_results) / len(cat_results)
        cat_r5 = sum(r['recall_5'] for r in cat_results) / len(cat_results)
        cat_mrr = sum(r['mrr'] for r in cat_results) / len(cat_results)
        cat_f1 = sum(r['f1_score'] for r in cat_results) / len(cat_results)
        
        print(f"\n{category}:")
        print(f"  Queries: {len(cat_results)}")
        print(f"  Precision@5: {cat_p5:.4f} ({cat_p5*100:.2f}%)")
        print(f"  Recall@5: {cat_r5:.4f} ({cat_r5*100:.2f}%)")
        print(f"  F1 Score: {cat_f1:.4f} ({cat_f1*100:.2f}%)")
        print(f"  MRR: {cat_mrr:.4f}")
    
    # Save results
    output_data = {
        "evaluation_date": datetime.now().isoformat(),
        "database": "vector_store_cleaned",
        "total_documents": pipeline.collection.count(),
        "total_queries": len(TEST_QUERIES),
        "overall_metrics": {
            "precision_1": avg_precision_1,
            "precision_3": avg_precision_3,
            "precision_5": avg_precision_5,
            "recall_1": avg_recall_1,
            "recall_3": avg_recall_3,
            "recall_5": avg_recall_5,
            "f1_score": avg_f1,
            "mrr": avg_mrr,
            "avg_retrieval_time_ms": avg_retrieval_time
        },
        "category_results": {},
        "detailed_results": results
    }
    
    for category, cat_results in category_results.items():
        output_data["category_results"][category] = {
            "queries": len(cat_results),
            "precision_5": sum(r['precision_5'] for r in cat_results) / len(cat_results),
            "recall_5": sum(r['recall_5'] for r in cat_results) / len(cat_results),
            "f1_score": sum(r['f1_score'] for r in cat_results) / len(cat_results),
            "mrr": sum(r['mrr'] for r in cat_results) / len(cat_results)
        }
    
    output_file = Path(__file__).parent / "evaluation_results_cleaned.json"
    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2)
    
    print("\n" + "=" * 70)
    print(f"✅ Results saved to: {output_file}")
    print("=" * 70)

if __name__ == "__main__":
    main()
