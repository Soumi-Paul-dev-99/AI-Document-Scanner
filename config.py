
# import os
# from pathlib import Path
# from dotenv import load_dotenv

# load_dotenv()

# BASE_DIR = Path(__file__).resolve().parent

# UPLOAD_DIR = BASE_DIR / "uploads"

# DATABASE_DIR = BASE_DIR / "database"

# SQLITE_DB = DATABASE_DIR / "documents.db"

# CHROMA_DIR = DATABASE_DIR / "chromaDB"

# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# EMBEDDING_MODEL = "text-embedding-3-small"

# CHAT_MODEL = "gpt-4.1-mini"

# COLLECTION_NAME = "documents"

# UPLOAD_DIR.mkdir(exist_ok=True, parents=True)
# DATABASE_DIR.mkdir(exist_ok=True, parents=True)
# CHROMA_DIR.mkdir(exist_ok=True, parents=True)

# if not OPENAI_API_KEY:
#     raise ValueError("OPENAI_API_KEY not found")


# UPLOAD_DIR.mkdir(exist_ok=True, parents=True)
# DATABASE_DIR.mkdir(exist_ok=True, parents=True)
# CHROMA_DIR.mkdir(exist_ok=True, parents=True)

# # MCP Server Path
# MCP_SERVER_PATH = BASE_DIR / "mcp_server.py"

# if not OPENAI_API_KEY:
#     raise ValueError("OPENAI_API_KEY not found")



import os
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIR = BASE_DIR / "uploads"
DATABASE_DIR = BASE_DIR / "database"

SQLITE_DB = DATABASE_DIR / "documents.db"
CHROMA_DIR = DATABASE_DIR / "chromaDB"

# Load API Key from environment or Streamlit Secrets
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    try:
        OPENAI_API_KEY = st.secrets["OPENAI_API_KEY"]
    except (KeyError, FileNotFoundError):
        OPENAI_API_KEY = None

EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4.1-mini"
COLLECTION_NAME = "documents"

UPLOAD_DIR.mkdir(exist_ok=True, parents=True)
DATABASE_DIR.mkdir(exist_ok=True, parents=True)
CHROMA_DIR.mkdir(exist_ok=True, parents=True)

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found")

MCP_SERVER_PATH = BASE_DIR / "mcp_server.py"
