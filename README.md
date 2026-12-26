# Bank of Canada Research Agent

**Status: in progress.** An AI agent that answers questions about 2026 Bank of Canada Monetary Policy Reports. It chooses between searching the reports, with page citations, and fetching published data from the Bank's Valet API.

Built with Claude Code: it scaffolded the project, and I wrote the retrieval function and the agent graph.

## How it works

```mermaid
graph TD
    start([Question]) --> model["model<br/>Gemini decides what to do next"]
    model -. "needs a tool" .-> tools["tools<br/>search_reports or get_data"]
    tools -- "result" --> model
    model -. "ready to answer" .-> finish([Answer with citations])
```

The model can go around this loop more than once, so one question can use both tools: the reports for what the Bank expected, and the data for what happened.

| Part | Built with | What it does |
|---|---|---|
| Agent loop | **LangGraph** (`StateGraph`, `ToolNode`) | Moves between the model and the tools until there is an answer |
| Model and tools | **LangChain** (`init_chat_model`, `@tool`) | Connects to Gemini and describes the tools to it |
| Retrieval (RAG) | **scikit-learn** (TF-IDF, cosine similarity) | Finds the 5 passages closest to the search, each labelled with its page |
| Data | **Bank of Canada Valet API** | Returns inflation, core inflation and the policy rate |

## Run it
1. `uv venv --python 3.13` then `uv pip install -r requirements.txt`
2. `.venv\Scripts\python download_reports.py`
3. Create a `.env` file with `GOOGLE_API_KEY=your-key` and `MODEL=google_genai:gemini-flash-lite-latest`
4. `.venv\Scripts\python agent.py "How did the inflation outlook change from April to October 2026?"`

## Limits
- Search uses TF-IDF, which matches words rather than meaning.
- Charts in the reports are not read.
- Not evaluated yet.

## Next steps
1. Write a set of hand-checked questions and score the agent on correct answers and correct citations.
2. Replace TF-IDF with transformer embeddings, and compare how often each finds the right page.
3. Try hybrid search, which combines the two.
