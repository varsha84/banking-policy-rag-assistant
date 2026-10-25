#This file reads the database that ingest.py builds.
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
import config
from langchain_ollama import ChatOllama
import re
# The same number-maker that ingest.py used. It must be the same model.
embeddings = HuggingFaceEmbeddings(
    model_name=config.EMBEDDING_MODEL,
    encode_kwargs={"normalize_embeddings": True},
)

# Open the database that ingest.py saved
store = Chroma(
    collection_name=config.COLLECTION,
    embedding_function=embeddings,
    persist_directory=config.CHROMA_FOLDER,
)

# The writer: Ollama running on your own computer. temperature=0 means stick to the facts.
#llm = ChatOllama(model=config.LLM_MODEL, temperature=0)
llm = ChatOllama(model=config.LLM_MODEL, temperature=0, keep_alive="30m")

NOT_FOUND = "I could not find enough evidence in the policy documents to answer this."

ANSWER_PROMPT = """You are an assistant for bank employees.
Answer the question using ONLY the policy extracts below.
After each statement, write the extract number in square brackets, like [1].
If the extracts do not contain the answer, say: "The documents do not contain enough evidence."
Never approve a customer. Only explain what the policy says.

Policy extracts:
{sources}

Question: {question}

Answer:"""
def search(question):
    # Find the closest chunks, but only from current policies
    results = store.similarity_search_with_relevance_scores(
        question,
        k=config.TOP_K,
        filter={"status": "current"},
    )

    # Keep only chunks that are close enough
    good_results = []
    for chunk, score in results:
        if score >= config.MIN_SCORE:
            good_results.append((chunk, score))
    return good_results

def format_sources(results):
    # Put a number in front of each chunk, so Ollama can cite it as [1], [2]...
    text = ""
    number = 1
    for chunk, score in results:
        m = chunk.metadata
        text = text + "[" + str(number) + "] " + m["doc_id"] + " v" + m["version"]
        text = text + ", page " + str(m["page"]) + "\n"
        text = text + chunk.page_content + "\n\n"
        number = number + 1
    return text


def ask(question):
    results = search(question)

    # Nothing found? Say so honestly instead of guessing.
    if len(results) == 0:
        return NOT_FOUND, []

    prompt = ANSWER_PROMPT.format(sources=format_sources(results), question=question)
    response = llm.invoke(prompt)
    return response.content, results


if __name__ == "__main__":
    while True:
        question = input("\nAsk a question (press Enter to quit): ")
        if question == "":
            break

        answer, results = ask(question)

        print("\nANSWER:")
        print(answer)

        # Find which numbers the answer mentioned, like [1] or [3]
        cited_numbers = set(re.findall(r"\[(\d+)\]", answer))

        print("\nSOURCES USED:")
        number = 1
        for chunk, score in results:
            if str(number) in cited_numbers:
                m = chunk.metadata
                print("[" + str(number) + "]", m["doc_id"], "v" + m["version"], "| page", m["page"])
            number = number + 1