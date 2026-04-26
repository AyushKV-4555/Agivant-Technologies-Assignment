from datetime import datetime
import uuid

def create_record(state):

    return {
        "request_id": str(uuid.uuid4()),
        "customer_id": state.get("customer_id", "C001"),
        "change_type": "NAME_CHANGE",

        "old_name": state["old_name"],
        "new_name": state["new_name"],

        "scorecard": state.get("scorecard"),

        "status": "AI_VERIFIED_PENDING_HUMAN",
        "checker_decision": None,

        "created_at": str(datetime.now()),
        "updated_at": str(datetime.now())
    }