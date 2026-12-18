from ollama import Client

MODEL_NAME = "nomic-embed-text:v1.5"

client = Client(host="http://127.0.0.1:11434")


def generate_embedding(text: str, is_query: bool = False):

    if is_query:
        prefix = "search_query: "
    else:
        prefix = "search_document: "

    response = client.embed(
        model=MODEL_NAME,
        input=prefix + text,
        truncate=False
    )

    return response.embeddings[0]