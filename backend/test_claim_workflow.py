from elasticsearch import Elasticsearch
from getpass import getpass
from pathlib import Path
import hashlib
from services.document_service import extract_pdf_text
from workflows.claim_workflow import build_claim_graph
from PIL import Image
import pytesseract

client = Elasticsearch(
    "https://localhost:9200",
    basic_auth=("elastic", getpass("Elastic password: ")),
    ca_certs="http_ca.crt"
)

pdf_path = Path("C:/Users/emilk/insurance-claims/backend/policies/LIFE INSURANCE CORPORATION OF INDIA.pdf")

document_id = hashlib.sha256(
    pdf_path.read_bytes()
).hexdigest()




claim_path = Path("C:\\Users\\emilk\\insurance-claims\\backend\\claims\\Death_Claim_Form_New_Jeevan_Shanti.pdf")

from services.document_service import extract_pdf_text

claim_path = Path("claims/Death_Claim_Form_Sample.pdf")

pages = extract_pdf_text(claim_path.read_bytes())

sample_claim = "\n\n".join(
    page["text"] for page in pages
)

print("Extracted PDF text:")
print(sample_claim)
initial_state = {
    "raw_claim_text": sample_claim,
    "document_id": document_id
}


workflow = build_claim_graph(client)

result = workflow.invoke(initial_state)

print("\nFinal Status:", result["status"])

print("\nAssessment:")
print(result.get("assessment"))

print("\nError:")
print(result.get("error"))

print("\nExtracted Claim Data:")
print(result.get("claim_data"))