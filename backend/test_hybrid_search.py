from elasticsearch import Elasticsearch
from getpass import getpass
from pathlib import Path
import hashlib

from services.retrieval_service import hybrid_search

client = Elasticsearch(
    "https://localhost:9200",
    basic_auth=("elastic", getpass("Elastic password: ")),
    ca_certs="http_ca.crt"
)

pdf_path = Path("C:/Users/emilk/insurance-claims/backend/policies/LIFE INSURANCE CORPORATION OF INDIA.pdf")

document_id = hashlib.sha256(
    pdf_path.read_bytes()
).hexdigest()

query = input("Enter your search query: ")

results = hybrid_search(
    client,
    query,
    document_id
)

for result in results:

    document = result["document"]

    print("\nPage:", document["page_number"])
    print("RRF Score:", result["rrf_score"])
    print("Content:", document["content"][:500])