# 🔍 CodeLens — Explain Any GitHub Repository with AI

CodeLens is an AI-powered tool that takes any public GitHub repository URL and generates a plain-English explanation, architecture breakdown, data flow walkthrough, and a live Mermaid architecture diagram — powered by Claude (Anthropic).

---

## 🎯 Problem It Solves

Every developer knows the pain of opening an unfamiliar codebase and not knowing where to start. CodeLens solves this by giving you an instant, structured understanding of any project — in plain English.

---

## ✨ Features

- 📡 **Fetches source files** directly from any public GitHub repo
- 🤖 **Claude-powered analysis** — plain English explanation, not jargon
- 🗺️ **Live Mermaid diagram** — auto-generated architecture flowchart
- 📁 **Key files breakdown** — know what to read first
- ⬇️ **Download analysis** as a Markdown file
- ⚡ **Streaming output** — see results appear in real time

---

## 🏗️ Architecture

```
User Input (GitHub URL)
        │
        ▼
GitHub Contents API  ──→  Fetch up to 20 source files
        │
        ▼
Prompt Builder  ──→  Structured prompt with all file contents
        │
        ▼
Claude API (claude-sonnet-4)  ──→  Streamed analysis response
        │
        ▼
Streamlit UI  ──→  Rendered markdown + Mermaid diagram
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend + Backend | Streamlit (Python) |
| AI Model | Claude Sonnet 4 (Anthropic) |
| GitHub Data | GitHub REST API (public, no auth) |
| Diagram Rendering | Mermaid.js (CDN) |
| Deployment | Streamlit Cloud |

---

## 🚀 Running Locally

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/codebase-explainer
cd codebase-explainer
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Add your API key

Create a file at `.streamlit/secrets.toml`:
```toml
ANTHROPIC_API_KEY = "your-anthropic-api-key-here"
```

Get your API key from: https://console.anthropic.com

### 4. Run the app
```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## ☁️ Deploying to Streamlit Cloud (Free)

1. Push your code to a **public GitHub repo** (make sure `.streamlit/secrets.toml` is in `.gitignore`)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app** → connect your repo → set `app.py` as the main file
4. Under **Advanced settings → Secrets**, paste:
   ```
   ANTHROPIC_API_KEY = "your-api-key-here"
   ```
5. Click **Deploy** — live in ~2 minutes!

---

## 📁 Project Structure

```
codebase-explainer/
├── app.py              # Streamlit UI + main application logic
├── github_fetcher.py   # GitHub API integration (fetches repo files)
├── prompt_builder.py   # Structures the prompt sent to Claude
├── requirements.txt    # Python dependencies
├── .gitignore
├── .streamlit/
│   └── secrets.toml    # API keys (NOT committed to GitHub)
└── README.md
```

---

## ⚠️ Known Limitations

- Only works with **public** GitHub repositories
- Analyzes up to **20 files** per repo (to stay within token limits)
- Very large files are **truncated at 3,000 characters**
- Accuracy depends on how well-structured the codebase is

---

## 🔮 Future Improvements

- Support private repos via GitHub OAuth
- Let users select which files to include
- Add file tree visualization
- Export analysis as PDF
- Support GitLab and Bitbucket URLs

---

## 📄 License

MIT License — free to use and modify.
