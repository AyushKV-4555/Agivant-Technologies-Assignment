import uuid

# FileNet - FileNet is a system used by banks to store documents.
# if is like Google Drive for bank documents
'''
Banks need to keep documents safely for:
    verification
    future reference
    audits
So instead of storing files randomly, they use FileNet. It store Customer_ID, file, metadata etc
'''

def store_document(file_path, customer_id):

    print("FILENET FUNCTION CALLED")   # DEBUG

    doc_id = "DOC_" + str(uuid.uuid4())[:8]

    print("\n[MOCK FILENET]")
    print(f"Stored document for customer: {customer_id}")
    print(f"File: {file_path}")
    print(f"Generated Doc ID: {doc_id}\n")

    return doc_id