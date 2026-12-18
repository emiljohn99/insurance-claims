from pydantic import BaseModel, Field
from typing import Literal


class PolicyFinding(BaseModel):

    requirement: str

    observation: str

    status: Literal[
        "present_unverified",
        "missing",
        "unclear"
    ]

    page_number: int

    policy_excerpt: str = Field(min_length=10)


class ClaimAssessment(BaseModel):

    summary: str

    findings: list[PolicyFinding]

    missing_information: list[str]

class FindingDraft(BaseModel):

    requirement: str

    observation: str

    status: Literal[
        "present_unverified",
        "missing",
        "unclear"
    ]

    evidence_id: int


class AssessmentDraft(BaseModel):

    summary: str

    findings: list[FindingDraft]

    missing_information: list[str]