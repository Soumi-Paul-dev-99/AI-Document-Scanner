
import json

from fastmcp import FastMCP

from models.vector_model import search_vectors

from models.database_model import (
    get_all_documents,
    get_connection
)

mcp = FastMCP("AI Document Scanner")


# Tool 1: Search Documents

@mcp.tool
def search_documents(
    question: str,
    top_k: int = 4
) -> str:

    results = search_vectors(
        question,
        top_k
    )

    return json.dumps(
        results,
        ensure_ascii=False
    )


# Tool 2: List Documents

@mcp.tool
def list_documents() -> str:

    documents = get_all_documents()

    output = []

    for item in documents:

        output.append({

            "document_id": item[0],

            "file_name": item[1],

            "file_type": item[2],

            "upload_date": item[3]

        })

    return json.dumps(
        output,
        ensure_ascii=False
    )


# Tool 3: Get Document Details

@mcp.tool
def get_document_details(
    document_id: int
) -> str:

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT file_name, file_type, extracted_text

        FROM documents

        WHERE document_id = ?
    """, (document_id,))

    result = cursor.fetchone()

    conn.close()

    if result is None:

        return "Document not found"

    return json.dumps({

        "file_name": result[0],

        "file_type": result[1],

        "content": result[2]

    }, ensure_ascii=False)


if __name__ == "__main__":

    mcp.run()
