"""
Multi-Agent Research Pipeline
  Research Agent -> Analyst Agent -> Writer Agent

Orchestrates three specialized agents to research a topic,
analyze findings, and produce a structured report.

Usage:
    python src/pipeline.py "AI agents in 2025"
    python src/pipeline.py "impact of quantum computing on cybersecurity"
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from researcher import research
from analyst import analyze
from writer import write_report


def run_pipeline(topic):
    """Runs the full multi-agent pipeline on a topic."""
    print("=" * 60)
    print(f"  Multi-Agent Research System")
    print(f"  Topic: {topic}")
    print("=" * 60)

    total_start = time.time()

    # Agent 1: Research
    print("\n--- Stage 1/3: Research Agent ---")
    t0 = time.time()
    research_result = research(topic)
    research_time = time.time() - t0
    print(f"[Research Agent] Done in {research_time:.1f}s "
          f"({len(research_result['findings'])} findings, "
          f"{research_result['num_sources']} sources)")

    # Agent 2: Analyst
    print("\n--- Stage 2/3: Analyst Agent ---")
    t0 = time.time()
    analysis_result = analyze(research_result)
    analysis_time = time.time() - t0
    print(f"[Analyst Agent] Done in {analysis_time:.1f}s "
          f"({len(analysis_result['themes'])} themes)")

    # Agent 3: Writer
    print("\n--- Stage 3/3: Writer Agent ---")
    t0 = time.time()
    report_result = write_report(topic, research_result, analysis_result)
    writer_time = time.time() - t0
    print(f"[Writer Agent] Done in {writer_time:.1f}s")

    total_time = time.time() - total_start

    # Summary
    print("\n" + "=" * 60)
    print("  Pipeline Complete!")
    print("=" * 60)
    print(f"  Topic:     {topic}")
    print(f"  Sources:   {research_result['num_sources']}")
    print(f"  Findings:  {len(research_result['findings'])}")
    print(f"  Themes:    {len(analysis_result['themes'])}")
    print(f"  Report:    {report_result['filepath']}")
    print(f"  Total time: {total_time:.1f}s")
    print(f"  Mode:      {report_result['mode']}")
    print("=" * 60)

    return {
        "topic": topic,
        "research": research_result,
        "analysis": analysis_result,
        "report": report_result,
        "timing": {
            "research_s": round(research_time, 1),
            "analysis_s": round(analysis_time, 1),
            "writer_s": round(writer_time, 1),
            "total_s": round(total_time, 1),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Multi-Agent Research System")
    parser.add_argument("topic", type=str, nargs="?",
                        default="AI agents in 2025",
                        help="Topic to research")
    parser.add_argument("--show-report", action="store_true",
                        help="Print the full report to console")
    args = parser.parse_args()

    result = run_pipeline(args.topic)

    if args.show_report:
        print("\n" + result["report"]["report"])