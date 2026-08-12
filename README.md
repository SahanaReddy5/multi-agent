# Multi-Agent Research System

Three specialized AI agents collaborate to research any topic, analyze findings, and produce a structured report with citations.

**Stack:** Python, LangGraph, LangChain, OpenAI, DuckDuckGo Search.

## Architecture

```
User: "Research the latest trends in AI agents"
        |
        v
+------------------+
| RESEARCH AGENT   |  Searches the web via DuckDuckGo
| (researcher.py)  |  Collects sources and key findings
+--------+---------+
         |
         v
+------------------+
| ANALYST AGENT    |  Synthesizes findings into themes
| (analyst.py)     |  Identifies contradictions and gaps
+--------+---------+
         |
         v
+------------------+
| WRITER AGENT     |  Drafts a structured markdown report
| (writer.py)      |  with sections, evidence, and citations
+--------+---------+
         |
         v
   output/report_<topic>.md
```

### Design Choices

**Specialized agents over a single monolith:** Each agent has a focused role (research, analyze, write) with its own prompt and logic. This mirrors how real teams work and makes each component independently testable and improvable.

**DuckDuckGo search (no API key needed):** The research agent uses free web search with multiple query variations for broader coverage. No API keys required for the core pipeline.

**Mock fallback for all agents:** Every agent works without an OpenAI key using rule-based processing. The research agent still searches the real web; only the analysis and writing use simplified logic in mock mode. Add an OpenAI key for LLM-powered synthesis.

**Multi-query research strategy:** The research agent runs 3 different search queries per topic (general, latest developments, expert analysis) and deduplicates results for better coverage.

## File Structure

```
src/researcher.py   Research Agent -- web search and finding extraction
src/analyst.py      Analyst Agent -- theme identification and gap analysis
src/writer.py       Writer Agent -- structured report generation
src/pipeline.py     Orchestrates all three agents end-to-end
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # optionally add OPENAI_API_KEY
```

## Run

```bash
# Full pipeline -- generates a report in output/
python src/pipeline.py "AI agents in 2025"

# Show the report in the console too
python src/pipeline.py "impact of quantum computing on cybersecurity" --show-report

# Test individual agents
python src/researcher.py "AI agents in 2025"
python src/analyst.py
python src/writer.py
```

## Example Output

```
============================================================
  Pipeline Complete!
============================================================
  Topic:     AI agents in 2025
  Sources:   15
  Findings:  6
  Themes:    4
  Report:    output/report_AI_agents_in_2025.md
  Total time: 4.2s
============================================================
```

The generated report includes an executive summary, themed sections with supporting evidence, contradictions and nuances, gaps for future research, and a full source list.

## With OpenAI (optional)

Add your key to `.env`:

```
OPENAI_API_KEY=sk-proj-your-real-key
```

This enables GPT-4o-mini for richer analysis: the research agent extracts more nuanced findings, the analyst identifies deeper themes and contradictions, and the writer produces polished prose.
