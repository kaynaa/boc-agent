# Bank of Canada Research Agent

**Status: in progress.** A LangGraph agent for questions about 2026 Bank of Canada Monetary Policy Reports. It can search the reports, returning page citations, or fetch published data from the Bank's Valet API.

## Run it
1. `uv venv --python 3.13` then `uv pip install -r requirements.txt`
2. `.venv\Scripts\python download_reports.py`
3. Copy `.env.example` to `.env` and add a Gemini API key
4. `.venv\Scripts\python agent.py "How did the inflation outlook change from April to October 2026?"`

## Limits
- Search uses TF-IDF, which matches words rather than meaning.
- Charts in the reports are not read.
- Not evaluated yet. Next: 30 questions comparing prompt-only, RAG and agent answers.
