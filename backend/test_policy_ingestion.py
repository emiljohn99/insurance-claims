from pypdf import PdfReader
from pathlib import Path
import hashlib
from elasticsearch import Elasticsearch
from getpass import getpass
from services.embedding_service import generate_embedding

pdf_path = Path("C:/Users/emilk/insurance-claims/backend/policies/LIFE INSURANCE CORPORATION OF INDIA.pdf")

reader = PdfReader(pdf_path)

document_id = hashlib.sha256(
    pdf_path.read_bytes()
).hexdigest()

documents = []

for page_number, page in enumerate(reader.pages, start=1):

    text = page.extract_text() or ""

    if not text.strip():
        raise ValueError(f"No text found on page {page_number}")

    document = {
        "document_id": document_id,
        "insurer": "LIC",
        "product_name": "New Jeevan Shanti",
        "product_uin": "512N338V01",
        "page_number": page_number,
        "content": text.strip()
    }

    documents.append(document)

print("Total documents:", len(documents))
print(documents[12])

client = Elasticsearch(
    "https://localhost:9200",
    basic_auth=("elastic", getpass("Elastic password: ")),
    ca_certs="http_ca.crt"
)
INDEX_NAME = "insurance_policy_pages_v2"

mapping = {
    "properties": {
        "document_id": {"type": "keyword"},
        "insurer": {"type": "keyword"},
        "product_name": {"type": "keyword"},
        "product_uin": {"type": "keyword"},
        "page_number": {"type": "integer"},
        "content": {"type": "text"},

        "embedding": {
            "type": "dense_vector",
            "dims": 768,
            "index": True,
            "similarity": "cosine"
        }
    }
}

if not client.indices.exists(index=INDEX_NAME):
    client.indices.create(
        index=INDEX_NAME,
        mappings=mapping
    )

    print("Index created successfully")

for document in documents:

    document["embedding"] = generate_embedding(
        document["content"]
    )

    page_id = (
        f"{document['document_id']}:"
        f"{document['page_number']}"
    )

    client.index(
        index=INDEX_NAME,
        id=page_id,
        document=document
    )

    print(f"Indexed page {document['page_number']}")

client.indices.refresh(index=INDEX_NAME)

print("Policy ingestion completed")

search_text = "What happens when the insured person passes away?"

query_vector = generate_embedding(
    search_text,
    is_query=True
)

response = client.search(
    index=INDEX_NAME,
    size=3,
    query={
        "knn": {
            "field": "embedding",
            "query_vector": query_vector,
            "k": 3,
            "num_candidates": 21,
            "filter": {
                "term": {
                    "document_id": document_id
                }
            }
        }
    }
)

print("\nSEMANTIC SEARCH RESULTS")

for hit in response["hits"]["hits"]:

    print("\nPage:", hit["_source"]["page_number"])
    print("Score:", hit["_score"])
    print("Content:", hit["_source"]["content"][:500])