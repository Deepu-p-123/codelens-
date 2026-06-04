import requests

SUPPORTED_EXTENSIONS = [
    ".py", ".js", ".ts", ".jsx", ".tsx",
    ".html", ".css", ".md", ".json", ".yaml",
    ".yml", ".java", ".cpp", ".c", ".go", ".rs"
]

SKIP_DIRS = [
    "node_modules", ".git", "__pycache__", "dist",
    "build", ".next", "venv", ".env", "coverage"
]


def parse_github_url(url: str):
    """Extract owner and repo name from a GitHub URL."""
    url = url.rstrip("/")
    if "github.com/" not in url:
        raise ValueError("Not a valid GitHub URL.")
    path = url.split("github.com/")[-1]
    parts = path.split("/")
    if len(parts) < 2:
        raise ValueError("Could not extract owner/repo from URL.")
    return parts[0], parts[1]


def fetch_repo_files(repo_url: str, max_files: int = 20):
    """
    Fetch readable source files from a public GitHub repository.
    Returns a list of dicts: [{path, content}, ...]
    """
    owner, repo = parse_github_url(repo_url)

    # Try 'main' branch first, fall back to 'master'
    for branch in ["main", "master"]:
        api_url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
        res = requests.get(api_url, timeout=10)
        if res.status_code == 200:
            break
    else:
        raise ValueError(f"Could not access repo '{owner}/{repo}'. Make sure it's public and the URL is correct.")

    tree = res.json().get("tree", [])
    files_content = []

    for item in tree:
        if len(files_content) >= max_files:
            break

        path = item.get("path", "")

        # Skip unwanted directories
        if any(skip in path for skip in SKIP_DIRS):
            continue

        # Only process supported file types
        if item["type"] != "blob":
            continue
        if not any(path.endswith(ext) for ext in SUPPORTED_EXTENSIONS):
            continue

        raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{path}"
        try:
            file_res = requests.get(raw_url, timeout=10)
            if file_res.status_code == 200:
                content = file_res.text
                # Limit each file to 3000 chars to manage token usage
                files_content.append({
                    "path": path,
                    "content": content[:3000]
                })
        except Exception:
            continue  # Skip unreadable files silently

    return files_content, owner, repo, branch
