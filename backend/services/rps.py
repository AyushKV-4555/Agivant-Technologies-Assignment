#  RPS = Core Banking System (Record Processing System)
# The FINAL system where actual customer data is updated

def update_rps(request_id, decision):

    if decision != "APPROVED":
        print("Cannot update RPS without approval")
        return

    print(f"RPS UPDATED for request {request_id}")