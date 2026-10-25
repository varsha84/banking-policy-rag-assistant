from langchain_huggingface import HuggingFaceEmbeddings

# The number-maker (a Hugging Face model, downloaded the first time)
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    encode_kwargs={"normalize_embeddings": True},
)

# Three sentences: one question, one that answers it, one that is unrelated
sentences = [
    "Which documents are required to open a business account?",
    "The customer must provide a CVR extract and photo ID.",
    "The bank sells mortgage loans for houses.",
]

# Turn each sentence into a list of numbers
numbers = embeddings.embed_documents(sentences)

print("Each sentence became", len(numbers[0]), "numbers")
print("First 5 numbers of the question:", numbers[0][:5])


def closeness(a, b):
    # Multiply the numbers pair by pair and add them up.
    # Bigger result = the two sentences mean something more similar.
    total = 0
    for x, y in zip(a, b):
        total = total + x * y
    return total


print()
print("Question vs the answer sentence:  ", round(closeness(numbers[0], numbers[1]), 2))
print("Question vs the mortgage sentence:", round(closeness(numbers[0], numbers[2]), 2))