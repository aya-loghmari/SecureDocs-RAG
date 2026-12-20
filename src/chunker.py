from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.loader import load_documents


CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


def split_documents(documents: list[dict]) -> list[dict]:
    """Split extracted documents into smaller chunks."""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []

    for document in documents:
        text_chunks = splitter.split_text(document["content"])

        for index, chunk_text in enumerate(text_chunks):
            chunks.append({
                "content": chunk_text,
                "metadata": {
                    **document["metadata"],
                    "chunk_index": index
                }
            })

    return chunks


if __name__ == "__main__":
    documents = load_documents()
    chunks = split_documents(documents)

    print("CHUNKING RESULTS")
    print("----------------")
    print("Chunk size:", CHUNK_SIZE)
    print("Chunk overlap:", CHUNK_OVERLAP)
    print("Original documents:", len(documents))
    print("Total chunks:", len(chunks))

    if chunks:
        lengths = [len(chunk["content"]) for chunk in chunks]

        print("Average chunk length:", round(sum(lengths) / len(lengths)))
        print("Shortest chunk:", min(lengths))
        print("Longest chunk:", max(lengths))

        print("\nFIRST CHUNK")
        print("-----------")
        print("Source:", chunks[0]["metadata"]["source"])
        print("Metadata:", chunks[0]["metadata"])
        print("Content:", chunks[0]["content"][:300])
