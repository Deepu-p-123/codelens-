def build_prompt(files: list, owner: str, repo: str) -> str:
    """
    Build the Claude prompt from fetched repo files.
    Structured to get clean, sectioned output.
    """
    file_text = ""
    for f in files:
        file_text += f"\n\n{'='*60}\nFILE: {f['path']}\n{'='*60}\n{f['content']}"

    prompt = f"""You are an expert software architect and technical writer.

A developer has shared the source code of a GitHub repository: **{owner}/{repo}**

Your job is to analyze it and produce a clear, beginner-friendly explanation.

---

Respond with exactly these 7 sections, using these exact headings:

## 📌 What This Project Does
Write 3–5 sentences in plain English. What is this tool/app? What problem does it solve? Who would use it?

## 🏗️ Architecture Breakdown
List each major component or module. For each, write 1–2 sentences explaining its role.

## 🔄 Data Flow
Describe step-by-step how data moves through the system, from user input to final output. Use numbered steps.

## 📁 Key Files
List the 4–6 most important files. For each, write what it does and why it matters.

## 🛠️ Tech Stack
List languages, frameworks, libraries, and tools used. Group them (e.g. Backend, Frontend, Database).

## 🗺️ Architecture Diagram
Generate a Mermaid flowchart showing the system architecture.
STRICT RULES for the Mermaid code (violations will break rendering):
- Start with: flowchart TD
- Use ONLY this arrow style: --> or -->|label text|
- NEVER use: -->|label|> or -->> or ==> or -.->
- Node IDs must be simple letters/numbers only: A, B, C1 (no spaces in IDs)
- Node labels in square brackets: A[My Label]
- Keep labels under 5 words
- Do NOT use subgraph
- Example of valid syntax: A[User] -->|sends URL| B[App]

## 💡 Where to Start
If you were a new developer joining this project, what is the ONE file or concept you'd read first, and why?

---

Here is the codebase ({len(files)} files):
{file_text}

Be concise, clear, and avoid unnecessary jargon. Write as if explaining to a junior developer on their first day.
"""
    return prompt