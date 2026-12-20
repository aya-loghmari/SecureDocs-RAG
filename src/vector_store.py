from pathlib import Path

import chromadb

from src.loader import load_documents
from src.chunker import split_documents
from src.embeddings import generate_embeddings


DB_PATH = Path("data/chroma_db")
COLLECTION_NAME = "securedocs_knowledge"


def create_vector_store():
    """Create or update the ChromaDB collection."""

    documents = load_documents()
    chunks = split_documents(documents)

    texts = [chunk["content"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]
    ids = [f"chunk_{i}" for i in range(len(chunks))]

    print("Generating embeddings...")
    embeddings = generate_embeddings(texts)

    client = chromadb.PersistentClient(path=str(DB_PATH))

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    collection.upsert(
        ids=ids,
        documents=texts,
        metadatas=metadatas,
        embeddings=embeddings.tolist()
    )

    print("\nVECTOR STORE RESULTS")
    print("--------------------")
    print("Collection:", COLLECTION_NAME)
    print("Stored chunks:", collection.count())
    print("Database location:", DB_PATH)

    return collection


def search_similar_chunks(collection, question: str, top_k: int = 3):
    """Retrieve the most relevant chunks for a question."""

    query_embedding = generate_embeddings([question])

    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    return results


if __name__ == "__main__":
    collection = create_vector_store()

    test_question = "Comment sécuriser l'authentification d'une API ?"

    print("\nRETRIEVAL TEST")
    print("--------------")
    print("Question:", test_question)

    results = search_similar_chunks(collection, test_question)

    for i, document in enumerate(results["documents"][0]):
        metadata = results["metadatas"][0][i]
        distance = results["distances"][0][i]

        print(f"\nResult {i + 1}")
        print("Source:", metadata["source"])
        print("Page:", metadata.get("page", "Not applicable"))
        print("Distance:", round(distance, 4))
        print("Content:", document[:300])
