from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from services.llm_service import extract_life_claim_information
from services.retrieval_service import hybrid_search
from services.assessment_service import assess_claim
from pydantic import ValidationError
from services.policy_registry import find_policy
class ClaimState(TypedDict, total=False):

    raw_claim_text: str

    claim_data: dict

    document_id: str

    retrieved_results: list

    assessment: dict | None

    status: str
    policy_record: dict | None
    error: str | None

def extraction_node(state: ClaimState):

    print("Running claim extraction node...")

    try:

        text = state["raw_claim_text"]

        if not text.strip():
            raise ValueError("Empty claim document")

        extracted = extract_life_claim_information(text)

        claim_data = extracted.model_dump()

        if (
            extracted.product_uin
            and extracted.product_uin not in text
        ):
            raise ValueError("Unsupported product UIN")

        claim_data["individual_policy_verified"] = False

        claim_data["claimant_identity_verified"] = False

        return {
            "claim_data": claim_data,
            "error": None
        }

    except Exception as exc:

        return {
            "claim_data": {},
            "error": f"Extraction failed: {type(exc).__name__}"
        }

def route_after_extraction(state: ClaimState):

    if state.get("error"):
        return "manual_review"

    claim = state.get("claim_data", {})

    if not claim.get("product_uin"):
        return "manual_review"

    if claim.get("claim_type") == "Unknown":
        return "manual_review"

    return "retrieval"


def assessment_node(state: ClaimState):

    print("Running assessment node...")

    try:
        assessment = assess_claim(
            state["claim_data"],
            state["retrieved_results"]
        )

        if not assessment.findings:
            return {
                "assessment": None,
                "error": "No supported findings"
            }

        return {
            "assessment": assessment.model_dump(),
            "error": None
        }

    except ValidationError as exc:

        print("\nPYDANTIC VALIDATION ERROR:")

        for error in exc.errors():

            print("Field:", error["loc"])
            print("Error type:", error["type"])
            print("Message:", error["msg"])

        return {
        "assessment": None,
        "error": "Assessment schema validation failed"
    }

    except Exception as exc:

        return {
        "assessment": None,
        "error": f"Assessment failed: {type(exc).__name__}"
    }

def route_after_retrieval(state: ClaimState):

    if state.get("error") or not state.get("retrieved_results"):
        return "manual_review"

    return "assessment"


def route_after_assessment(state: ClaimState):

    if state.get("error") or not state.get("assessment"):
        return "manual_review"

    return "assessment_ready"


def manual_review_node(state: ClaimState):

    print("Manual review required")

    return {
        "status": "MANUAL_REVIEW_REQUIRED"
    }


def assessment_ready_node(state: ClaimState):

    print("Assessment ready for human review")

    return {
        "status": "ASSESSMENT_READY_FOR_REVIEW"
    }

def build_claim_graph(es_client):

    def retrieval_node(state: ClaimState):

        print("Running policy retrieval node...")

        claim = state["claim_data"]

        if (
            claim.get("product_uin") != "512N338V01"
            or claim.get("claim_type") != "Death benefit"
        ):
            return {
                "retrieved_results": [],
                "error": "Unsupported product or claim type"
            }

        query = """
        Death benefit eligibility and documents
        required for death claim processing
        """

        try:
            results = hybrid_search(
                es_client,
                query,
                state["document_id"]
            )

            return {
                "retrieved_results": results,
                "error": None if results else "No policy evidence"
            }

        except Exception as exc:
            return {
                "retrieved_results": [],
                "error": f"Retrieval failed: {type(exc).__name__}"
            }

    graph = StateGraph(ClaimState)
    graph.add_node("extraction", extraction_node)
    graph.add_node("retrieval", retrieval_node)
    graph.add_node("assessment", assessment_node)
    graph.add_node("manual_review", manual_review_node)
    graph.add_node("assessment_ready", assessment_ready_node)

    graph.add_edge(START, "extraction")

    graph.add_conditional_edges(
    "extraction",
    route_after_extraction,
    {
        "retrieval": "retrieval",
        "manual_review": "manual_review"
    }
)
    graph.add_conditional_edges(
        "retrieval",
        route_after_retrieval,
        {
            "assessment": "assessment",
            "manual_review": "manual_review"
        }
    )

    graph.add_conditional_edges(
        "assessment",
        route_after_assessment,
        {
            "assessment_ready": "assessment_ready",
            "manual_review": "manual_review"
        }
    )

    graph.add_edge("manual_review", END)
    graph.add_edge("assessment_ready", END)

    return graph.compile()

