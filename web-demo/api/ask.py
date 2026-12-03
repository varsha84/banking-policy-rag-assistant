# Vercel function: POST /api/ask  with  {"question": "..."}
# 1. Searches the policy chunks with a simple keyword score (BM25).
# 2. Returns the best passages with document, version and page.
# 3. If GROQ_API_KEY is set, a free hosted model also writes a short answer from those passages.
import json
import math
import os
import re
from http.server import BaseHTTPRequestHandler

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNKS_FILE = os.path.join(HERE, "..", "data", "chunks.json")

TOP_K = 3
MIN_SCORE = 3.5     # passages that score lower are dropped
MAX_QUESTION = 300

NOT_FOUND = "I could not find enough evidence in the policy documents to answer this."
NO_APPROVAL = ("I never approve customers or make compliance decisions. "
               "I can only show what the policy says, so the employee can decide.")

STOP_WORDS = set("""a an the is are was were be been of to in on for and or if do does did
i you we it this that with what which who how when where can may must should would
my our your their at by from as about into than then there bank""".split())

with open(CHUNKS_FILE, encoding="utf-8") as f:
    CHUNKS = json.load(f)


# A few everyday words that the policies write in another way
SYNONYMS = {
    "old": ["age", "older", "three", "month"],
    "ask": ["question"],
}


def tokenize(text):
    # lower case, words only, drop small filler words, cut a final "s" (fees -> fee)
    words = re.findall(r"[a-z0-9]+", text.lower())
    result = []
    for word in words:
        if word in STOP_WORDS or len(word) < 2:
            continue
        if len(word) > 3 and word.endswith("s"):
            word = word[:-1]
        result.append(word)
    return result


# Prepare the search index once, when the function starts
for chunk in CHUNKS:
    # The document title is searched too, so "business loan" finds the loan policy
    chunk["tokens"] = tokenize(chunk["title"] + " " + chunk["title"] + " " + chunk["text"])
AVG_LENGTH = sum(len(c["tokens"]) for c in CHUNKS) / len(CHUNKS)
DOC_COUNT = {}
for chunk in CHUNKS:
    for word in set(chunk["tokens"]):
        DOC_COUNT[word] = DOC_COUNT.get(word, 0) + 1


def score_chunk(question_words, chunk):
    # BM25: a word counts more if it is rare and appears often in this chunk
    k1 = 1.5
    b = 0.75
    total = 0.0
    length = len(chunk["tokens"])
    for word in set(question_words):
        count = chunk["tokens"].count(word)
        if count == 0:
            continue
        n = DOC_COUNT[word]
        idf = math.log(1 + (len(CHUNKS) - n + 0.5) / (n + 0.5))
        total += idf * count * (k1 + 1) / (count + k1 * (1 - b + b * length / AVG_LENGTH))
    return total


def question_words_with_synonyms(question):
    words = tokenize(question)
    extra = []
    for word in words:
        if word in SYNONYMS:
            extra = extra + SYNONYMS[word]
    return words + extra


def wants_old_versions(question):
    q = question.lower()
    return "v1.0" in q or "superseded" in q or "changed" in q or "old version" in q


def search(question):
    question_words = question_words_with_synonyms(question)
    use_old = wants_old_versions(question)

    scored = []
    for chunk in CHUNKS:
        if chunk["status"] == "superseded" and not use_old:
            continue
        s = score_chunk(question_words, chunk)
        if s >= MIN_SCORE:
            scored.append((s, chunk))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:TOP_K]


def write_answer_with_model(question, results):
    # Optional: only runs when GROQ_API_KEY is set in Vercel. Returns "" if anything fails.
    key = os.getenv("GROQ_API_KEY", "")
    if key == "":
        return ""

    sources = ""
    number = 1
    for s, chunk in results:
        sources += "[" + str(number) + "] " + chunk["doc_id"] + " v" + chunk["version"]
        sources += ", page " + str(chunk["page"]) + "\n" + chunk["text"] + "\n\n"
        number += 1

    prompt = ("You are an assistant for bank employees.\n"
              "Answer the question using ONLY the policy extracts below.\n"
              "After each statement, write the extract number in square brackets, like [1].\n"
              "If the extracts do not contain the answer, say: \"The documents do not contain enough evidence.\"\n"
              "Never approve a customer. Only explain what the policy says.\n\n"
              "Policy extracts:\n" + sources + "\nQuestion: " + question + "\n\nAnswer:")
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": "Bearer " + key},
            json={
                "model": os.getenv("LLM_MODEL", "llama-3.1-8b-instant"),
                "temperature": 0,
                "max_tokens": 500,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=25,
        )
        return response.json()["choices"][0]["message"]["content"]
    except Exception:
        return ""


def ask(question):
    question = question.strip()
    if question == "" or len(question) > MAX_QUESTION:
        return {"answer": "Please type a question (up to 300 characters).", "sources": [], "mode": "none"}

    if "approve" in question.lower():
        return {"answer": NO_APPROVAL, "sources": [], "mode": "refusal"}

    results = search(question)
    if len(results) == 0:
        return {"answer": NOT_FOUND, "sources": [], "mode": "none"}

    sources = []
    number = 1
    for s, chunk in results:
        sources.append({
            "number": number,
            "doc_id": chunk["doc_id"],
            "title": chunk["title"],
            "version": chunk["version"],
            "page": chunk["page"],
            "status": chunk["status"],
            "text": chunk["text"],
        })
        number += 1

    answer = write_answer_with_model(question, results)
    if answer != "":
        return {"answer": answer, "sources": sources, "mode": "model"}

    return {
        "answer": "These are the closest policy passages. They are shown as evidence, not as a decision.",
        "sources": sources,
        "mode": "evidence",
    }


class handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
            self.send_json(200, ask(str(data.get("question", ""))))
        except Exception:
            self.send_json(400, {"answer": "Bad request.", "sources": [], "mode": "none"})

    def do_GET(self):
        self.send_json(200, {"status": "ok", "chunks": len(CHUNKS)})
