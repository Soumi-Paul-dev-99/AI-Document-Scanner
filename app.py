
from views.home import render_app

from models.database_model import create_tables

if __name__ == "__main__":

    # Create SQLite tables

    create_tables()

    # Run Streamlit application

    render_app()
