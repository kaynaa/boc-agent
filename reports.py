"""Turn the PDFs into small text chunks that remember their report and page."""
from pathlib import Path

from pypdf import PdfReader

FOLDER = Path(__file__).parent / "reports"


def split_text(text, size=1000, overlap=200):
    """Split text into overlapping pieces, so a sentence cut in one is whole in the next."""
    text = " ".join(text.split())
    pieces = []
    start = 0
    while start < len(text):
        pieces.append(text[start:start + size])
        if start + size >= len(text):
            break
        start += size - overlap
    return pieces


def load_chunks(folder=FOLDER):
    """Return a list of {"report", "page", "text"}. Page is the PDF page, counted from 1."""
    chunks = []
    for path in sorted(Path(folder).glob("*.pdf")):
        for number, page in enumerate(PdfReader(path).pages, start=1):
            for piece in split_text(page.extract_text() or ""):
                chunks.append({"report": path.stem, "page": number, "text": piece})
    if not chunks:
        raise FileNotFoundError("No reports found. Run: python download_reports.py")
    return chunks
