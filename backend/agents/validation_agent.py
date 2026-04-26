import re

def normalize_name(name: str) -> str:
    """
    Normalize name:
    - remove extra spaces
    - convert to lowercase
    """
    return " ".join(name.strip().lower().split())


def is_valid_name(name: str) -> bool:
    """
    Name should:
    - contain only alphabets and spaces
    - be at least 2 characters
    """
    if len(name) < 2:
        return False

    pattern = r"^[a-zA-Z\s]+$"
    return bool(re.match(pattern, name))


def run(state):

    old_name = state.get("old_name")
    new_name = state.get("new_name")
    document_path = state.get("document_path")

    # ----------- BASIC NULL CHECKS -----------
    if not old_name or not new_name:
        state["status"] = "FAILED"
        state["error"] = "Missing old_name or new_name"
        return state

    if not document_path:
        state["status"] = "FAILED"
        state["error"] = "Document path missing"
        return state

    # ----------- NORMALIZATION -----------
    old_name = normalize_name(old_name)
    new_name = normalize_name(new_name)

    state["old_name"] = old_name
    state["new_name"] = new_name

    # ----------- VALID NAME FORMAT -----------
    if not is_valid_name(old_name):
        state["status"] = "FAILED"
        state["error"] = "Invalid old name format"
        return state

    if not is_valid_name(new_name):
        state["status"] = "FAILED"
        state["error"] = "Invalid new name format"
        return state

    # ----------- SAME NAME CHECK -----------
    if old_name == new_name:
        state["status"] = "FAILED"
        state["error"] = "Old and new name cannot be same"
        return state

    # ----------- VERY SHORT / SUSPICIOUS NAMES -----------
    if len(old_name.split()) < 2 or len(new_name.split()) < 2:
        # Not failing, but flagging
        state["warning"] = "Name looks incomplete (possible issue)"

    # ----------- PASS -----------
    state["status"] = "VALIDATED"

    return state