from pydantic import BaseModel
from decimal import Decimal
from datetime import date
from typing import Literal


class ClaimData(BaseModel):

    claimant_name: str | None
    policy_number: str | None
    incident_date: date | None
    claim_type: str | None
    claim_amount: Decimal | None
    currency: str | None
    description: str | None

class LifeClaimExtraction(BaseModel):

    policy_number: str | None = None

    product_uin: str | None = None

    claim_type: Literal[
        "Death benefit",
        "Surrender",
        "Annuity payment",
        "Other",
        "Unknown"
    ]

    event_date: str | None = None

    documents_submitted: list[str]

    description: str