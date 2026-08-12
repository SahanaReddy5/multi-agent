"""
Research Agent -- searches the web for information on a given topic
and returns structured findings with sources.

Uses DuckDuckGo search (free, no API key needed).
"""
import os
from dotenv import load_dotenv

load_dotenv()

RESEARCH_PROMPT = """You are a research agent. Given a topic, analyze the search 
results provided and extract the most important findings. For each finding, note 
the source. Be thorough but concise. Focus on facts, data, and expert opinions.

Return your findings in this format:
FINDING 1: [key finding]
SOURCE: [where this came from]

FINDING 2: [key finding]
SOURCE: [where this came from]

Continue for all significant findings (aim for 5-8 findings)."""


def search_web(query, max_results=8):
    """Searches DuckDuckGo and returns results."""
    try:
        from ddgs import DDGS
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": r.get("title", ""),
                    "body": r.get("body", ""),
                    "link": r.get("href", ""),
                })
        return results
    except Exception as e:
        print(f"Search error: {e}")
        return []


def _format_search_results(results):
    """Formats search results into a readable string for the LLM."""
    blocks = []
    for i, r in enumerate(results, 1):
        blocks.append(f"[{i}] {r['title']}\n{r['body']}\nURL: {r['link']}")
    return "\n\n".join(blocks)


def _use_real_llm():
    if os.environ.get("FORCE_MOCK_LLM") == "1":
        return False
    return bool(os.environ.get("OPENAI_API_KEY"))


def _mock_research(topic, search_results):
    """Extracts findings directly from search results without an LLM."""
    findings = []
    for i, r in enumerate(search_results[:6], 1):
        findings.append({
            "finding": r["body"],
            "source": r["link"] if r["link"] else r["title"],
        })
    return {
        "topic": topic,
        "findings": findings,
        "num_sources": len(search_results),
        "mode": "mock",
    }


def _llm_research(topic, search_results):
    """Uses LLM to analyze search results and extract key findings."""
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import SystemMessage, HumanMessage

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
    formatted = _format_search_results(search_results)

    response = llm.invoke([
        SystemMessage(content=RESEARCH_PROMPT),
        HumanMessage(content=f"Topic: {topic}\n\nSearch Results:\n{formatted}"),
    ])

    # Parse the response into structured findings
    findings = []
    current_finding = None
    for line in response.content.split("\n"):
        line = line.strip()
        if line.startswith("FINDING"):
            current_finding = line.split(":", 1)[1].strip() if ":" in line else line
        elif line.startswith("SOURCE") and current_finding:
            source = line.split(":", 1)[1].strip() if ":" in line else line
            findings.append({"finding": current_finding, "source": source})
            current_finding = None

    return {
        "topic": topic,
        "findings": findings,
        "num_sources": len(search_results),
        "mode": "llm",
    }


def research(topic):
    """Main entry point: searches the web and extracts findings."""
    print(f"\n[Research Agent] Searching for: {topic}")

    # Run multiple searches for better coverage
    queries = [
        topic,
        f"{topic} latest developments 2025 2026",
        f"{topic} expert analysis",
    ]

    all_results = []
    seen_links = set()
    for query in queries:
        results = search_web(query, max_results=5)
        for r in results:
            if r["link"] not in seen_links:
                all_results.append(r)
                seen_links.add(r["link"])

    print(f"[Research Agent] Found {len(all_results)} unique sources")

    if not all_results:
        return {
            "topic": topic,
            "findings": [{"finding": "No search results found for this topic.", "source": "N/A"}],
            "num_sources": 0,
            "mode": "mock",
        }

    if _use_real_llm():
        return _llm_research(topic, all_results)
    return _mock_research(topic, all_results)


if __name__ == "__main__":
    import sys
    topic = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "AI agents in 2025"
    result = research(topic)
    print(f"\n[Research Agent] Mode: {result['mode']}")
    print(f"[Research Agent] Sources found: {result['num_sources']}")
    print(f"[Research Agent] Findings:\n")
    for i, f in enumerate(result["findings"], 1):
        print(f"  {i}. {f['finding']}")
        print(f"     Source: {f['source']}\n")