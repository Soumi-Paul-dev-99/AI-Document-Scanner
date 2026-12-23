
import streamlit as st

from controllers.document_controller import (
    process_document
)

from controllers.chat_controller import (
    ask_question
)

from models.database_model import (
    get_all_documents,
    get_document_count
)


def render_app():

    st.set_page_config(
        page_title="AI Document Scanner",
        page_icon="📄",
        layout="wide"
    )

    st.title("📄 AI Document Scanner")

    st.write(
        "Upload documents and ask questions "
        "using OpenAI + RAG + MCP"
    )

    # Sidebar

    with st.sidebar:

        st.header("Upload Documents")

        uploaded_files = st.file_uploader(

            "Choose Documents",

            type=[
                "pdf",
                "xlsx",
                "xls",
                "csv",
                "docx",
                "txt"
            ],

            accept_multiple_files=True
        )

        if st.button(
            "Process Documents",
            use_container_width=True
        ):

            if uploaded_files:

                for uploaded_file in uploaded_files:

                    with st.spinner(
                        f"Processing {uploaded_file.name}..."
                    ):

                        result = process_document(

                            uploaded_file.name,

                            uploaded_file.getvalue()
                        )

                    if result["success"]:

                        st.success(
                            uploaded_file.name
                            + " uploaded successfully"
                        )

                        st.write(
                            "Chunks:",
                            result["chunks"]
                        )

                    else:

                        st.error(
                            result["message"]
                        )

            else:

                st.warning(
                    "Please upload documents"
                )

        st.divider()

        st.subheader("Document Statistics")

        st.metric(
            "Total Documents",
            get_document_count()
        )

    # Main section

    tab1, tab2 = st.tabs([
        "AI Chat",
        "Uploaded Documents"
    ])

    # Chat tab

    with tab1:

        st.subheader("Ask Your Documents")

        if "messages" not in st.session_state:

            st.session_state.messages = []

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):

                st.markdown(
                    message["content"]
                )

                if message.get("sources"):

                    st.caption(
                        "Sources: "
                        + ", ".join(message["sources"])
                    )

        question = st.chat_input(
            "Ask anything about your documents..."
        )

        if question:

            st.session_state.messages.append({

                "role": "user",

                "content": question

            })

            with st.chat_message("user"):

                st.markdown(question)

            with st.chat_message("assistant"):

                with st.spinner(
                    "Searching documents..."
                ):

                    answer, sources = ask_question(
                        question
                    )

                st.markdown(answer)

                if sources:

                    st.caption(
                        "Sources: "
                        + ", ".join(sources)
                    )

            st.session_state.messages.append({

                "role": "assistant",

                "content": answer,

                "sources": sources

            })

    # Document tab

    with tab2:

        st.subheader("Uploaded Documents")

        documents = get_all_documents()

        if documents:

            for document in documents:

                with st.expander(document[1]):

                    st.write(
                        "Document ID:",
                        document[0]
                    )

                    st.write(
                        "File Type:",
                        document[2]
                    )

                    st.write(
                        "Upload Date:",
                        document[3]
                    )

        else:

            st.info("No documents uploaded yet.")
