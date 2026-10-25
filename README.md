# Banking Policy RAG Assistant

An assistant for bank employees that answers questions from internal policy PDFs and shows where each answer comes from: **document, version and page**.

If the documents do not contain enough evidence, it says so instead of guessing. It never approves a customer. It only presents policy evidence for the employee to review.

> **All documents and the bank (Nordhavn Bank A/S) are fictional**, created for this portfolio project.

![Chat screen](images/chat_screen.png)

## The problem

A bank adviser needs the requirements for opening a business account. The answer is somewhere in dozens of policy PDFs, and some of them are outdated. The customer is waiting, and a wrong answer can become a compliance problem.

## What it does

- Answers questions in plain language using only the policy documents
- Cites the source for every answer (document, version, page)
- Ignores superseded policy versions in normal searches
- Replies "not enough evidence" when the documents do not cover the question
- Refuses to approve customers or make compliance decisions

Example questions:

- What documents are required to open a business account for an ApS?
- What extra documents does a foreign company need?
- What approvals are required for a politically exposed person (PEP)?
- What do I do with a confirmed sanctions hit?

## How it works

```mermaid
flowchart LR
    A[Policy PDFs] --> B[Extract and clean text]
    B --> C[Split into chunks + metadata]
    C --> D[Embeddings]
    D --> E[(Chroma vector database)]
    F[Employee question] --> G[Embed question]
    G --> H[Search top matches]
    E --> H
    H --> I[Ollama LLM writes answer from the matches]
    I --> J[Answer with citations]
```

The work is split in two steps:

1. **Ingest (once):** read the PDFs, clean the text, cut it into chunks, attach metadata, turn each chunk into numbers (embeddings) and store them in Chroma.
2. **Ask (every question):** turn the question into numbers, find the closest chunks, and let the local LLM write an answer using only those chunks.

## Tech stack

| Layer | Tool |
|---|---|
| Language | Python |
| PDF reading | pypdf |
| Embeddings | Hugging Face `sentence-transformers/all-MiniLM-L6-v2` |
| Vector database | ChromaDB |
| Orchestration | LangChain |
| Local LLM | Ollama (`llama3`) |
| Interface | Streamlit |

## Project structure

```
RAG_app/
├── app/
│   ├── config.py          # paths and settings (models, chunk size, TOP_K)
│   ├── ingest.py          # builds the database from the PDFs
│   ├── rag_pipeline.py    # search + answer logic
│   └── chat_ui.py         # Streamlit chat screen
├── data/
│   └── policies/          # 25 fictional policy PDFs
├── docs/
│   └── test_questions.md  # 23 test questions
├── experiments/           # early embedding experiments
├── images/                # screenshots used in this README
├── requirements.txt
└── README.md
```

## Run it locally

You need Python 3.10 or newer and [Ollama](https://ollama.com) installed.

```
git clone <your-repository-url>
cd RAG_app

python -m venv venv
venv\Scripts\activate          # Windows PowerShell
pip install -r requirements.txt

ollama pull llama3
```

Build the database once (and again only when documents, chunk settings or the embedding model change):

```
python app\ingest.py
```

Start the chat screen:

```
streamlit run app\chat_ui.py
```

Then open http://localhost:8501.

You can also test in the terminal with `python app\rag_pipeline.py`.

## Settings (`app/config.py`)

| Setting | Value | Meaning |
|---|---|---|
| `CHUNK_SIZE` | 800 | Characters per chunk |
| `CHUNK_OVERLAP` | 150 | Characters shared between neighbouring chunks |
| `TOP_K` | 5 | Chunks sent to the LLM per question |
| `MIN_SCORE` | 0.20 | Matches scoring lower are dropped |
| `EMBEDDING_MODEL` | all-MiniLM-L6-v2 | Needs a re-ingest if changed |
| `LLM_MODEL` | llama3 | Can be changed without a re-ingest |

## Design decisions

- **Metadata on every chunk** (document id, version, status, page). This makes citations possible and lets search skip superseded versions.
- **Answer only from retrieved text.** The prompt tells the model to cite chunks as [1], [2] and to say "not enough evidence" otherwise.
- **No approvals.** The assistant presents policy evidence. The decision stays with the employee.
- **Local model.** Documents are not sent to an external model API. Actual data privacy still depends on the surrounding environment and configuration.
- **Absolute paths** built from the project folder, so the app works no matter where it is started from.

## Testing

`docs/test_questions.md` contains 23 questions in five groups: core account opening, special customers, version handling, near-miss documents that must not be used, and questions that must return "not enough evidence".

Results: _to be filled in (Pass / Fail per question)._

## Known limitations

- For some questions the FAQ document ranks above the official procedure. Retrieval quality needs tuning (for example title in chunk text, reranking, or preferring main policies).
- Answer speed depends on the computer, because `llama3` runs locally.
- Policy version comparison is not built yet.
- English documents only.

## Roadmap

- Checklist mode (answer as a to-do list)
- Comparison between policy versions (v1.0 against v2.0)
- Retrieval tuning and reranking
- Upload your own PDFs from the chat screen

## Disclaimer

This is a portfolio project built on fictional documents. It is not a real banking tool and must not be used for real compliance decisions.
