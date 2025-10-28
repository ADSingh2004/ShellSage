"""
Generate a comprehensive evaluation summary report
"""

import json
from pathlib import Path
from datetime import datetime

def generate_report():
    """Generate markdown report of evaluation results"""
    
    results_file = Path(__file__).parent / "evaluation_results.json"
    if not results_file.exists():
        print("❌ evaluation_results.json not found.")
        return
    
    with open(results_file, 'r') as f:
        results = json.load(f)
    
    agg = results['aggregated_metrics']
    overall = agg['overall']
    
    # Calculate F1 score
    avg_precision = (overall['precision_at_1'] + overall['precision_at_3'] + overall['precision_at_5']) / 3
    avg_recall = (overall['recall_at_1'] + overall['recall_at_3'] + overall['recall_at_5']) / 3
    f1_score = 2 * (avg_precision * avg_recall) / (avg_precision + avg_recall) if (avg_precision + avg_recall) > 0 else 0
    
    report = f"""# ShellSage RAG Model Evaluation Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Model:** ShellSage RAG Pipeline with Gemini 2.0 Flash
**Dataset:** {agg['total_queries']} test queries across multiple categories

---

## 📊 Overall Performance Summary

| Metric | Value | Grade |
|--------|-------|-------|
| **Average Precision** | {avg_precision:.4f} ({avg_precision*100:.2f}%) | {'A+' if avg_precision >= 0.9 else 'A' if avg_precision >= 0.8 else 'B' if avg_precision >= 0.7 else 'C' if avg_precision >= 0.6 else 'D'} |
| **Average Recall** | {avg_recall:.4f} ({avg_recall*100:.2f}%) | {'A+' if avg_recall >= 0.9 else 'A' if avg_recall >= 0.8 else 'B' if avg_recall >= 0.7 else 'C' if avg_recall >= 0.6 else 'D'} |
| **F1 Score** | {f1_score:.4f} ({f1_score*100:.2f}%) | {'A+' if f1_score >= 0.9 else 'A' if f1_score >= 0.8 else 'B' if f1_score >= 0.7 else 'C' if f1_score >= 0.6 else 'D'} |
| **MRR (Mean Reciprocal Rank)** | {overall['mrr']:.4f} | {'Excellent' if overall['mrr'] >= 0.8 else 'Good' if overall['mrr'] >= 0.6 else 'Fair'} |
| **Answer Success Rate** | {overall['answer_success_rate']:.2%} | {'✅' if overall['answer_success_rate'] >= 0.95 else '⚠️'} |

---

## 🎯 Retrieval Accuracy Metrics

### Precision @ K
- **Precision@1:** {overall['precision_at_1']:.4f} ({overall['precision_at_1']*100:.2f}%)
- **Precision@3:** {overall['precision_at_3']:.4f} ({overall['precision_at_3']*100:.2f}%)
- **Precision@5:** {overall['precision_at_5']:.4f} ({overall['precision_at_5']*100:.2f}%)

### Recall @ K
- **Recall@1:** {overall['recall_at_1']:.4f} ({overall['recall_at_1']*100:.2f}%)
- **Recall@3:** {overall['recall_at_3']:.4f} ({overall['recall_at_3']*100:.2f}%)
- **Recall@5:** {overall['recall_at_5']:.4f} ({overall['recall_at_5']*100:.2f}%)

### Other Metrics
- **Platform Accuracy:** {overall['platform_accuracy']:.4f}
- **Mean Reciprocal Rank:** {overall['mrr']:.4f}

---

## ⚡ Performance Metrics

| Metric | Value |
|--------|-------|
| **Avg Retrieval Time** | {overall['avg_retrieval_time']*1000:.2f} ms (±{agg['std_dev']['std_retrieval_time']*1000:.2f} ms) |
| **Avg Generation Time** | {overall['avg_generation_time']*1000:.2f} ms (±{agg['std_dev']['std_generation_time']*1000:.2f} ms) |
| **Avg Total Response Time** | {overall['avg_total_time']*1000:.2f} ms |
| **Avg Answer Length** | {overall['avg_answer_length']:.0f} characters |

---

## 📁 Category-wise Performance

"""
    
    for cat, metrics in agg['by_category'].items():
        report += f"### {cat.replace('_', ' ').title()}\n"
        report += f"- **Queries:** {metrics['count']}\n"
        report += f"- **Precision@5:** {metrics['avg_precision_at_5']:.4f}\n"
        report += f"- **Recall@5:** {metrics['avg_recall_at_5']:.4f}\n"
        report += f"- **MRR:** {metrics['avg_mrr']:.4f}\n\n"
    
    report += """---

## 💡 Key Findings

"""
    
    # Add findings based on metrics
    if overall['precision_at_5'] >= 0.7:
        report += "✅ **Strong Precision:** Model effectively retrieves relevant commands in top 5 results.\n\n"
    else:
        report += "⚠️ **Precision Needs Improvement:** Consider refining the embedding model or adding more training data.\n\n"
    
    if overall['recall_at_5'] >= 0.7:
        report += "✅ **Good Recall:** Model captures most relevant commands within top 5 results.\n\n"
    else:
        report += "⚠️ **Recall Could Be Better:** May need to increase retrieval count or improve query expansion.\n\n"
    
    if overall['mrr'] >= 0.8:
        report += "✅ **Excellent Ranking:** Relevant results typically appear at the top.\n\n"
    else:
        report += "⚠️ **Ranking Can Improve:** Relevant results sometimes appear lower in rankings.\n\n"
    
    if overall['avg_total_time'] <= 2:
        report += "✅ **Fast Response Time:** Queries processed quickly (< 2 seconds).\n\n"
    elif overall['avg_total_time'] <= 5:
        report += "⏱️ **Acceptable Response Time:** Average response time under 5 seconds.\n\n"
    else:
        report += "⚠️ **Slow Response Time:** Consider optimization for faster responses.\n\n"
    
    report += """---

## 🔧 Recommendations

1. **Improve Low-Performing Categories:**
   - Focus on categories with P@5 < 0.5
   - Add more diverse examples for these categories
   - Review and enhance relevant command descriptions

2. **Optimize Latency:**
   - Implement query result caching for frequent queries
   - Consider using a faster embedding model
   - Optimize LLM generation parameters

3. **Enhance Retrieval Quality:**
   - Fine-tune embedding model on domain-specific data
   - Experiment with different similarity thresholds
   - Add query preprocessing and expansion

4. **Expand Knowledge Base:**
   - Add more command variations and aliases
   - Include more practical examples
   - Improve command descriptions with context

---

## 📈 Next Steps

- [ ] Run evaluation on larger test set (100+ queries)
- [ ] A/B test different embedding models
- [ ] Implement user feedback loop
- [ ] Monitor real-world usage metrics
- [ ] Set up continuous evaluation pipeline

---

*This report was automatically generated by the ShellSage evaluation system.*
"""
    
    # Save report
    report_file = Path(__file__).parent / "EVALUATION_REPORT.md"
    with open(report_file, 'w') as f:
        f.write(report)
    
    print(f"✅ Report generated: {report_file}")
    print("\nYou can view the report with:")
    print(f"  cat {report_file}")
    
    return report


if __name__ == "__main__":
    generate_report()
