from sentence_transformers import SentenceTransformer

from src.chunker import split_documents
from src.loader import load_documents


MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

# Load the embedding model
model = SentenceTransformer(MODEL_NAME)


def generate_embeddings(texts: list[str]):
    """Convert a list of text chunks into numerical vectors."""

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return embeddings


if __name__ == "__main__":
    documents = load_documents()
    chunks = split_documents(documents)

    texts = [chunk["content"] for chunk in chunks]

    embeddings = generate_embeddings(texts)

    print("\nEMBEDDING RESULTS")
    print("-----------------")
    print("Model:", MODEL_NAME)
    print("Number of chunks:", len(texts))
    print("Embedding shape:", embeddings.shape)
    print("Vector dimensions:", embeddings.shape[1])
    print("First vector (first 10 values):", embeddings[0][:10])
