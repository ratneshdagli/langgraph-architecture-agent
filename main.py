import os
import re
from typing import Dict, Any
import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path

from config import get_llm
from git_utils import clone_repo, load_repo_files, cleanup_repo
from vector import build_vector_store, get_retriever
from graph import run_analysis_stream

st.set_page_config(
    page_title="System Design Explainer",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp { font-family: 'Inter', sans-serif; }
    
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 700;
        text-align: center;
        margin-bottom: 0;
    }
    
    .sub-header {
        text-align: center;
        color: #888;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
        border-radius: 8px 8px 0 0;
        font-weight: 500;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-radius: 12px;
        padding: 1.2rem;
        border: 1px solid rgba(102, 126, 234, 0.3);
        margin-bottom: 1rem;
    }
    
    .metric-card h4 {
        color: #667eea;
        margin: 0 0 0.3rem 0;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .metric-card p {
        color: #e0e0e0;
        margin: 0;
        font-size: 1.4rem;
        font-weight: 600;
    }
    
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%);
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.markdown("---")
    
    provider = st.selectbox(
        "🤖 LLM Provider",
        options=["groq", "ollama"],
        index=0,
        help="Groq = fast cloud API | Ollama = local models",
    )
    
    if provider == "groq":
        api_key = st.text_input(
            "🔑 Groq API Key",
            type="password",
            help="Get your free API key at https://console.groq.com",
        )
        model = st.selectbox(
            "📦 Model",
            options=["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "gemma2-9b-it", "mixtral-8x7b-32768"],
            index=0,
        )
    else:
        api_key = None
        model = st.text_input(
            "📦 Ollama Model",
            value="llama3.2",
            help="Make sure the model is pulled in Ollama (e.g., `ollama pull llama3.2`)",
        )

st.markdown('<h1 class="main-header">🏗️ System Design Explainer</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Paste a GitHub repo link → Get a full system design breakdown powered by AI</p>', unsafe_allow_html=True)

col1, col2 = st.columns([4, 1])
with col1:
    github_url = st.text_input(
        "🔗 GitHub Repository URL",
        placeholder="https://github.com/username/repo",
        label_visibility="collapsed",
    )
with col2:
    analyze_btn = st.button("🚀 Analyze", type="primary", use_container_width=True)


def generate_file_tree(repo_dir: str) -> str:
    tree_lines = []
    repo_path = Path(repo_dir)
    skip = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next"}
    
    for root, dirs, files in os.walk(repo_path):
        valid_dirs = sorted([d for d in dirs if d not in skip])
        dirs.clear()
        dirs.extend(valid_dirs)
        
        level = len(Path(root).relative_to(repo_path).parts)
        indent = "  " * level
        folder_name = Path(root).name
        
        if level == 0:
            tree_lines.append(f"📁 {folder_name}/")
        else:
            tree_lines.append(f"{indent}📁 {folder_name}/")
        
        sub_indent = "  " * (level + 1)
        for count, f in enumerate(sorted(files)):
            if count >= 30:
                break
            tree_lines.append(f"{sub_indent}📄 {f}")
        
        if len(files) > 30:
            tree_lines.append(f"{sub_indent}... and {len(files) - 30} more files")
        
        if len(tree_lines) > 200:
            tree_lines.append("\n... (tree truncated)")
            break
            
    return "\n".join(tree_lines)


def render_mermaid(text: str):
    if "```mermaid" not in text:
        st.markdown(text)
        return

    parts = re.split(r'```mermaid\n(.*?)\n```', text, flags=re.DOTALL)
    
    for i, part in enumerate(parts):
        if i % 2 == 1:
            mermaid_code = part.strip()
            mermaid_code = mermaid_code.replace('`', '\\`')
            
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <script type="module">
                    import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
                    mermaid.initialize({{ 
                        startOnLoad: true, 
                        theme: 'dark',
                        securityLevel: 'loose'
                    }});
                </script>
                <style>
                    body {{ 
                        margin: 0; background: transparent; color: white; 
                        font-family: sans-serif; display: flex; 
                        justify-content: center; padding: 10px;
                    }}
                </style>
            </head>
            <body>
<pre class="mermaid">
{mermaid_code}
</pre>
            </body>
            </html>
            """
            components.html(html, height=450, scrolling=True)
        else:
            if part.strip():
                st.markdown(part)


if analyze_btn:
    if not github_url:
        st.error("⚠️ Please enter a GitHub repository URL.")
    elif provider == "groq" and not api_key:
        st.error("⚠️ Please enter your Groq API key in the sidebar.")
    else:
        repo_dir = None
        try:
            with st.status("🔄 Analyzing repository...", expanded=True) as status:
                st.write("📥 Cloning repository...")
                repo_dir = clone_repo(github_url)
                
                st.write("📄 Loading code files...")
                documents = load_repo_files(repo_dir)
                
                if not documents:
                    st.error("❌ No code files found in this repository.")
                    cleanup_repo(repo_dir)
                    st.stop()
                
                st.write("🌳 Generating file tree...")
                file_tree = generate_file_tree(repo_dir)
                
                st.write("🧩 Building vector store...")
                vector_store = build_vector_store(documents)
                retriever = get_retriever(vector_store)
                
                st.write(f"🤖 Initializing {provider.upper()}...")
                llm = get_llm(provider, model, api_key)
                
                st.write("Running analysis...")
                step_placeholder = st.empty()
                step_placeholder.info("⏳ Generating System Design Overview...")
                
                results: Dict[str, Any] = {}
                for output in run_analysis_stream(retriever, llm, file_tree):
                    for node_name, state_update in output.items():
                        results.update(state_update)
                        
                        if node_name == "system_design":
                            st.write("✅ System Design Complete!")
                            step_placeholder.info("⏳ Breaking down Components...")
                        elif node_name == "component_breakdown":
                            st.write("✅ Component Breakdown Complete!")
                            step_placeholder.info("⏳ Tracing Data Flow & Creating diagrams...")
                        elif node_name == "data_flow":
                            st.write("✅ Data Flow Analysis Complete!")
                            step_placeholder.info("⏳ Formulating Architecture Improvements...")
                        elif node_name == "improvements":
                            st.write("✅ Improvements Complete!")
                            step_placeholder.empty()
                
                if results.get("error"):
                    st.error(f"❌ Error during analysis: {results['error']}")
                else:
                    st.write("✅ All analysis complete!")
                    status.update(label="✅ Analysis Complete!", state="complete", expanded=False)
            
            if not results.get("error"):
                for key in ["system_design", "component_breakdown", "data_flow", "improvements"]:
                    if key not in results:
                        results[key] = "Analysis failed or incomplete."
                
                st.session_state["results"] = results
                st.session_state["file_tree"] = file_tree
                st.session_state["num_files"] = len(documents)
                st.session_state["repo_url"] = github_url
        
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
        finally:
            if repo_dir:
                cleanup_repo(repo_dir)

if "results" in st.session_state:
    results = st.session_state["results"]
    
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📄 Files Analyzed", st.session_state.get("num_files", "N/A"))
    with col2:
        st.metric("🔗 Repository", str(st.session_state.get("repo_url", "N/A")).split("/")[-1])
    with col3:
        st.metric("🤖 LLM Provider", provider.upper())
    
    st.markdown("---")
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🏗️ System Design",
        "🧩 Components",
        "🔄 Data Flow",
        "💡 Improvements",
        "🌳 File Tree",
    ])
    
    with tab1:
        st.markdown(results.get("system_design", "No analysis available."))
    with tab2:
        st.markdown(results.get("component_breakdown", "No analysis available."))
    with tab3:
        render_mermaid(results.get("data_flow", "No analysis available."))
    with tab4:
        st.markdown(results.get("improvements", "No analysis available."))
    with tab5:
        st.code(st.session_state.get("file_tree", ""), language="text")
    
    st.markdown("---")
    
    combined = f"""# System Design Analysis
## Repository: {st.session_state.get('repo_url', 'N/A')}

---
# 🏗️ System Design Overview
{results.get('system_design', 'N/A')}

---
# 🧩 Component Breakdown
{results.get('component_breakdown', 'N/A')}

---
# 🔄 Data Flow
{results.get('data_flow', 'N/A')}

---
# 💡 Improvement Suggestions
{results.get('improvements', 'N/A')}
"""
    st.download_button(
        label="📥 Download Full Report (Markdown)",
        data=combined,
        file_name="system_design_report.md",
        mime="text/markdown",
        use_container_width=True,
    )
else:
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="metric-card"><h4>🏗️ System Design</h4><p>Architecture overview & patterns</p></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="metric-card"><h4>🧩 Components</h4><p>Module breakdown & dependencies</p></div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="metric-card"><h4>🔄 Data Flow</h4><p>Mermaid diagrams & data paths</p></div>', unsafe_allow_html=True)
    
    st.markdown("")
    col4, col5, col6 = st.columns(3)
    with col4:
        st.markdown('<div class="metric-card"><h4>💡 Improvements</h4><p>Code smells & suggestions</p></div>', unsafe_allow_html=True)
    with col5:
        st.markdown('<div class="metric-card"><h4>🤖 Dual LLM Support</h4><p>Ollama (local) or Groq (cloud)</p></div>', unsafe_allow_html=True)
    with col6:
        st.markdown('<div class="metric-card"><h4>📥 Export</h4><p>Download full report as Markdown</p></div>', unsafe_allow_html=True)
    
    st.info("👆 Enter a GitHub repository URL above and click **Analyze** to get started!")
