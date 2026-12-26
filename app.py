import streamlit as st
from db import connect, init_db
from pipeline import new_query, research

LIMIT = 5

st.set_page_config(page_title="Quill", page_icon="🪶")
init_db()

st.title("Quill")
st.caption("Plans, searches, writes, then checks its own answer.")
st.caption("AI-generated. Check important claims against the sources.")
st.session_state.setdefault("count", 0)
question = st.chat_input("Ask a research question", max_chars=300)

if question:
    if st.session_state.count >= LIMIT:
        st.warning("Question limit reached for this visit.")
        st.stop()
    st.session_state.count += 1
    st.chat_message("user").write(question)

    try:
        with st.status("Working...") as progress:
            query_id = new_query(question)
            answer, status, revisions = research(query_id, question, st.write)
            progress.update(label="Done", state="complete")
    except (Exception, SystemExit) as error:
        print(error)   # details stay in the server log
        st.error("Something went wrong, or a service is busy. Please try again later.")
        st.stop()

    with st.chat_message("assistant"):
        st.markdown(answer)
        if status in ("unclear", "no_sources"):
            st.stop()
        if status == "failed":
            st.warning("The Critic still had concerns about this answer.")

        db = connect()
        with st.expander(f"Critic feedback ({revisions} revisions)"):
            for (text,) in db.execute(
                "SELECT output_text FROM agent_outputs WHERE query_id = ? "
                "AND agent_name = 'critic' ORDER BY id", (query_id,)):
                st.markdown(text)
        with st.expander("Sources", expanded=True):
            for i, (title, url) in enumerate(db.execute(
                "SELECT title, url FROM sources WHERE query_id = ? "
                "ORDER BY relevance_score DESC", (query_id,)), 1):
                st.markdown(f"[{i}] [{title}]({url})")
        db.close()