# System Design Explainer

A Streamlit tool that takes any GitHub repository URL and automatically breaks down its architecture, components, and data flow using LangGraph and LLMs (Groq or Ollama). 

Instead of reading through thousands of lines of code to understand an unfamiliar codebase, you can just drop the link in here and get:
- A high-level architecture overview
- A breakdown of all major components
- Data flow diagrams (Mermaid) mapping out how everything connects
- Suggestions for refactoring or fixing code smells

## Stack
- **UI:** Streamlit
- **Agent:** LangGraph
- **RAG/Embeddings:** FAISS & HuggingFace (`all-MiniLM-L6-v2`)
- **LLM Support:** Groq API (cloud) or Ollama (local)

## Local Setup

1. Clone this repo:
```bash
git clone https://github.com/your-username/system-design-explainer.git
cd system-design-explainer
```

2. Install the requirements:
```bash
pip install -r requirements.txt
```

3. Run the app:
```bash
streamlit run main.py
```

## How to use
- Open the sidebar and choose either **Groq** (super fast, needs an API key) or **Ollama** (runs entirely locally but slower).
- Paste the URL of the GitHub repo you want to understand.
- Click Analyze to start the graph pipeline.
- It will shallow-clone the repo, chunk the code, and stream the analysis into the UI.

## License
MIT
