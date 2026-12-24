
import sqlite3

from config import SQLITE_DB


def get_connection():

    conn = sqlite3.connect(str(SQLITE_DB))

    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# Create tables

def create_tables():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (

            document_id INTEGER PRIMARY KEY AUTOINCREMENT,

            file_name TEXT UNIQUE,

            file_type TEXT,

            upload_date TEXT DEFAULT CURRENT_TIMESTAMP,

            extracted_text TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS document_chunks (

            chunk_id INTEGER PRIMARY KEY AUTOINCREMENT,

            document_id INTEGER,

            chunk_text TEXT,

            FOREIGN KEY(document_id)
            REFERENCES documents(document_id)
            ON DELETE CASCADE
        )
    """)

    conn.commit()

    conn.close()


# Insert document

def insert_document(file_name, file_type, extracted_text):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO documents
        (file_name, file_type, extracted_text)

        VALUES (?, ?, ?)

        ON CONFLICT(file_name) DO UPDATE SET

        file_type = excluded.file_type,

        extracted_text = excluded.extracted_text,

        upload_date = CURRENT_TIMESTAMP
    """, (file_name, file_type, extracted_text))

    cursor.execute("""
        SELECT document_id FROM documents
        WHERE file_name = ?
    """, (file_name,))

    document_id = cursor.fetchone()[0]

    conn.commit()

    conn.close()

    return document_id


# Insert chunks

def insert_chunks(document_id, chunks):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM document_chunks
        WHERE document_id = ?
    """, (document_id,))

    for chunk in chunks:

        cursor.execute("""
            INSERT INTO document_chunks
            (document_id, chunk_text)

            VALUES (?, ?)
        """, (document_id, chunk))

    conn.commit()

    conn.close()


# Read all documents

def get_all_documents():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT document_id, file_name,
        file_type, upload_date

        FROM documents
        ORDER BY document_id DESC
    """)

    records = cursor.fetchall()

    conn.close()

    return records


# Get document count

def get_document_count():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM documents
    """)

    count = cursor.fetchone()[0]

    conn.close()

    return count



# Delete document

def delete_document(document_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM documents
        WHERE document_id = ?
    """, (document_id,))

    deleted = cursor.rowcount

    conn.commit()

    conn.close()

    return deleted > 0
