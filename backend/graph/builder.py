from langgraph.graph import StateGraph
from backend.graph.state import State

from backend.agents.validation_agent import run as validation
from backend.agents.document_agent import run as document
from backend.agents.scoring_agent import run as scoring
from backend.agents.summary_agent import run as summary


def route_after_validation(state):
    if state.get("status") == "FAILED":
        return "summary"
    return "document"


def build_graph():

    g = StateGraph(State)

    g.add_node("validation", validation)
    g.add_node("document", document)
    g.add_node("scoring", scoring)
    g.add_node("summary", summary)

    g.set_entry_point("validation")

    g.add_conditional_edges(
        "validation",
        route_after_validation,
        {
            "document": "document",
            "summary": "summary"
        }
    )

    g.add_edge("document", "scoring")
    g.add_edge("scoring", "summary")

    return g.compile()