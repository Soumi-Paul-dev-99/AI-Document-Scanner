
import chromadb
import uuid

from openai import OpenAI

from config import (
    OPENAI_API_KEY,
    EMBEDDING_MODEL,
    CHROMA_DIR,
    COLLECTION_NAME
)

client = OpenAI(
    api_key=OPENAI_API_KEY
)

# ChromaDB connection

db_client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = db_client.get_or_create_collection(
    name=COLLECTION_NAME
)


# Create chunks

def create_chunks(text, chunk_size=1200, overlap=200):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        if chunk.strip():

            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# Generate embeddings

def generate_embeddings(text_list):

    response = client.embeddings.create(

        model=EMBEDDING_MODEL,

        input=text_list
    )

    return [
        item.embedding
        for item in response.data
    ]


# Store vectors

def store_vectors(chunks, file_name):

    # Remove old vectors of same file

    collection.delete(
        where={"source": file_name}
    )

    if not chunks:

        return 0

    embeddings = generate_embeddings(chunks)

    ids = [
        str(uuid.uuid4())
        for _ in chunks
    ]

    metadatas = [
        {"source": file_name}
        for _ in chunks
    ]

    collection.add(

        ids=ids,

        documents=chunks,

        embeddings=embeddings,

        metadatas=metadatas
    )

    return len(chunks)


# Search vectors

def search_vectors(question, top_k=4):

    if collection.count() == 0:

        return []

    query_embedding = generate_embeddings(
        [question]
    )[0]

    results = collection.query(

        query_embeddings=[query_embedding],

        n_results=min(top_k, collection.count()),

        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    output = []

    for i, document in enumerate(
        results["documents"][0]
    ):

        output.append({

            "document": document,

            "source": results["metadatas"][0][i]["source"],

            "distance": results["distances"][0][i]

        })

    return output



# Delete vectors

def delete_vectors(file_name):

    collection.delete(
        where={"source": file_name}
    )

    return True
