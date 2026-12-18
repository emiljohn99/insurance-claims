from services.llm_service import extract_claim_information

text = """
Claimant Name: John Doe
Policy Number: POL-001
Incident Date: 2026-11-20
Claim Type: Water Damage
Amount Claimed: 850 USD
Description: A pipe burst in the kitchen.
"""

claim = extract_claim_information(text)

print(claim.model_dump_json(indent=4))