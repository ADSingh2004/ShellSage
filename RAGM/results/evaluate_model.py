"""
RAG Model Evaluation Script for ShellSage

This script evaluates the RAG model's accuracy using various metrics:
1. Retrieval Accuracy (Precision@K, Recall@K, MRR)
2. Answer Quality (Relevance, Completeness)
3. Latency and Performance
"""

import sys
import os
from pathlib import Path
import time
import json
from typing import List, Dict, Tuple
import statistics

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))
from src.core.rag_pipeline import RAGPipeline

# Test queries with ground truth expected commands/platforms
TEST_QUERIES = [
    {
        "query": "how to list files in a directory",
        "expected_commands": ["ls", "dir", "DIR", "Get-ChildItem"],
        "expected_platforms": ["Bash", "CMD", "PowerShell"],
        "category": "file_operations"
    },
    {
        "query": "how to change directory",
        "expected_commands": ["cd", "CD", "Set-Location"],
        "expected_platforms": ["Bash", "CMD", "PowerShell"],
        "category": "navigation"
    },
    {
        "query": "how to copy files",
        "expected_commands": ["cp", "copy", "COPY", "Copy-Item"],
        "expected_platforms": ["Bash", "CMD", "PowerShell"],
        "category": "file_operations"
    },
    {
        "query": "how to delete a file",
        "expected_commands": ["rm", "del", "DEL", "Remove-Item"],
        "expected_platforms": ["Bash", "CMD", "PowerShell"],
        "category": "file_operations"
    },
    {
        "query": "how to find text in files",
        "expected_commands": ["grep", "findstr", "FINDSTR", "Select-String"],
        "expected_platforms": ["Bash", "CMD", "PowerShell"],
        "category": "search"
    },
    {
        "query": "how to see running processes",
        "expected_commands": ["ps", "tasklist", "TASKLIST", "Get-Process"],
        "expected_platforms": ["Bash", "CMD", "PowerShell"],
        "category": "system"
    },
    {
        "query": "how to commit changes in git",
        "expected_commands": ["git"],
        "expected_platforms": ["Git Bash", "Bash"],
        "category": "version_control"
    },
    {
        "query": "how to create a new directory",
        "expected_commands": ["mkdir", "MKDIR", "New-Item"],
        "expected_platforms": ["Bash", "CMD", "PowerShell"],
        "category": "file_operations"
    },
    {
        "query": "how to display file contents",
        "expected_commands": ["cat", "type", "TYPE", "Get-Content"],
        "expected_platforms": ["Bash", "CMD", "PowerShell"],
        "category": "file_operations"
    },
    {
        "query": "how to check disk space",
        "expected_commands": ["df", "fsutil", "Get-PSDrive"],
        "expected_platforms": ["Bash", "CMD", "PowerShell"],
        "category": "system"
    },
    {
        "query": "how to compress files",
        "expected_commands": ["tar", "zip", "compact", "Compress-Archive"],
        "expected_platforms": ["Bash", "CMD", "PowerShell"],
        "category": "file_operations"
    },
    {
        "query": "how to view command history",
        "expected_commands": ["history", "doskey", "Get-History"],
        "expected_platforms": ["Bash", "CMD", "PowerShell"],
        "category": "shell"
    },
]


