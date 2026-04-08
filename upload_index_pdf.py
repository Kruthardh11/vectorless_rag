import os
import time
from dotenv import load_dotenv
from pageindex import PageIndexClient

# Load API key from .env file
load_dotenv()
PAGEINDEX_API_KEY = os.getenv("PAGEINDEX_API_KEY")

if not PAGEINDEX_API_KEY:
    print("❌ PAGEINDEX_API_KEY not found in .env file!")
    exit(1)

pi_client = PageIndexClient(api_key=PAGEINDEX_API_KEY)
PDF_PATH = "./zonal-marking-45.pdf"

if not os.path.exists(PDF_PATH):
    print(f"❌ PDF file not found at: {PDF_PATH}")
    exit(1)

print(f"📤 Uploading: {PDF_PATH}")
result = pi_client.submit_document(PDF_PATH)

# The result is expected to be a dictionary or object with doc_id
if isinstance(result, dict):
    doc_id = result.get("doc_id")
else:
    doc_id = getattr(result, "doc_id", None)

if not doc_id:
    print("❌ Failed to get Document ID from upload.")
    print(f"Response: {result}")
    exit(1)

print(f"✅ Uploaded!")
print(f"📋 Document ID: {doc_id}")

# Save the ID for subsequent scripts
with open("latest_doc_id.txt", "w") as f:
    f.write(doc_id)
print("💾 Saved Document ID to latest_doc_id.txt")

print("⏳ Building tree index...")
print("   (This runs once per document — the index is cached for reuse)")

while True:
    status_result = pi_client.get_document(doc_id)
    
    if isinstance(status_result, dict):
        status = status_result.get("status")
    else:
        status = getattr(status_result, "status", "unknown")
        
    print(f"   Status: {status}")
    
    if status == "completed":
        print("\n✅ Tree index ready!")
        break
    elif status == "failed":
        print("\n❌ Processing failed. Check your PDF format.")
        break
    
    time.sleep(5)  # Wait 5 seconds before checking status again
