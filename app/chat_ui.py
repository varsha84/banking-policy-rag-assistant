import streamlit as st                       # the tool that builds the web page
from rag_pipeline import ask                 # reuse the ask() function you already built

st.title("Nordhavn Bank Policy Assistant")
st.caption("Fictional documents. Evidence only, never an approval.")

question = st.chat_input("Ask about a banking policy...")   # the typing box at the bottom

if question:
    with st.chat_message("user"):            # the user's speech bubble
        st.write(question)

    with st.chat_message("assistant"):       # the assistant's speech bubble
        with st.spinner("Searching the policies..."):
            answer, results = ask(question)  # same function as in the terminal
        st.write(answer)

        if results:
            with st.expander("Sources"):     # a click-to-open box for citations
                for i, (doc, score) in enumerate(results, start=1):
                    m = doc.metadata
                    st.write(f"[{i}] {m['doc_id']} v{m['version']} | page {m['page']}")