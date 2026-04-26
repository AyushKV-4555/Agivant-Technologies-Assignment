def run(state):

    if state.get("status") == "FAIL":
        state["summary"] = f"""
        --- VERIFICATION FAILED ---

        Reason:
        {state.get("error")}
        """
        state["recommendation"] = "REJECT"
        return state

    # Extract values
    old_name = state.get("old_name")
    new_name = state.get("new_name")

    wife = state.get("doc_wife_name")
    husband = state.get("doc_husband_name")

    scorecard = state.get("scorecard", {})
    overall = scorecard.get("overall_confidence", 0)
    rec = scorecard.get("recommendation", "REVIEW")

    # safety check
    if not wife and not husband:
        state["summary"] = """
        --- VERIFICATION FAILED ---
        Reason:
        No names extracted from document.
        """
        state["recommendation"] = "REJECT"
        return state

    # ---------- SUMMARY ----------
    state["summary"] = f"""
        --- AI VERIFICATION SUMMARY ---

        Customer Request:
        Old Name: {old_name}
        New Name: {new_name}

        Extracted from Document:
        Wife Name: {wife}
        Husband Name: {husband}

        Requested New Name:
        {new_name}

        Final Confidence: {overall}%
        AI Recommendation: {rec}
        """

    state["recommendation"] = rec
    state["status"] = "AI_VERIFIED_PENDING_HUMAN"

    return state