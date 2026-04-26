from backend.utils.name_extractor import extract_names_from_pdf
from backend.utils.pdf_extractor import extract_text_from_pdf
from backend.services.logger import log
from backend.services.filenet_service import store_document
import uuid

def run(state):

    doc_id = store_document(state["document_path"], state["customer_id"])
    state["filenet_ref_id"] = doc_id

    log("DOCUMENT_AGENT_START", state["document_path"])

    # extract text
    text = extract_text_from_pdf(state["document_path"])
    state["raw_text"] = text

    # extract names
    result = extract_names_from_pdf(state["document_path"])

    wife = result.get("wife_name", "")
    husband = result.get("husband_name", "")

    state["doc_wife_name"] = wife
    state["doc_husband_name"] = husband

    # -------- CORE LOGIC (ONLY WIFE FLOW) --------
    if not wife:
        state["status"] = "FAILED"
        state["error"] = "Wife name not found in document"
        return state

    if state["old_name"].lower() not in wife.lower():
        state["status"] = "FAILED"
        state["error"] = "Old name does not match bride name"
        return state

    # extracted values
    state["extracted_old_name"] = wife

    # derive new name (simple assumption)
    if husband:
        wife_first = wife.split()[0]
        husband_last = husband.split()[-1]
        state["extracted_new_name"] = wife_first + " " + husband_last
    else:
        state["extracted_new_name"] = state["new_name"]

    state["status"] = "DOC_DONE"

    log("DOCUMENT_AGENT_DONE", {
        "wife": wife,
        "husband": husband
    })

    return state