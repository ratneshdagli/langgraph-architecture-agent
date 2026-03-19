import os
import shutil
import tempfile
from pathlib import Path
from git import Repo
from langchain_core.documents import Document

CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rs", ".rb",
    ".cpp", ".c", ".h", ".hpp", ".cs", ".swift", ".kt", ".scala",
    ".php", ".r", ".m", ".sql", ".sh", ".bash", ".zsh",
    ".yaml", ".yml", ".json", ".toml", ".ini", ".cfg", ".conf",
    ".md", ".rst", ".txt", ".html", ".css", ".scss", ".less",
    ".dockerfile", ".docker-compose.yml", ".env.example", ".gitignore",
    ".proto", ".graphql", ".gql",
}

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "env",
    ".env", "dist", "build", ".next", ".nuxt", "target", "bin", "obj",
    ".tox", ".mypy_cache", ".pytest_cache", ".eggs", "*.egg-info",
    "vendor", "bower_components", ".idea", ".vscode", ".vs",
    "coverage", ".nyc_output", "htmlcov",
}

MAX_FILE_SIZE = 100 * 1024

def clone_repo(github_url: str) -> str:
    url = github_url.strip().rstrip("/")
    if not url.endswith(".git"):
        url += ".git"
    temp_dir = tempfile.mkdtemp(prefix="repo_explainer_")
    try:
        Repo.clone_from(url, temp_dir, depth=1)
        return temp_dir
    except Exception as e:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise RuntimeError(f"Failed to clone repository: {e}")

def load_repo_files(repo_dir: str) -> list[Document]:
    documents = []
    repo_path = Path(repo_dir)
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for filename in files:
            filepath = Path(root) / filename
            ext = filepath.suffix.lower()
            if ext not in CODE_EXTENSIONS and filepath.name.lower() not in {
                "dockerfile", "makefile", "rakefile", "gemfile", "procfile",
                "docker-compose.yml", "docker-compose.yaml",
            }:
                continue
            try:
                if filepath.stat().st_size > MAX_FILE_SIZE or filepath.stat().st_size == 0:
                    continue
            except OSError:
                continue
            try:
                content = filepath.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            rel_path = filepath.relative_to(repo_path)
            documents.append(Document(
                page_content=f"# File: {rel_path}\n\n{content}",
                metadata={"source": str(rel_path), "extension": ext, "filename": filepath.name}
            ))
    return documents

def cleanup_repo(repo_dir: str):
    shutil.rmtree(repo_dir, ignore_errors=True)
