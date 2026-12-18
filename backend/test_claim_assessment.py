from elasticsearch import Elasticsearch
from getpass import getpass
from pathlib import Path
import hashlib

from services.retrieval_service import hybrid_search
from services.assessment_service import assess_claim


client = Elasticsearch(
    "https://localhost:9200",
    basic_auth=("elastic", getpass("Elastic password: ")),
    ca_certs="http_ca.crt"
)

pdf_path = Path("C:/Users/emilk/insurance-claims/backend/policies/LIFE INSURANCE CORPORATION OF INDIA.pdf")

document_id = hashlib.sha256(
    pdf_path.read_bytes()
).hexdigest()


claim_data = {
    "claim_id": "TEST-001",
    "claim_type": "Death benefit",
    "product_uin": "512N338V01",
    "documents_submitted": [
        "Claim form",
        "Death certificate"
    ],
    "individual_policy_verified": False,
    "claimant_identity_verified": False
}


query = """
Death benefit eligibility and documents
required for death claim processing
"""

retrieved_results = hybrid_search(
    client,
    query,
    document_id
)

print("Retrieved pages:")

for result in retrieved_results:
    print(result["document"]["page_number"])


assessment = assess_claim(
    claim_data,
    retrieved_results
)

print("\nClaim Assessment:")
print(assessment.model_dump_json(indent=2))

print("\nStatus: HUMAN REVIEW REQUIRED")