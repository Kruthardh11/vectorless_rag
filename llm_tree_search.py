import os
import json
from dotenv import load_dotenv
from pageindex import PageIndexClient
from openai import OpenAI

# Load APIs
load_dotenv()
PAGEINDEX_API_KEY = os.getenv("PAGEINDEX_API_KEY")

if not PAGEINDEX_API_KEY:
    print("❌ Missing API keys in .env. Ensure PAGEINDEX_API_KEY is set.")
    exit(1)

pi_client = PageIndexClient(api_key=PAGEINDEX_API_KEY)

# Use standard OpenAI SDK, but point to local Ollama server
openai_client = OpenAI(
    base_url='http://localhost:11434/v1',
    api_key='ollama', # Required but ignored
)

# Load Document ID
DOC_ID_FILE = "latest_doc_id.txt"
if not os.path.exists(DOC_ID_FILE):
    print("❌ Document ID file not found. Run upload_index_pdf.py first.")
    exit(1)

with open(DOC_ID_FILE, "r", encoding="utf-8-sig") as f:
    doc_id = f.read().strip()

print(f"📖 Fetching tree structure for document: {doc_id}...")
tree_result = pi_client.get_tree(doc_id, node_summary=True)
if isinstance(tree_result, dict):
    pageindex_tree = tree_result.get("result", [])
else:
    pageindex_tree = getattr(tree_result, "result", [])

def llm_tree_search(query: str, tree: list, model: str = "mistral:latest") -> dict:
    """
    Core PageIndex retrieval:
    Sends the query + document tree to an LLM.
    LLM reasons over the structure and returns relevant node_ids.
    
    Returns: dict with 'thinking' (reasoning) and 'node_list' (node IDs)
    """
    
    # Compress tree to save tokens — only send titles + short summaries
    def compress(nodes):
        out = []
        for n in nodes:
            entry = {
                "node_id": n["node_id"],
                "title":   n["title"],
                "page":    n.get("page_index", "?"),
                "summary": n.get("text", "")[:150]  # first 150 chars
            }
            # Handle nested children depending on API response format
            children = n.get("nodes") or n.get("children")
            if children:
                entry["children"] = compress(children)
            out.append(entry)
        return out
    
    compressed_tree = compress(tree)
    
    prompt = f"""You are given a query and a document's tree structure (like a Table of Contents).
Your task: identify which node IDs most likely contain the answer to the query.
Think step-by-step about which sections are relevant.

Query: {query}

Document Tree:
{json.dumps(compressed_tree, indent=2)}

Reply ONLY in this exact JSON format:
{{
  "thinking": "<your step-by-step reasoning>",
  "node_list": ["node_id1", "node_id2"]
}}"""

    response = openai_client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    
    return json.loads(response.choices[0].message.content)

# ── Test with a sample query ─────────────────────────────────────────────────
if __name__ == "__main__":
    # Updated to fit the subject of "Zonal Marking" (Football Tactics)
    query = "What is the role of a ball-playing defender?"
    
    print(f"\n🔍 Query: {query}\n")
    result = llm_tree_search(query, pageindex_tree)
    
    print("🧠 LLM Reasoning:")
    print(result.get("thinking", "N/A"))
    print()
    print("🎯 Selected Node IDs:", result.get("node_list", []))
