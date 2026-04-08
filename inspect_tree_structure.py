import os
import json
from dotenv import load_dotenv
from pageindex import PageIndexClient

# Load environment variables
load_dotenv()
PAGEINDEX_API_KEY = os.getenv("PAGEINDEX_API_KEY")

if not PAGEINDEX_API_KEY:
    print("❌ PAGEINDEX_API_KEY not found in .env file!")
    exit(1)

# Initialize Client
pi_client = PageIndexClient(api_key=PAGEINDEX_API_KEY)

# --- CONFIGURATION ---
DOC_ID_FILE = "latest_doc_id.txt"
DOC_ID = "YOUR_DOCUMENT_ID_HERE"

if os.path.exists(DOC_ID_FILE):
    # utf-8-sig automatically removes the ï»¿ BOM if present
    with open(DOC_ID_FILE, "r", encoding="utf-8-sig") as f:
        content = f.read().strip()
        if content:
            DOC_ID = content
# ---------------------

if not DOC_ID or DOC_ID == "YOUR_DOCUMENT_ID_HERE" or DOC_ID == "doc_01jrqe3j5tf9698p6e00y7s7sq":
    print("❌ Cannot proceed. The Document ID currently saved is just a placeholder.")
    print("Please SCROLL UP in your terminal to find where the script said:")
    print("   📋 Document ID: doc_..............")
    print("Then, paste that real ID into 'latest_doc_id.txt'")
    exit(1)


print(f"🔍 Inspecting tree for Document: {DOC_ID}...")

try:
    tree_result = pi_client.get_tree(DOC_ID, node_summary=True)
    
    # Handle different possible result formats
    if isinstance(tree_result, dict):
        pageindex_tree = tree_result.get("result", [])
    else:
        pageindex_tree = getattr(tree_result, "result", [])

    print(f"📊 Top-level sections: {len(pageindex_tree)}")
    print("\n🌲 Raw tree preview (First node):")
    if pageindex_tree:
        print(json.dumps(pageindex_tree[0], indent=2))

    def print_tree(nodes, indent=0):
        """Recursively print tree titles for a visual overview."""
        for node in nodes:
            prefix = "  " * indent + ("└─ " if indent > 0 else "")
            page = node.get("page_index", "?")
            print(f"{prefix}[{node['node_id']}] {node['title']}  (p.{page})")
            
            # Check for nested nodes
            children = node.get("nodes") or node.get("children")
            if children:
                print_tree(children, indent + 1)

    print("\n📚 Full Document Structure:\n")
    print_tree(pageindex_tree)

    def count_nodes(nodes):
        """Recursively count all nodes in the tree."""
        total = len(nodes)
        for n in nodes:
            children = n.get("nodes") or n.get("children")
            if children:
                total += count_nodes(children)
        return total

    total_node_count = count_nodes(pageindex_tree)
    print(f"\n🔢 Total nodes in tree: {total_node_count}")
    print("   Each node = one retrievable section of the document")

except Exception as e:
    print(f"❌ Error fetching tree structure: {e}")