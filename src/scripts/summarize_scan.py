"""Summarize scan results for notifications"""

import json
import sys
from pathlib import Path
from typing import Dict, List

def summarize_scan_results(output_dir: str) -> Dict:
    """Summarize scan results from output directory"""
    output_path = Path(output_dir)
    
    # Find latest scan files
    excel_files = list(output_path.glob("domain_report_*.xlsx"))
    json_files = list(output_path.glob("domain_scores_*.json"))
    
    if not json_files:
        return {"error": "No scan results found"}
    
    # Get latest file
    latest_json = max(json_files, key=lambda p: p.stat().st_mtime)
    
    # Load domain data
    with open(latest_json, 'r') as f:
        domains = json.load(f)
    
    # Calculate summary statistics
    total_domains = len(domains)
    high_value = [d for d in domains if d['investment']['predicted_value'] > 10000]
    immediate_action = [d for d in domains if d['scores']['overall'] >= 85]
    
    # Get top domains
    top_domains = sorted(
        domains, 
        key=lambda d: d['scores']['overall'], 
        reverse=True
    )[:10]
    
    # Calculate total value
    total_value = sum(d['investment']['predicted_value'] for d in domains)
    
    # Create summary
    summary = {
        "scan_time": latest_json.stat().st_mtime,
        "total_domains_analyzed": total_domains,
        "high_value_count": len(high_value),
        "immediate_action_count": len(immediate_action),
        "total_portfolio_value": total_value,
        "average_score": sum(d['scores']['overall'] for d in domains) / total_domains if total_domains > 0 else 0,
        "top_domains": [
            {
                "domain": d['domain'],
                "score": d['scores']['overall'],
                "grade": d['investment']['grade'],
                "value": d['investment']['predicted_value'],
                "roi": d['investment']['roi_projection']
            }
            for d in top_domains
        ],
        "grade_distribution": {},
        "alerts": []
    }
    
    # Calculate grade distribution
    for domain in domains:
        grade = domain['investment']['grade']
        summary['grade_distribution'][grade] = summary['grade_distribution'].get(grade, 0) + 1
    
    # Generate alerts
    if len(immediate_action) > 0:
        summary['alerts'].append({
            "type": "high_value_opportunity",
            "message": f"Found {len(immediate_action)} domains requiring immediate action!",
            "priority": "critical"
        })
    
    if summary['average_score'] > 70:
        summary['alerts'].append({
            "type": "quality_batch",
            "message": f"High quality batch with average score of {summary['average_score']:.1f}",
            "priority": "high"
        })
    
    # Save summary
    summary_path = output_path / "summary.json"
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"Summary saved to {summary_path}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python summarize_scan.py <output_directory>")
        sys.exit(1)
    
    output_dir = sys.argv[1]
    summary = summarize_scan_results(output_dir)
    
    # Print summary
    print("\n=== SCAN SUMMARY ===")
    print(f"Total Domains: {summary.get('total_domains_analyzed', 0)}")
    print(f"High Value: {summary.get('high_value_count', 0)}")
    print(f"Immediate Action: {summary.get('immediate_action_count', 0)}")
    print(f"Average Score: {summary.get('average_score', 0):.1f}")
    print(f"Total Value: ${summary.get('total_portfolio_value', 0):,.0f}")
    
    if summary.get('top_domains'):
        print("\n=== TOP DOMAINS ===")
        for i, domain in enumerate(summary['top_domains'][:5], 1):
            print(f"{i}. {domain['domain']} - Score: {domain['score']:.1f}, Value: ${domain['value']:,.0f}")