class RAGEvaluator:
    """Evaluates RAG model performance"""
    
    def __init__(self, rag_pipeline: RAGPipeline):
        self.pipeline = rag_pipeline
        self.results = []
    
    def precision_at_k(self, retrieved: List[str], relevant: List[str], k: int) -> float:
        """Calculate Precision@K"""
        retrieved_k = retrieved[:k]
        relevant_retrieved = sum(1 for item in retrieved_k if any(
            exp.lower() in item.lower() for exp in relevant
        ))
        return relevant_retrieved / k if k > 0 else 0
    
    def recall_at_k(self, retrieved: List[str], relevant: List[str], k: int) -> float:
        """Calculate Recall@K"""
        retrieved_k = retrieved[:k]
        relevant_retrieved = sum(1 for exp in relevant if any(
            exp.lower() in item.lower() for item in retrieved_k
        ))
        return relevant_retrieved / len(relevant) if len(relevant) > 0 else 0
    
    def mean_reciprocal_rank(self, retrieved: List[str], relevant: List[str]) -> float:
        """Calculate Mean Reciprocal Rank (MRR)"""
        for i, item in enumerate(retrieved, 1):
            if any(exp.lower() in item.lower() for exp in relevant):
                return 1.0 / i
        return 0.0
    
    def platform_accuracy(self, retrieved_platforms: List[str], expected_platforms: List[str]) -> float:
        """Calculate platform accuracy"""
        matches = sum(1 for plat in retrieved_platforms if plat in expected_platforms)
        return matches / len(expected_platforms) if len(expected_platforms) > 0 else 0
    
    def evaluate_query(self, test_case: Dict, k: int = 5) -> Dict:
        """Evaluate a single query"""
        query = test_case["query"]
        expected_commands = test_case["expected_commands"]
        expected_platforms = test_case["expected_platforms"]
        
        # Measure retrieval time
        start_time = time.time()
        relevant_docs = self.pipeline.retrieve_relevant_commands(query, top_k=k)
        retrieval_time = time.time() - start_time
        
        # Measure generation time
        start_time = time.time()
        result = self.pipeline.generate_answer(query, relevant_docs)
        generation_time = time.time() - start_time
        
        # Extract retrieved commands and platforms
        retrieved_commands = [doc['command'] for doc in relevant_docs]
        retrieved_platforms = [doc['platform'] for doc in relevant_docs]
        
        # Calculate metrics
        metrics = {
            "query": query,
            "category": test_case["category"],
            "retrieval_time": retrieval_time,
            "generation_time": generation_time,
            "total_time": retrieval_time + generation_time,
            "num_retrieved": len(relevant_docs),
            "precision_at_1": self.precision_at_k(retrieved_commands, expected_commands, 1),
            "precision_at_3": self.precision_at_k(retrieved_commands, expected_commands, 3),
            "precision_at_5": self.precision_at_k(retrieved_commands, expected_commands, 5),
            "recall_at_1": self.recall_at_k(retrieved_commands, expected_commands, 1),
            "recall_at_3": self.recall_at_k(retrieved_commands, expected_commands, 3),
            "recall_at_5": self.recall_at_k(retrieved_commands, expected_commands, 5),
            "mrr": self.mean_reciprocal_rank(retrieved_commands, expected_commands),
            "platform_accuracy": self.platform_accuracy(retrieved_platforms, expected_platforms),
            "retrieved_commands": retrieved_commands[:5],
            "retrieved_platforms": retrieved_platforms[:5],
            "answer_length": len(result.get("answer", "")),
            "has_answer": len(result.get("answer", "")) > 0
        }
        
        return metrics
    
    def evaluate_all(self, test_cases: List[Dict]) -> Dict:
        """Evaluate all test cases"""
        print("="*70)
        print("🔍 EVALUATING RAG MODEL")
        print("="*70)
        print(f"\nTotal test queries: {len(test_cases)}")
        print(f"Evaluating with k=5 (top 5 retrievals)\n")
        
        all_metrics = []
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"[{i}/{len(test_cases)}] Testing: {test_case['query'][:50]}...")
            metrics = self.evaluate_query(test_case)
            all_metrics.append(metrics)
            time.sleep(0.1)  # Small delay to avoid overwhelming the system
        
        # Aggregate results
        aggregated = self.aggregate_metrics(all_metrics)
        
        return {
            "individual_results": all_metrics,
            "aggregated_metrics": aggregated
        }
    
    def aggregate_metrics(self, all_metrics: List[Dict]) -> Dict:
        """Aggregate metrics across all test cases"""
        
        # Calculate averages
        avg_metrics = {
            "precision_at_1": statistics.mean([m["precision_at_1"] for m in all_metrics]),
            "precision_at_3": statistics.mean([m["precision_at_3"] for m in all_metrics]),
            "precision_at_5": statistics.mean([m["precision_at_5"] for m in all_metrics]),
            "recall_at_1": statistics.mean([m["recall_at_1"] for m in all_metrics]),
            "recall_at_3": statistics.mean([m["recall_at_3"] for m in all_metrics]),
            "recall_at_5": statistics.mean([m["recall_at_5"] for m in all_metrics]),
            "mrr": statistics.mean([m["mrr"] for m in all_metrics]),
            "platform_accuracy": statistics.mean([m["platform_accuracy"] for m in all_metrics]),
            "avg_retrieval_time": statistics.mean([m["retrieval_time"] for m in all_metrics]),
            "avg_generation_time": statistics.mean([m["generation_time"] for m in all_metrics]),
            "avg_total_time": statistics.mean([m["total_time"] for m in all_metrics]),
            "avg_answer_length": statistics.mean([m["answer_length"] for m in all_metrics]),
            "answer_success_rate": sum(1 for m in all_metrics if m["has_answer"]) / len(all_metrics)
        }
        
        # Calculate standard deviations
        std_metrics = {
            "std_retrieval_time": statistics.stdev([m["retrieval_time"] for m in all_metrics]) if len(all_metrics) > 1 else 0,
            "std_generation_time": statistics.stdev([m["generation_time"] for m in all_metrics]) if len(all_metrics) > 1 else 0,
        }
        
        # Category-wise breakdown
        categories = {}
        for metric in all_metrics:
            cat = metric["category"]
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(metric)
        
        category_metrics = {}
        for cat, metrics in categories.items():
            category_metrics[cat] = {
                "count": len(metrics),
                "avg_precision_at_5": statistics.mean([m["precision_at_5"] for m in metrics]),
                "avg_recall_at_5": statistics.mean([m["recall_at_5"] for m in metrics]),
                "avg_mrr": statistics.mean([m["mrr"] for m in metrics]),
            }
        
        return {
            "overall": avg_metrics,
            "std_dev": std_metrics,
            "by_category": category_metrics,
            "total_queries": len(all_metrics)
        }
    
    def print_results(self, results: Dict):
        """Print evaluation results in a formatted way"""
        agg = results["aggregated_metrics"]
        overall = agg["overall"]
        
        print("\n" + "="*70)
        print("📊 EVALUATION RESULTS")
        print("="*70)
        
        print("\n🎯 RETRIEVAL ACCURACY METRICS:")
        print("-" * 70)
        print(f"  Precision@1:     {overall['precision_at_1']:.4f} ({overall['precision_at_1']*100:.2f}%)")
        print(f"  Precision@3:     {overall['precision_at_3']:.4f} ({overall['precision_at_3']*100:.2f}%)")
        print(f"  Precision@5:     {overall['precision_at_5']:.4f} ({overall['precision_at_5']*100:.2f}%)")
        print(f"  Recall@1:        {overall['recall_at_1']:.4f} ({overall['recall_at_1']*100:.2f}%)")
        print(f"  Recall@3:        {overall['recall_at_3']:.4f} ({overall['recall_at_3']*100:.2f}%)")
        print(f"  Recall@5:        {overall['recall_at_5']:.4f} ({overall['recall_at_5']*100:.2f}%)")
        print(f"  MRR:             {overall['mrr']:.4f}")
        print(f"  Platform Acc:    {overall['platform_accuracy']:.4f} ({overall['platform_accuracy']*100:.2f}%)")
        
        print("\n⚡ PERFORMANCE METRICS:")
        print("-" * 70)
        print(f"  Avg Retrieval Time:   {overall['avg_retrieval_time']*1000:.2f} ms (±{agg['std_dev']['std_retrieval_time']*1000:.2f} ms)")
        print(f"  Avg Generation Time:  {overall['avg_generation_time']*1000:.2f} ms (±{agg['std_dev']['std_generation_time']*1000:.2f} ms)")
        print(f"  Avg Total Time:       {overall['avg_total_time']*1000:.2f} ms")
        print(f"  Answer Success Rate:  {overall['answer_success_rate']:.4f} ({overall['answer_success_rate']*100:.2f}%)")
        print(f"  Avg Answer Length:    {overall['avg_answer_length']:.0f} characters")
        
        print("\n📁 CATEGORY-WISE BREAKDOWN:")
        print("-" * 70)
        for cat, metrics in agg["by_category"].items():
            print(f"  {cat.replace('_', ' ').title()}:")
            print(f"    Queries: {metrics['count']}")
            print(f"    P@5: {metrics['avg_precision_at_5']:.4f} | R@5: {metrics['avg_recall_at_5']:.4f} | MRR: {metrics['avg_mrr']:.4f}")
        
        print("\n💡 MODEL PERFORMANCE SUMMARY:")
        print("-" * 70)
        
        # Overall grade
        avg_precision = (overall['precision_at_1'] + overall['precision_at_3'] + overall['precision_at_5']) / 3
        avg_recall = (overall['recall_at_1'] + overall['recall_at_3'] + overall['recall_at_5']) / 3
        f1_score = 2 * (avg_precision * avg_recall) / (avg_precision + avg_recall) if (avg_precision + avg_recall) > 0 else 0
        
        print(f"  Average Precision: {avg_precision:.4f} ({avg_precision*100:.2f}%)")
        print(f"  Average Recall:    {avg_recall:.4f} ({avg_recall*100:.2f}%)")
        print(f"  F1 Score:          {f1_score:.4f} ({f1_score*100:.2f}%)")
        print(f"  Overall Grade:     ", end="")
        
        if f1_score >= 0.9:
            print("🌟 EXCELLENT (A+)")
        elif f1_score >= 0.8:
            print("⭐ VERY GOOD (A)")
        elif f1_score >= 0.7:
            print("✓ GOOD (B)")
        elif f1_score >= 0.6:
            print("○ FAIR (C)")
        else:
            print("△ NEEDS IMPROVEMENT (D)")
        
        print("\n" + "="*70)


def main():
    """Main evaluation function"""
    # Initialize RAG pipeline with cleaned vector database
    vector_db_path = Path(__file__).parent.parent / "database" / "vector_store_cleaned"
    
    print("Initializing RAG Pipeline...")
    pipeline = RAGPipeline(
        vector_db_path=str(vector_db_path),
        api_key=os.getenv("GOOGLE_API_KEY")
    )
    
    # Create evaluator
    evaluator = RAGEvaluator(pipeline)
    
    # Run evaluation
    results = evaluator.evaluate_all(TEST_QUERIES)
    
    # Print results
    evaluator.print_results(results)
    
    # Save detailed results to file
    output_file = Path(__file__).parent / "evaluation_results.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Detailed results saved to: {output_file}")
    
    return results


if __name__ == "__main__":
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
    
    main()
