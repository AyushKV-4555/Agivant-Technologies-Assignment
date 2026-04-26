from typing import TypedDict

class State(TypedDict, total=False):

    # INPUT
    customer_id: str
    old_name: str
    new_name: str
    document_path: str

    # DOCUMENT
    doc_wife_name: str
    doc_husband_name: str

    extracted_old_name: str
    extracted_new_name: str

    raw_text: str
    filenet_ref_id: str

    # SCORING
    name_score: float
    doc_score: float
    forgery_score: float
    scorecard: dict

    # OUTPUT
    summary: str
    recommendation: str

    # CONTROL
    status: str
    error: str