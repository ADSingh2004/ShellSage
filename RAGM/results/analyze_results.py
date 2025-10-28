"""
Detailed Analysis of Evaluation Results
"""
import json
from pathlib import Path
import sys

def analyze_results(results_file: str):
    """Analyze and display detailed insights from evaluation results"""
    
    with open(results_file, 'r') as f:
        results = json.load(f)
    
    individual = results['individual_results']
    aggregated = results['aggregated_metrics']
    
    print("\n" + "="*80)
    print("🔬 DETAILED ANALYSIS OF EVALUATION RESULTS")
    print("="*80)
    
    # Best and worst performing queries
    print("\n✅ TOP 5 BEST PERFORMING QUERIES:")
    print("-" * 80)
    sorted_by_precision = sorted(individual, key=lambda x: x['precision_at_5'], reverse=True)
    for i, result in enumerate(sorted_by_precision[:5], 1):
        print(f"\n{i}. Query: {result['query']}")
        print(f"   P@5: {result['precision_at_5']:.2f} | R@5: {result['recall_at_5']:.2f} | MRR: {result['mrr']:.2f}")
        print(f"   Retrieved: {', '.join(result['retrieved_commands'][:3])}")
        print(f"   Time: {result['total_time']*1000:.0f}ms")
    
    print("\n❌ TOP 5 WORST PERFORMING QUERIES:")
    print("-" * 80)
    for i, result in enumerate(sorted_by_precision[-5:], 1):
        print(f"\n{i}. Query: {result['query']}")
        print(f"   P@5: {result['precision_at_5']:.2f} | R@5: {result['recall_at_5']:.2f} | MRR: {result['mrr']:.2f}")
        print(f"   Retrieved: {', '.join(result['retrieved_commands'][:3])}")
        print(f"   Time: {result['total_time']*1000:.0f}ms")
    
    # Performance distribution
    print("\n⚡ LATENCY DISTRIBUTION:")
    print("-" * 80)
    times = [r['total_time'] * 1000 for r in individual]
    times.sort()
    print(f"  Min:    {min(times):.0f} ms")
    print(f"  25th %: {times[len(times)//4]:.0f} ms")
    print(f"  Median: {times[len(times)//2]:.0f} ms")
    print(f"  75th %: {times[3*len(times)//4]:.0f} ms")
    print(f"  Max:    {max(times):.0f} ms")
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS FOR IMPROVEMENT:")
    print("-" * 80)
    
    overall = aggregated['overall']
    
    if overall['precision_at_5'] < 0.7:
        print("  ⚠️  Low Precision@5 detected:")
        print("     - Consider improving embedding quality")
        print("     - Add more diverse training examples")
        print("     - Fine-tune retrieval parameters")
    
    if overall['recall_at_5'] < 0.7:
        print("  ⚠️  Low Recall@5 detected:")
        print("     - Increase k value (retrieve more documents)")
        print("     - Check if knowledge base covers all use cases")
        print("     - Improve query understanding")
    
    if overall['avg_total_time'] > 3:
        print("  ⚠️  High latency detected:")
        print("     - Consider caching frequent queries")
        print("     - Optimize vector database queries")
        print("     - Use faster LLM model or adjust generation params")
    
    if overall['platform_accuracy'] < 0.8:
        print("  ⚠️  Platform accuracy needs improvement:")
        print("     - Add platform-specific keywords to queries")
        print("     - Improve platform metadata in knowledge base")
    
    # Category insights
    print("\n📊 CATEGORY PERFORMANCE INSIGHTS:")
    print("-" * 80)
    by_category = aggregated['by_category']
    
    best_category = max(by_category.items(), key=lambda x: x[1]['avg_precision_at_5'])
    worst_category = min(by_category.items(), key=lambda x: x[1]['avg_precision_at_5'])
    
    print(f"  🌟 Best: {best_category[0].replace('_', ' ').title()}")
    print(f"     P@5: {best_category[1]['avg_precision_at_5']:.2f}")
    print(f"  📉 Worst: {worst_category[0].replace('_', ' ').title()}")
    print(f"     P@5: {worst_category[1]['avg_precision_at_5']:.2f}")
    
    print("\n" + "="*80)


if __name__ == "__main__":
    results_file = Path(__file__).parent / "evaluation_results.json"
    if results_file.exists():
        analyze_results(str(results_file))
    else:
        print("❌ evaluation_results.json not found. Run evaluate_model.py first.")
