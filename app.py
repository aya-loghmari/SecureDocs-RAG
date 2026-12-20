import streamlit as st

from src.generator import answer_question, get_collection


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="SecureDocs AI",
    page_icon="🔐",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM STYLE
# --------------------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }

    .block-container {
        max-width: 1000px;
        padding-top: 2rem;
    }

    .app-title {
        font-size: 2.5rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0;
    }

    .app-subtitle {
        color: #9ca3af;
        font-size: 1rem;
        margin-top: 5px;
    }

    .info-card {
        background-color: #1b2330;
        padding: 16px;
        border-radius: 12px;
        border: 1px solid #303b4b;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD VECTOR STORE
# --------------------------------------------------

@st.cache_resource
def load_collection():
    return get_collection()


try:
    collection = load_collection()
    database_ready = True
except Exception as error:
    database_ready = False
    st.error(f"Could not connect to the knowledge base: {error}")


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.title("🔐 SecureDocs AI")

    st.caption("Your AI assistant for application and API security.")

    st.divider()

    st.subheader("Settings")

    diagnostic_mode = st.toggle(
        "Diagnostic mode",
        value=False,
        help="Display the retrieved chunks used to generate answers."
    )

    st.divider()

    st.subheader("Knowledge base")

    if database_ready:
        st.success("Vector database connected")
        st.metric("Stored chunks", collection.count())
    else:
        st.error("Database unavailable")

    st.divider()

    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption("Powered by OWASP documentation, ChromaDB and Groq.")


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.markdown(
    '<p class="app-title">SecureDocs AI</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="app-subtitle">'
    'Ask questions about web application and API security. '
    'Get answers grounded in official OWASP documentation.'
    '</p>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# DISPLAY CONVERSATION HISTORY
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            sources = message.get("sources", [])

            if sources:
                with st.expander("📚 Sources"):
                    for source in sources:
                        page = source["page"]

                        page_info = (
                            f"Page {page}"
                            if page is not None
                            else "HTML document"
                        )

                        st.markdown(
                            f"**[{source['id']}]** "
                            f"`{source['source']}` — {page_info}"
                        )

            else:
                st.warning("No supporting sources were retrieved.")

            if diagnostic_mode and message.get("retrieved_chunks"):

                with st.expander("🔍 Retrieved chunks (Diagnostic mode)"):

                    for index, chunk in enumerate(
                        message["retrieved_chunks"], start=1
                    ):

                        metadata = chunk["metadata"]

                        st.markdown(f"**Chunk {index}**")
                        st.caption(
                            f"Source: {metadata['source']} | "
                            f"Chunk index: {metadata['chunk_index']} | "
                            f"Distance: {chunk['distance']:.4f}"
                        )

                        st.text(chunk["content"])

                        st.divider()


# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

question = st.chat_input(
    "Ask a question about application or API security..."
)


if question:

    greetings = [
        "hello",
        "hi",
        "hey",
        "bonjour",
        "salut",
        "good morning",
        "good afternoon",
        "good evening"
    ]

    if question.strip().lower().rstrip("!.,?") in greetings:

        greeting_answer = (
            "Hello! 👋 I'm SecureDocs AI, your assistant for "
            "web application and API security. "
            "Ask me anything about the OWASP documentation "
            "in my knowledge base!"
        )

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        st.session_state.messages.append({
            "role": "assistant",
            "content": greeting_answer,
            "sources": [],
            "retrieved_chunks": []
        })

        st.rerun()

    if not database_ready:
        st.error("The knowledge base is not available.")
        st.stop()

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate answer
    with st.chat_message("assistant"):

        with st.spinner("Searching documents and generating an answer..."):

            try:
                result = answer_question(
                    question,
                    collection,
                    top_k=5
                )

                answer = result["answer"]

                st.markdown(answer)

                sources = result["sources"]
                retrieved_chunks = result["retrieved_chunks"]

                if sources:

                    with st.expander("📚 Sources", expanded=True):

                        for source in sources:

                            page = source["page"]

                            page_info = (
                                f"Page {page}"
                                if page is not None
                                else "HTML document"
                            )

                            st.markdown(
                                f"**[{source['id']}]** "
                                f"`{source['source']}` — {page_info}"
                            )

                else:
                    st.warning(
                        "The available documents did not provide "
                        "sufficient information."
                    )

                if diagnostic_mode and retrieved_chunks:

                    with st.expander(
                        "🔍 Retrieved chunks (Diagnostic mode)",
                        expanded=True
                    ):

                        for index, chunk in enumerate(
                            retrieved_chunks, start=1
                        ):

                            metadata = chunk["metadata"]

                            st.markdown(f"**Chunk {index}**")

                            st.caption(
                                f"Source: {metadata['source']} | "
                                f"Chunk index: {metadata['chunk_index']} | "
                                f"Distance: {chunk['distance']:.4f}"
                            )

                            st.text(chunk["content"])

                            st.divider()

                # Save assistant response in session history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                    "retrieved_chunks": retrieved_chunks
                })

            except Exception as error:
                st.error(f"An error occurred: {error}")
