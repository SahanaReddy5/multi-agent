"""
Analyst Agent -- takes raw research findings and synthesizes them into
key themes, identifies contradictions, and highlights gaps.
"""
import os
from dotenv import load_dotenv

load_dotenv()

ANALYST_PROMPT = """You are an analyst agent. Given a set of research findings on a topic,
your job is to:
1. Identify 3-5 KEY THEMES that emerge across the findings
2. Note any CONTRADICTIONS between sources
3. Identify GAPS -- important aspects of the topic not covered by the findings

For each theme, synthesize information from multiple findings rather than
just repeating individual findings. Be analytical, not just descriptive.

Return your analysis in this format:

THEME 1: [theme title]
ANALYSIS: [2-3 sentence synthesis]

THEME 2: [theme title]
ANALYSIS: [2-3 sentence synthesis]

(continue for all themes)

CONTRADICTIONS: [any contradictions found, or "None identified"]

GAPS: [what important aspects are missing from the research]"""


def _use_real_llm():
    if os.environ.get("FORCE_MOCK_LLM") == "1":
        return False
    return bool(os.environ.get("OPENAI_API_KEY"))


def _format_findings(research_result):
    """Formats research findings into a string for analysis."""
    lines = [f"Topic: {research_result['topic']}\n"]
    for i, f in enumerate(research_result["findings"], 1):
        lines.append(f"Finding {i}: {f['finding']}")
        lines.append(f"Source: {f['source']}\n")
    return "\n".join(lines)


def _mock_analyze(research_result):
    """Groups findings into themes using simple keyword matching."""
    findings = research_result["findings"]
    if not findings:
        return {
            "themes": [{"title": "No data", "analysis": "No findings to analyze."}],
            "contradictions": "No findings to compare.",
            "gaps": "Insufficient data for gap analysis.",
            "mode": "mock",
        }

    # Group findings by simple keyword overlap
    themes = []

    # Theme 1: Main topic overview
    overview_findings = findings[:2]
    if overview_findings:
        combined = " ".join(f["finding"] for f in overview_findings)
        themes.append({
            "title": f"Overview of {research_result['topic']}",
            "analysis": combined[:300],
        })

    # Theme 2: Industry adoption
    adoption = [f for f in findings if any(w in f["finding"].lower()
                for w in ["enterprise", "company", "business", "industry", "adoption", "workflow"])]
    if adoption:
        combined = " ".join(f["finding"] for f in adoption[:2])
        themes.append({
            "title": "Industry Adoption and Enterprise Impact",
            "analysis": combined[:300],
        })

    # Theme 3: Technical developments
    technical = [f for f in findings if any(w in f["finding"].lower()
                 for w in ["tool", "system", "model", "framework", "platform", "technology"])]
    if technical:
        combined = " ".join(f["finding"] for f in technical[:2])
        themes.append({
            "title": "Technical Developments and Capabilities",
            "analysis": combined[:300],
        })

    # Theme 4: Challenges and future
    challenges = [f for f in findings if any(w in f["finding"].lower()
                  for w in ["challenge", "risk", "future", "concern", "problem", "safety"])]
    if challenges:
        combined = " ".join(f["finding"] for f in challenges[:2])
        themes.append({
            "title": "Challenges and Future Outlook",
            "analysis": combined[:300],
        })

    if not themes:
        themes.append({
            "title": f"Key Findings on {research_result['topic']}",
            "analysis": findings[0]["finding"][:300] if findings else "No analysis available.",
        })

    return {
        "themes": themes,
        "contradictions": "Mock mode -- detailed contradiction analysis requires LLM.",
        "gaps": "Mock mode -- detailed gap analysis requires LLM.",
        "mode": "mock",
    }


def _llm_analyze(research_result):
    """Uses LLM to synthesize findings into themes."""
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import SystemMessage, HumanMessage

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
    formatted = _format_findings(research_result)

    response = llm.invoke([
        SystemMessage(content=ANALYST_PROMPT),
        HumanMessage(content=formatted),
    ])

    # Parse the response
    themes = []
    contradictions = ""
    gaps = ""
    current_title = None

    for line in response.content.split("\n"):
        line = line.strip()
        if line.startswith("THEME"):
            current_title = line.split(":", 1)[1].strip() if ":" in line else line
        elif line.startswith("ANALYSIS") and current_title:
            analysis = line.split(":", 1)[1].strip() if ":" in line else line
            themes.append({"title": current_title, "analysis": analysis})
            current_title = None
        elif line.startswith("CONTRADICTIONS"):
            contradictions = line.split(":", 1)[1].strip() if ":" in line else line
        elif line.startswith("GAPS"):
            gaps = line.split(":", 1)[1].strip() if ":" in line else line

    return {
        "themes": themes if themes else [{"title": "Analysis", "analysis": response.content}],
        "contradictions": contradictions or "None identified.",
        "gaps": gaps or "None identified.",
        "mode": "llm",
    }


def analyze(research_result):
    """Main entry point: analyzes research findings."""
    print(f"\n[Analyst Agent] Analyzing {len(research_result['findings'])} findings...")

    if _use_real_llm():
        result = _llm_analyze(research_result)
    else:
        result = _mock_analyze(research_result)

    print(f"[Analyst Agent] Identified {len(result['themes'])} themes (mode: {result['mode']})")
    return result


if __name__ == "__main__":
    # Test with mock research data
    mock_research = {
        "topic": "AI agents in 2025",
        "findings": [
            {"finding": "AI agents are autonomous systems that can execute multi-step tasks independently.", "source": "example.com"},
            {"finding": "Enterprise adoption of AI agents grew 300% in 2025.", "source": "techreport.com"},
            {"finding": "Key challenges include reliability, safety, and hallucination in agent systems.", "source": "research.org"},
            {"finding": "New frameworks like LangGraph and CrewAI make building multi-agent systems easier.", "source": "devblog.com"},
            {"finding": "Companies report 40% productivity gains from deploying AI agent workflows.", "source": "business.com"},
        ],
        "num_sources": 5,
        "mode": "mock",
    }

    result = analyze(mock_research)
    print(f"\nThemes:")
    for i, t in enumerate(result["themes"], 1):
        print(f"\n  {i}. {t['title']}")
        print(f"     {t['analysis']}")
    print(f"\nContradictions: {result['contradictions']}")
    print(f"Gaps: {result['gaps']}")