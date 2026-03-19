import os
import re

dir_path = r"d:\github projects\system-design-explainer"
os.chdir(dir_path)

# 1. Rename files
renames = {
    "repo_loader.py": "git_utils.py",
    "rag_engine.py": "vector.py",
    "agent.py": "graph.py",
    "app.py": "main.py"
}

for old, new in renames.items():
    if os.path.exists(old):
        os.rename(old, new)
        print(f"Renamed {old} to {new}")

# 2. Reformat to look more human and remove AI formatting
def process(file):
    with open(file, 'r', encoding='utf-8') as f:
        txt = f.read()

    # Update imports
    txt = txt.replace("from repo_loader import", "from git_utils import")
    txt = txt.replace("from rag_engine import", "from vector import")
    txt = txt.replace("from agent import", "from graph import")

    # Remove the "How it works" section entirely
    txt = re.sub(r'st\.markdown\("### 📊 How it works"\)[\s\S]*?st\.markdown\(.*?Built with LangGraph.*?\)[\s\n]*', '', txt)
    
    # Remove large horizontal dividers
    txt = re.sub(r'(?m)^# ─+ .* ─+\n', '', txt)
    
    # Remove AI generated verbose inline comments
    txt = re.sub(r'(?m)^[ \t]*# Step \d+:.*\n', '', txt)
    txt = re.sub(r'(?m)^[ \t]*# Marge state updates.*\n', '', txt)
    txt = re.sub(r'(?m)^[ \t]*# Store results.*', '', txt)
    txt = re.sub(r'(?m)^[ \t]*# Handle potentially missing.*', '', txt)
    txt = re.sub(r'(?m)^[ \t]*# Generate a string representation.*', '', txt)
    txt = re.sub(r'(?m)^[ \t]*# Parses markdown.*', '', txt)
    
    # Remove File Top Docstrings
    txt = re.sub(r'(?ms)^\"\"\"[\s\S]*?\"\"\"\n\n?', '', txt)
    
    # Repair missing docstrings for custom render functions
    # (Since I blanket-removed docstrings above)
    txt = re.sub(r'(?ms)def render_mermaid\([^)]*\):[\n\s]*\"\"\"[\s\S]*?\"\"\"', 'def render_mermaid(text: str):', txt)
    txt = re.sub(r'(?ms)def generate_file_tree\([^)]*\):[\n\s]*\"\"\"[\s\S]*?\"\"\"', 'def generate_file_tree(repo_dir: str):', txt)

    # Double to Single newlines max
    txt = re.sub(r'\n{3,}', '\n\n', txt)

    with open(file, 'w', encoding='utf-8') as f:
        f.write(txt.strip() + '\n')

for x in os.listdir('.'):
    if x.endswith('.py') and x != "reformat.py":
        process(x)

print("Formatting complete")
