from pathlib import Path

import pymupdf
from bs4 import BeautifulSoup


RAW_DATA_DIR = Path("data/raw")


def load_pdf(file_path: Path) -> list[dict]:
    """Extract text from a PDF, keeping one document per page."""

    documents = []

    pdf = pymupdf.open(file_path)

    for page_number, page in enumerate(pdf, start=1):
        text = page.get_text("text").strip()

        if text:
            documents.append({
                "content": text,
                "metadata": {
                    "source": file_path.name,
                    "file_type": "pdf",
                    "page": page_number
                }
            })

    pdf.close()

    return documents


def load_html(file_path: Path) -> list[dict]:
    """Extract text from an HTML document."""

    html = file_path.read_text(encoding="utf-8")

    soup = BeautifulSoup(html, "html.parser")

    for element in soup(["script", "style", "nav", "footer", "header"]):
        element.decompose()

    title = soup.title.get_text(strip=True) if soup.title else file_path.stem

    content = soup.get_text(separator="\n", strip=True)

    if not content:
        return []

    return [{
        "content": content,
        "metadata": {
            "source": file_path.name,
            "file_type": "html",
            "title": title
        }
    }]


def load_documents() -> list[dict]:
    """Load every supported document from the raw data folder."""

    documents = []

    for file_path in RAW_DATA_DIR.iterdir():

        if file_path.suffix.lower() == ".pdf":
            documents.extend(load_pdf(file_path))

        elif file_path.suffix.lower() in [".html", ".htm"]:
            documents.extend(load_html(file_path))

    return documents


if __name__ == "__main__":
    documents = load_documents()

    print("DOCUMENT LOADING RESULTS")
    print("------------------------")
    print("Total extracted documents:", len(documents))

    for document in documents:
        metadata = document["metadata"]
        print(
            f"Source: {metadata['source']} | "
            f"Type: {metadata['file_type']} | "
            f"Characters: {len(document['content'])}"
        )
