
import streamlit as st

from controllers.document_controller import (
    process_document,
    delete_uploaded_document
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

    # Initialize Chat History

    if "messages" not in st.session_state:

        st.session_state.messages = []

    if "confirm_delete_id" not in st.session_state:

        st.session_state.confirm_delete_id = None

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

                st.rerun()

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

    # Main Tabs

    tab1, tab2 = st.tabs([
        "AI Chat",
        "Uploaded Documents"
    ])

    # =================================
    # AI CHAT TAB
    # =================================

    with tab1:

        col1, col2 = st.columns([4, 1])

        with col1:

            st.subheader("Ask Your Documents")

        with col2:

            if st.button(
                "➕ New Chat",
                use_container_width=True
            ):

                st.session_state.messages = []

                st.rerun()

        st.divider()

        # Display Chat History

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

        # User Question

        question = st.chat_input(
            "Ask anything about your documents..."
        )

        if question:

            # User Message

            st.session_state.messages.append({

                "role": "user",

                "content": question

            })

            with st.chat_message("user"):

                st.markdown(question)

            # AI Response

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

            # Save AI Message

            st.session_state.messages.append({

                "role": "assistant",

                "content": answer,

                "sources": sources

            })

    # =================================
    # UPLOADED DOCUMENTS TAB
    # =================================

    with tab2:

        st.subheader("Uploaded Documents")

        documents = get_all_documents()

        if documents:

            for document in documents:

                document_id = document[0]

                file_name = document[1]

                file_type = document[2]

                upload_date = document[3]

                with st.expander(file_name):

                    st.write(
                        "Document ID:",
                        document_id
                    )

                    st.write(
                        "File Type:",
                        file_type
                    )

                    st.write(
                        "Upload Date:",
                        upload_date
                    )

                    # Delete Button

                    if st.session_state.confirm_delete_id == document_id:

                        st.warning(
                            f"Are you sure you want to delete {file_name}?"
                        )

                        col1, col2 = st.columns(2)

                        with col1:

                            if st.button(
                                "Yes, Delete",
                                key=f"confirm_{document_id}"
                            ):

                                result = delete_uploaded_document(
                                    document_id,
                                    file_name
                                )

                                if result["success"]:

                                    st.success(
                                        result["message"]
                                    )

                                    st.session_state.confirm_delete_id = None

                                    st.rerun()

                                else:

                                    st.error(
                                        result["message"]
                                    )

                        with col2:

                            if st.button(
                                "Cancel",
                                key=f"cancel_{document_id}"
                            ):

                                st.session_state.confirm_delete_id = None

                                st.rerun()

                    else:

                        if st.button(
                            "🗑️ Delete Document",
                            key=f"delete_{document_id}",
                            type="secondary"
                        ):

                            st.session_state.confirm_delete_id = document_id

                            st.rerun()

        else:

            st.info(
                "No documents uploaded yet."
            )
