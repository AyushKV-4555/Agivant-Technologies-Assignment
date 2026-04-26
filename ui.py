import streamlit as st
import os
import uuid

import sys

from backend.graph.builder import build_graph
from backend.db.schema import create_record
from backend.db.store import save, update_status
from backend.db.store_sqlite import save_main
from backend.services.rps import update_rps

import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver

# ---------- SETUP ----------
# It ensures my database is always stored in one consistent location.
# Without this, SQLite can create the database in different locations depending on where the app runs
# which can cause duplicate databases.

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "iasw.db")


# check_same_thread = False ---> Streamlit runs the app using multiple threads, but SQLite by default allows only one thread. So it disable to track threads.
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
checkpointer = SqliteSaver(conn=conn)

app = build_graph().with_config({"checkpointer": checkpointer})


# ---------- UI ----------
st.set_page_config(page_title="IASW", layout="centered")

st.title("Intelligent Account Servicing Workflow  - Name Change")
st.divider()


# ---------- INPUT ----------
customer_id = st.text_input("Customer ID", value="C001")
old_name = st.text_input("Old Name")
new_name = st.text_input("New Name")
uploaded_file = st.file_uploader("Upload Marriage Certificate", type=["pdf"])


# ---------- RUN ----------
if st.button("Run AI Verification"):

    if not old_name or not new_name or not uploaded_file:
        st.error("Fill all fields")
        st.stop()

    # It saves the uploaded PDF file temporarily on disk by Creating unique file name
    file_path = f"backend/sample_docs/generated/temp_{uuid.uuid4()}.pdf" 
    with open(file_path, "wb") as f:
        f.write(uploaded_file.read())

    state = {
        "customer_id": customer_id,
        "old_name": old_name,
        "new_name": new_name,
        "document_path": file_path
    }

    result = app.invoke(state, config={"configurable": {"thread_id": str(uuid.uuid4())}})

    os.remove(file_path)

    if result.get("status") == "FAILED":
        st.error(result.get("error"))
        st.stop()

    record = create_record(result)  # Converts AI output into a structured format (DB format)

    # store that created record schema in pending table, for final human approval
    save(record)                 # JSON (pending table)
    save_main(record, result)    # SQLite (Main system database, permanent storage)

    st.session_state["record"] = record   # Saves data inside Streamlit session, So UI can access it later (without re-running AI)
    st.session_state["result"] = result

    st.success("AI Done")

# ---------- RESULT ----------
if "result" in st.session_state:  # It checks weather all agent already run and results saved in session_state, only then we procide with final result

    result = st.session_state["result"]
    record = st.session_state["record"]
    scorecard = record["scorecard"]

    st.subheader("📄 AI Verification Summary")
    st.text(result["summary"])

    st.info(f"FileNet Ref ID: {result['filenet_ref_id']}")
    st.info(f"Request ID: {record['request_id']}")

    st.divider()

    # ---------- SCORE BREAKDOWN ----------
    st.subheader("Verification Scorecard")

    col1, col2, col3 = st.columns(3)

    # NAME MATCH
    with col1:
        st.metric(
            label="Name Match",
            value=f"{scorecard['old_name_match']['score']}%",
        )
        st.caption(f"Status: {scorecard['old_name_match']['status']}")

    # DOCUMENT SCORE
    with col2:
        st.metric(
            label="Document Authenticity",
            value=f"{scorecard['document_authenticity']['score']}%",
        )
        st.caption(f"Status: {scorecard['document_authenticity']['status']}")

    # FORGERY CHECK
    with col3:
        st.metric(
            label="Forgery Check",
            value=f"{scorecard['forgery_check']['score']}%",
        )
        st.caption(f"Status: {scorecard['forgery_check']['status']}")

    # FORGERY REASON
    st.warning(f"Forgery Insight: {scorecard['forgery_check']['reason']}")

    st.divider()

    # ---------- FINAL DECISION ----------
    st.subheader("Final AI Decision")

    colA, colB = st.columns(2)

    with colA:
        st.metric("Overall Confidence", f"{scorecard['overall_confidence']}%")

    with colB:
        st.metric("AI Recommendation", scorecard["recommendation"])

    st.warning("Human approval required before updating core system")

    st.divider()

    # ---------- HITL ----------
    col1, col2 = st.columns(2)

    with col1:
        if st.button("✅ Approve"):
            update_status(record["request_id"], "APPROVED")
            update_rps(record["request_id"], "APPROVED")
            st.success("✔ Approved & RPS Updated")

    with col2:
        if st.button("❌ Reject"):
            update_status(record["request_id"], "REJECTED")
            st.error("✖ Rejected by Checker")