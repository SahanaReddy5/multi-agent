"""
Writer Agent -- takes the analyst's themes and the researcher's findings
and produces a structured markdown report with citations.
"""
import os
import datetime
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"

WRITER_PROMPT = """You are a report writer agent. Given research findings and an 
analyst's thematic synthesis, write a professional research report in markdown format.

The report should have:
1. A title and date
2. An executive summary (3-4 sentences)
3. A section for each theme with detailed discussion
4. A contradictions/nuances section (if any)
5. A gaps and future research section
6. A sources section listing all references

Write in a professional but readable style. Use the findings and analysis
provided -- do not invent information. Cite sources inline where possible."""


def _use_real_llm():
    if os.environ.get("FORCE_MOCK_LLM") == "1":
        return False
    return bool(os.environ.get("OPENAI_API_KEY"))


def _mock_write(topic, research_result, analysis_result):
    """Generates a structured report without an LLM."""
    date = datetime.datetime.now().strftime("%B %d, %Y")
    findings = research_result["findings"]
    themes = analysis_result["themes"]

    lines = [
        f"# Research Report: {topic}",
        f"*Generated on {date}*\n",
        "## Executive Summary\n",
        f"This report examines {topic} based on {research_result['num_sources']} sources. ",
        f"The analysis identified {len(themes)} key themes spanning industry adoption, ",
        "technical developments, and future outlook. ",
        "The findings suggest this is a rapidly evolving area with significant implications.\n",
        "---\n",
    ]

    # Theme sections
    for i, theme in enumerate(themes, 1):
        lines.append(f"## {i}. {theme['title']}\n")
        lines.append(f"{theme['analysis']}\n")

        # Add relevant findings as supporting evidence
        relevant = [f for f in findings if any(
            word in f["finding"].lower()
            for word in theme["title"].lower().split()
            if len(word) > 3
        )]
        if relevant:
            lines.append("**Supporting evidence:**\n")
            for f in relevant[:2]:
                lines.append(f"- {f['finding']} *(Source: {f['source']})*\n")
        lines.append("")

    # Contradictions
    lines.append("## Contradictions and Nuances\n")
    lines.append(f"{analysis_result['contradictions']}\n")

    # Gaps
    lines.append("## Gaps and Future Research\n")
    lines.append(f"{analysis_result['gaps']}\n")

    # Sources
    lines.append("## Sources\n")
    seen = set()
    for i, f in enumerate(findings, 1):
        if f["source"] not in seen:
            lines.append(f"{i}. {f['source']}")
            seen.add(f["source"])
    lines.append("")

    return "\n".join(lines)


def _llm_write(topic, research_result, analysis_result):
    """Uses LLM to write a polished report."""
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import SystemMessage, HumanMessage

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.4)

    # Build context for the writer
    findings_text = "\n".join(
        f"- {f['finding']} (Source: {f['source']})"
        for f in research_result["findings"]
    )

    themes_text = "\n".join(
        f"Theme: {t['title']}\nAnalysis: {t['analysis']}"
        for t in analysis_result["themes"]
    )

    context = (
        f"Topic: {topic}\n"
        f"Date: {datetime.datetime.now().strftime('%B %d, %Y')}\n\n"
        f"Research Findings:\n{findings_text}\n\n"
        f"Analyst Themes:\n{themes_text}\n\n"
        f"Contradictions: {analysis_result['contradictions']}\n"
        f"Gaps: {analysis_result['gaps']}"
    )

    response = llm.invoke([
        SystemMessage(content=WRITER_PROMPT),
        HumanMessage(content=context),
    ])

    return response.content


def write_report(topic, research_result, analysis_result):
    """Main entry point: writes and saves the report."""
    print(f"\n[Writer Agent] Drafting report on: {topic}")

    if _use_real_llm():
        report = _llm_write(topic, research_result, analysis_result)
        mode = "llm"
    else:
        report = _mock_write(topic, research_result, analysis_result)
        mode = "mock"

    # Save to file
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    safe_topic = "".join(c if c.isalnum() or c in " -_" else "" for c in topic)
    safe_topic = safe_topic.replace(" ", "_")[:50]
    filename = f"report_{safe_topic}.md"
    filepath = OUTPUT_DIR / filename

    filepath.write_text(report, encoding="utf-8")
    print(f"[Writer Agent] Report saved to: {filepath}")
    print(f"[Writer Agent] Mode: {mode}")

    return {"report": report, "filepath": str(filepath), "mode": mode}


if __name__ == "__main__":
    # Test with mock data
    mock_research = {
        "topic": "AI agents in 2025",
        "findings": [
            {"finding": "AI agents are autonomous systems that can execute multi-step tasks.", "source": "example.com"},
            {"finding": "Enterprise adoption grew 300% in 2025.", "source": "techreport.com"},
            {"finding": "Key challenges include reliability and safety.", "source": "research.org"},
            {"finding": "LangGraph and CrewAI simplify multi-agent development.", "source": "devblog.com"},
            {"finding": "Companies report 40% productivity gains.", "source": "business.com"},
        ],
        "num_sources": 5,
        "mode": "mock",
    }

    mock_analysis = {
        "themes": [
            {"title": "Overview of AI Agents", "analysis": "AI agents are autonomous systems capable of executing complex tasks independently."},
            {"title": "Enterprise Adoption", "analysis": "Enterprise adoption grew significantly, with companies reporting major productivity gains."},
            {"title": "Technical Frameworks", "analysis": "New frameworks like LangGraph and CrewAI are making multi-agent systems more accessible."},
            {"title": "Challenges Ahead", "analysis": "Reliability, safety, and hallucination remain key challenges for agent deployment."},
        ],
        "contradictions": "Some sources emphasize rapid adoption while others caution about reliability concerns.",
        "gaps": "Limited coverage of regulatory implications and long-term societal impact.",
        "mode": "mock",
    }

    result = write_report("AI agents in 2025", mock_research, mock_analysis)
    print(f"\n--- Report Preview ---\n")
    print(result["report"][:500])