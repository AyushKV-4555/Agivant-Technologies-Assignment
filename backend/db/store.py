import json
import os
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DB_FILE = os.path.join(BASE_DIR, "pending_table.json")

# load data from pending table
def load():
    if not os.path.exists(DB_FILE):
        return []

    with open(DB_FILE, "r") as f:
        return json.load(f)


# add current record in pending table
def save(record):    

    data = load()
    data.append(record)

    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)


# update the pending table after human approval
def update_status(request_id, decision):

    data = load()

    for r in data:
        if r["request_id"] == request_id:
            r["status"] = decision
            r["checker_decision"] = decision
            r["updated_at"] = str(datetime.now())

    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)