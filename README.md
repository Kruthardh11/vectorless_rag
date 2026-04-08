# Vectorless RAG Pipeline

A 100% local, vectorless Retrieval-Augmented Generation (RAG) system built using python. This project utilizes [PageIndex](https://dria.co/pageindex) for structural document indexing and a local **Ollama** model (`mistral:latest`) for reasoning and generation, completely bypassing the need for a vector database or external LLM APIs like OpenAI.

## 🚀 How It Works

This system takes a fundamentally different approach to document retrieval. Instead of slicing documents into arbitrary chunks and comparing embeddings, it relies on an LLM to "read" the document's inherent structure.

1. **Document Upload & Indexing (`upload_index_pdf.py`)**: The PDF is uploaded to PageIndex, which builds a hierarchical tree index (a smart Table of Contents).
2. **Tree Inspection (`inspect_tree_structure.py`)**: Fetches and visualizes the structured layout of the document.
3. **LLM Tree Search (`llm_tree_search.py`)**: A user query and a compressed version of the document tree are sent to the local Ollama model. The model logically reasons over the structure to identify which `node_ids` (sections) are relevant to the answer.
4. **End-to-End RAG (`rag.py`)**: The system fetches the full-text content of the selected nodes and prompts the local Ollama model to generate a precise, cited answer.

---

## 🌟 Advantages Over Traditional Vector RAG

Traditional RAG relies on chunking text and generating vector embeddings. While popular, it has significant drawbacks that **Vectorless RAG** resolves:

| Feature | Traditional Vector RAG | Vectorless RAG (This Project) |
| :--- | :--- | :--- |
| **Context Retention** | ❌ Poor. Arbitrary chunking cuts sentences in half and loses surrounding context. | ✅ Excellent. Retrieves whole structural sections based on the document's logical hierarchy. |
| **Infrastructure** | ❌ Heavy. Requires managing and scaling Vector Databases (Pinecone, Chroma, etc.). | ✅ Lightweight. Zero vector databases required. |
| **Retrieval Logic** | ❌ Semantic Proximity. Often retrieves irrelevant sections just because they use similar words. | ✅ Logical Reasoning. An LLM explicitly decides which sections are relevant based on summaries and titles. |
| **Cost & Privacy** | ❌ Often relies on paid embedding models and external API endpoints. | ✅ 100% Local. This project uses local `mistral` via Ollama for zero-cost, fully private inference. |

---

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.x
- [Ollama](https://ollama.com/) installed locally with the `mistral` model pulled (`ollama run mistral`).
- A `.env` file containing your `PAGEINDEX_API_KEY`.

### Installation
```bash
# Set up a virtual environment
python -m venv venv

# Activate the environment
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Mac/Linux:
source venv/bin/activate

# Install requirements
pip install pageindex python-dotenv openai PyPDF2
```

### Usage
1. Provide a PDF (e.g., `zonal-marking-45.pdf`).
2. Run `python upload_index_pdf.py` to index the document.
3. Run `python rag.py` to execute a query against your document using your local Ollama model.
