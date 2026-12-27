# Quill: Multi-Agent Research Assistant

Quill splits a research question into sub-questions, searches papers and the web, writes a cited answer and then checks that answer against its sources.

**Live demo:** https://research-assistant-quill.streamlit.app

## How it works

```mermaid
flowchart LR
    Q[Question] --> P[Planner]
    P --> A[arXiv]
    P --> W[Web search]
    A --> R[Rank and deduplicate]
    W --> R
    R --> S[Synthesis]
    S --> C{Critic}
    C -- problems, max 2 rounds --> V[Revise]
    V --> C
    C -- pass --> F[Final answer]
```

1. The **Planner** returns up to three sub-questions, each routed to papers, web or both. A meaningless question gets none, and the run stops.
2. **Search** uses the arXiv API and Tavily. If a sub-question finds no papers, it falls back to the web.
3. **Ranking** compares each result with its sub-question using `all-MiniLM-L6-v2` embeddings and cosine similarity. The best three new results per sub-question are kept.
4. **Synthesis** (Gemini) answers using only those abstracts and snippets, with numbered citations.
5. The **Critic** lists unsupported or overstated claims, or replies `PASS`. The draft is revised at most twice.
6. Passed answers are stored as final. Otherwise the query is marked `failed`, and the web app shows a warning with the answer.

## Design choices

- **Plain Python orchestration**, so every step is visible.
- **A critic loop rather than agent debate**, which is easier to evaluate.
- **A relational schema** (`sessions`, `queries`, `sources`, `agent_outputs`, `final_answers`) that keeps plans, drafts and critiques.
- **One function for model calls** (`llm.py`), with a timeout, a backup model and today's date in each prompt.
- **One pipeline** (`pipeline.py`) shared by the web app, API, terminal script and tests.

## Run it locally (PowerShell)

You need Python and your own API keys: a [Gemini key](https://aistudio.google.com) and a [Tavily key](https://app.tavily.com). Both have offered free tiers. The first run also downloads the ranking model.

```powershell
git clone https://github.com/tangopsd/research-assistant.git
cd research-assistant
python -m pip install -r requirements.txt
$env:GEMINI_API_KEY = "your-key"
$env:TAVILY_API_KEY = "your-key"
python -m streamlit run app.py
```

API (local only):

```powershell
python -m fastapi run api.py --host 127.0.0.1 --port 8001
```

| Endpoint | Purpose |
|---|---|
| `POST /query` | Submit a question; agents run in the background |
| `GET /query/{id}/status` | Status, and the answer once complete |
| `GET /sessions` | The 20 most recent questions |

## Limitations

- The Critic checks support, not truth, relevance or completeness.
- Only abstracts and short web snippets are read.
- Sources can be weak or outdated.
- No follow-up questions, and no history on the web page.
- Free API limits and timeouts can make runs slow or fail.
- The API has no sign-in or rate limits.
- The Critic's value has not been measured.

## Future steps

- **In progress:** comparing this multi-agent pipeline with a single agent on accuracy, latency, reliability and cost.
- Evaluate with the Critic on and off: unsupported claims before and after, precision and recall of its flags, and added time.
- Ask for clarification on vague questions.
- Read full papers and pages.
- Prefer primary sources and drop low-scoring ones.
- Add follow-up questions, sign-in and saved history with PostgreSQL.
- Add automated tests.
