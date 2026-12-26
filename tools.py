"""The two tools the agent can choose between."""
from functools import lru_cache

import requests
from langchain_core.tools import tool
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from reports import load_chunks

SERIES = {
    "inflation": "STATIC_TOTALCPICHANGE",  # total CPI, % change from a year earlier
    "core_trim": "CPI_TRIM",
    "core_median": "CPI_MEDIAN",
    "policy_rate": "V39079",  # target for the overnight rate, daily
}


@lru_cache(maxsize=1)
def get_index():
    """Build the search index once: chunks, the fitted vectorizer, and the TF-IDF matrix."""
    chunks = load_chunks()
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(chunk["text"] for chunk in chunks)
    return chunks, vectorizer, matrix


def find_chunks(query, k=5):
    """Return the k chunks most similar to the query, best first."""
    chunks, vectorizer, matrix = get_index()
    query_vector = vectorizer.transform([query])
    similarity = cosine_similarity(query_vector, matrix)[0]
    order = similarity.argsort()
    order = order[::-1][:k]
    return [chunks[i] for i in order]

@tool
def search_reports(query: str) -> str:
    """Search 2026 Bank of Canada Monetary Policy Reports for forecasts, reasoning and outlook."""
    return "\n\n".join(
        f"[{c['report']}, PDF p. {c['page']}]\n{c['text']}" for c in find_chunks(query)
    )


@tool
def get_data(name: str, start_date: str, end_date: str) -> str:
    """Get actual published numbers from the Bank of Canada.

    name: inflation, core_trim, core_median or policy_rate.
    Dates are YYYY-MM-DD.
    """
    if name not in SERIES:
        return f"Unknown name. Choose from: {', '.join(SERIES)}"
    code = SERIES[name]
    response = requests.get(
        f"https://www.bankofcanada.ca/valet/observations/{code}/json",
        params={"start_date": start_date, "end_date": end_date},
        timeout=30,
    )
    if not response.ok:
        return f"The data request failed (HTTP {response.status_code}). Check the dates."
    rows = [(o["d"], o[code]["v"]) for o in response.json()["observations"] if code in o]
    if name == "policy_rate":  # daily, so keep only the first day and each change
        rows = [r for i, r in enumerate(rows) if i == 0 or r[1] != rows[i - 1][1]]
    if not rows:
        return "No data for those dates."
    return f"{name} (%), Bank of Canada Valet series {code}\n" + "\n".join(
        f"{day}: {value}" for day, value in rows
    )


TOOLS = [search_reports, get_data]
