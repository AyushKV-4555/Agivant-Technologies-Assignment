from backend.utils.scoring import name_match_score, document_score
from backend.services.logger import log
from backend.utils.llm import llm
import json

# ---------- STATUS HELPER ----------
def get_status(score):
    if score >= 85:
        return "PASS"
    elif score >= 60:
        return "FLAG"
    else:
        return "FAIL"


# ---------- FORGERY CHECK ----------
def forgery_check(text):

    if not text or len(text) < 50:
        return {
            "score": 30,
            "status": "FAIL",
            "reason": "Very low content - suspicious document"
        }

    # Rule-based check
    keywords = ["marriage", "certificate", "registration"]
    keyword_hits = sum(1 for k in keywords if k in text.lower())

    if keyword_hits < 2:
        return {
            "score": 50,
            "status": "FLAG",
            "reason": "Missing important document keywords"
        }

    # ---------- LLM CHECK ----------
    prompt = f"""
        You are a sample document fraud detection assistant (dont do strict checks like section etc, you are just a sample model).

        Strict Rules (dont check extra things, just do what i said):
        1. pass the document if it comtains wife and husband name and length of text is greater then 200.
        2. flag the document if it comtains wife and husband name and length of text is less then 200.
        3. fail the document if it not comtains wife and husband name and length of text is also less then 100.


        Return ONLY JSON:
        {{
        "is_authentic": true/false,
        "reason": "short reason"
        }}

        Document:
        {text}
    """

    try:
        response = llm.invoke(prompt).content
        data = json.loads(response)

        if data.get("is_authentic"):
            return {
                "score": 90,
                "status": "PASS",
                "reason": data.get("reason", "")
            }
        else:
            return {
                "score": 40,
                "status": "FAIL",
                "reason": data.get("reason", "")
            }

    except:
        return {
            "score": 60,
            "status": "FLAG",
            "reason": "LLM check failed"
        }


# ---------- MAIN RUN ----------
def run(state):

    # -------- NAME MATCH --------
    name_score = name_match_score(
        state["old_name"],
        state.get("extracted_old_name"),
        state["new_name"],
        state.get("extracted_new_name")
    )

    # -------- DOCUMENT SCORE --------
    doc_score = document_score(state.get("raw_text"))

    # -------- FORGERY CHECK --------
    forgery = forgery_check(state.get("raw_text"))

    state["forgery_score"] = forgery['score']

    # -------- OVERALL CONFIDENCE --------
    overall = round(
        (name_score * 0.6) +
        (doc_score * 0.2) +
        (forgery["score"] * 0.2),
        2
    )

    # -------- RECOMMENDATION --------
    if overall > 85:
        rec = "APPROVE"
    elif overall > 60:
        rec = "REVIEW"
    else:
        rec = "REJECT"

    # -------- SCORECARD --------
    state["scorecard"] = {
        "old_name_match": {
            "score": name_score,
            "status": get_status(name_score)
        },
        "document_authenticity": {
            "score": doc_score,
            "status": get_status(doc_score)
        },
        "forgery_check": forgery,
        "overall_confidence": overall,
        "recommendation": rec
    }

    # store separately (used in summary)
    state["name_score"] = name_score
    state["doc_score"] = doc_score
    state["forgery_score"] = forgery["score"]

    log("SCORING_DONE", state["scorecard"])

    return state