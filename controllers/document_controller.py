
from models.database_model import delete_document
from models.vector_model import delete_vectors
import os

from models.document_model import extract_document

from models.database_model import (
    insert_document,
    insert_chunks
)

from models.vector_model import (
    create_chunks,
    store_vectors
)

from config import UPLOAD_DIR


def process_document(file_name, file_bytes):

    try:

        # Step 1: Save uploaded file

        file_path = UPLOAD_DIR / file_name

        with open(file_path, "wb") as file:

            file.write(file_bytes)

        # Step 2: Extract document text

        extracted_text = extract_document(
            file_name,
            file_bytes
        )

        # Step 3: Insert into SQLite

        extension = file_name.split(".")[-1].lower()

        document_id = insert_document(

            file_name,

            extension,

            extracted_text
        )

        # Step 4: Create chunks

        chunks = create_chunks(
            extracted_text
        )

        # Step 5: Store chunks in SQLite

        insert_chunks(
            document_id,
            chunks
        )

        # Step 6: Store vectors in ChromaDB

        total_chunks = store_vectors(
            chunks,
            file_name
        )

        return {

            "success": True,

            "message": "Document processed successfully",

            "chunks": total_chunks,

            "document_id": document_id

        }

    except Exception as e:

        return {

            "success": False,

            "message": str(e)

        }



# Delete Uploaded Document

def delete_uploaded_document(document_id, file_name):

    try:

        # Step 1: Delete vectors from ChromaDB

        delete_vectors(file_name)

        # Step 2: Delete document from SQLite

        deleted = delete_document(document_id)

        if not deleted:

            return {
                "success": False,
                "message": "Document not found"
            }

        # Step 3: Delete original file

        file_path = UPLOAD_DIR / file_name

        if file_path.exists():

            os.remove(file_path)

        return {
            "success": True,
            "message": "Document deleted successfully"
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }
