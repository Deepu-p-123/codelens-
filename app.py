import streamlit as st
import re
import os
import google.generativeai as genai
from groq import Groq
from dotenv import load_dotenv
from github_fetcher import fetch_repo_files
from prompt_builder import build_prompt

load_dotenv()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CodeLens – Explain Any GitHub Repo",
    page_icon="🔍",
    layout="wide"
)

# -- CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Global Glassmorphism Base */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #1a183a 50%, #0f0c29 100%);
        background-size: 400% 400%;
        animation: gradientShift 15s ease infinite;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Glassmorphism Card Style */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    
    /* Glowing Neon Borders */
    .neon-border-purple {
        border: 2px solid rgba(108, 99, 255, 0.3);
        box-shadow: 0 0 20px rgba(108, 99, 255, 0.2), inset 0 0 20px rgba(108, 99, 255, 0.1);
    }
    
    .neon-border-cyan {
        border: 2px solid rgba(72, 202, 228, 0.3);
        box-shadow: 0 0 20px rgba(72, 202, 228, 0.2), inset 0 0 20px rgba(72, 202, 228, 0.1);
    }
    
    /* Typography */
    h1 {
        font-size: 2.8rem !important;
        font-weight: 800 !important;
        background: linear-gradient(135deg, #6c63ff 0%, #48cae4 50%, #ff6b6b 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: 0 0 40px rgba(108, 99, 255, 0.3);
        margin-bottom: 0.5rem !important;
        letter-spacing: -1px;
    }
    
    h2, h3, h4 {
        color: #e4e6eb !important;
        font-weight: 600 !important;
    }
    
    p, label, div {
        color: #b0b3c7 !important;
    }
    
    /* Input Field with Glow */
    .stTextInput > div > div > input {
        background: rgba(30, 33, 48, 0.8) !important;
        border: 1px solid rgba(108, 99, 255, 0.3) !important;
        border-radius: 12px !important;
        color: #ffffff !important;
        font-size: 1rem !important;
        padding: 0.8rem 1.2rem !important;
        transition: all 0.3s ease !important;
        backdrop-filter: blur(10px);
    }
    
    .stTextInput > div > div > input:focus {
        border-color: rgba(108, 99, 255, 0.8) !important;
        box-shadow: 0 0 25px rgba(108, 99, 255, 0.4) !important;
        transform: translateY(-2px);
    }
    
    /* Button with Gradient + Glow Animation */
    .stButton > button {
        background: linear-gradient(135deg, #6c63ff 0%, #48cae4 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.8rem 2.5rem !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        width: 100% !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(108, 99, 255, 0.3);
        position: relative;
        overflow: hidden;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(108, 99, 255, 0.5), 0 0 40px rgba(72, 202, 228, 0.3);
    }
    
    .stButton > button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        transition: left 0.5s;
    }
    
    .stButton > button:hover::before {
        left: 100%;
    }
    
    /* Stat Boxes with Glassmorphism */
    .stat-box {
        background: rgba(30, 33, 48, 0.6);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border-radius: 14px;
        padding: 1.3rem;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
    }
    
    .stat-box:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 40px 0 rgba(108, 99, 255, 0.2);
        border-color: rgba(108, 99, 255, 0.3);
    }
    
    .stat-number { 
        font-size: 1.8rem; 
        font-weight: 700; 
        background: linear-gradient(135deg, #6c63ff, #48cae4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .stat-label { 
        font-size: 0.85rem; 
        color: #8b8fa8; 
        margin-top: 0.4rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Divider with Glow */
    .stDivider {
        background: linear-gradient(90deg, transparent, rgba(108, 99, 255, 0.3), transparent) !important;
        height: 1px !important;
    }
    
    /* Expander with Glass Effect */
    .streamlit-expanderHeader {
        background: rgba(30, 33, 48, 0.6) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 10px !important;
        color: #e4e6eb !important;
    }
    
    .streamlit-expanderHeader:hover {
        border-color: rgba(108, 99, 255, 0.5) !important;
        box-shadow: 0 0 20px rgba(108, 99, 255, 0.2);
    }
    
    /* Code Block */
    pre {
        background: rgba(15, 17, 23, 0.9) !important;
        border: 1px solid rgba(108, 99, 255, 0.2) !important;
        border-radius: 10px !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    }
    
    /* Footer */
    .footer {
        text-align: center;
        color: #4a4f6a;
        font-size: 0.85rem;
        margin-top: 3rem;
        padding-top: 1.5rem;
        border-top: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Spinner/Loading */
    .stSpinner > div {
        border-top-color: #6c63ff !important;
    }
    
    /* Alert/Toast Styling */
    .stStatus > div {
        background: rgba(30, 33, 48, 0.8);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(108, 99, 255, 0.2);
        border-radius: 10px;
    }
    
    /* Caption */
    .stCaption {
        color: #6c708e !important;
        font-size: 0.85rem !important;
    }
    
    /* Hide unnecessary Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Mesh Gradient Background Animation */
    .mesh-gradient {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        z-index: -1;
        background: 
            radial-gradient(at 29% 74%, rgba(108, 99, 255, 0.15) 0px, transparent 50%),
            radial-gradient(at 31% 83%, rgba(72, 202, 228, 0.15) 0px, transparent 50%),
            radial-gradient(at 77% 7%, rgba(255, 107, 107, 0.1) 0px, transparent 50%),
            radial-gradient(at 19% 18%, rgba(108, 99, 255, 0.1) 0px, transparent 50%),
            radial-gradient(at 70% 36%, rgba(72, 202, 228, 0.1) 0px, transparent 50%);
        animation: meshMove 20s ease-in-out infinite;
    }
    
    @keyframes meshMove {
        0%, 100% { transform: translate(0, 0) scale(1); }
        25% { transform: translate(20px, -20px) scale(1.05); }
        50% { transform: translate(-20px, 20px) scale(0.95); }
        75% { transform: translate(20px, 20px) scale(1.02); }
    }
</style>

<div class="mesh-gradient"></div>
""", unsafe_allow_html=True)


# ── Helper functions ──────────────────────────────────────────────────────────
def extract_mermaid(text: str):
    """Pull out mermaid diagram code from the AI response."""
    match = re.search(r"```mermaid\s*(.*?)```", text, re.DOTALL)
    return match.group(1).strip() if match else None


def remove_mermaid_block(text: str):
    """Remove mermaid block from markdown so we don't render it twice."""
    return re.sub(r"```mermaid\s*.*?```", "", text, flags=re.DOTALL).strip()


def run_with_fallback(prompt: str, placeholder):
    """
    Try Gemini first. If quota is exceeded (429), auto-switch to Groq.
    Streams the response and returns the full text.
    """
    full_response = ""

    # ── Try Gemini first ──────────────────────────────────────────────────────
    gemini_key = os.getenv("GEMINI_API_KEY")
    if gemini_key:
        try:
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel("gemini-2.0-flash")

            with st.spinner("⚡ Analyzing with Gemini..."):
                response = model.generate_content(prompt, stream=True)
                for chunk in response:
                    if chunk.text:
                        full_response += chunk.text
                        placeholder.markdown(
                            remove_mermaid_block(full_response) + "▌"
                        )
            st.toast("✅ Analysis done using Gemini!", icon="🟢")
            return full_response

        except Exception as e:
            if "429" in str(e) or "quota" in str(e).lower() or "RESOURCE_EXHAUSTED" in str(e):
                st.warning("⚠️ Gemini quota exceeded — switching to Groq automatically...")
                full_response = ""  # reset before retry
            else:
                st.error(f"❌ Gemini error: {e}")
                st.stop()

    # ── Fallback: Groq ────────────────────────────────────────────────────────
    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key:
        st.error("❌ Both Gemini quota exceeded and GROQ_API_KEY not found in .env")
        st.info("Add `GROQ_API_KEY=your-key` to your `.env` file. Get a free key at https://console.groq.com")
        st.stop()

    try:
        client = Groq(api_key=groq_key)

        with st.spinner("⚡ Analyzing with Groq (fallback)..."):
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=3000,
                stream=True
            )
            for chunk in response:
                text = chunk.choices[0].delta.content or ""
                full_response += text
                placeholder.markdown(
                    remove_mermaid_block(full_response) + "▌"
                )

        st.toast("✅ Analysis done using Groq (fallback)!", icon="🔵")
        return full_response

    except Exception as e:
        st.error(f"❌ Groq error: {e}")
        st.stop()


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# 🔍 CodeLens")
st.markdown("**Paste any public GitHub URL — get a plain-English explanation, architecture breakdown, and live diagram.**")
st.divider()

# ── Input Section ─────────────────────────────────────────────────────────────
col1, col2 = st.columns([4, 1])

with col1:
    repo_url = st.text_input(
        label="GitHub Repository URL",
        placeholder="https://github.com/owner/repository",
        label_visibility="collapsed"
    )

with col2:
    analyze_btn = st.button("🚀 Analyze", use_container_width=True)

st.caption("Try an example: `https://github.com/pallets/flask` · `https://github.com/psf/requests` · `https://github.com/tiangolo/fastapi`")
st.divider()


# ── Main Logic ────────────────────────────────────────────────────────────────
if analyze_btn:
    if not repo_url or "github.com" not in repo_url:
        st.error("⚠️ Please enter a valid public GitHub repository URL.")
    else:

        # Step 1 — Fetch repo files
        with st.status("🔎 Fetching repository files...", expanded=True) as status:
            try:
                st.write("📡 Connecting to GitHub API...")
                files, owner, repo, branch = fetch_repo_files(repo_url, max_files=20)

                if not files:
                    st.error("No readable source files found. Make sure the repo is public and contains code files.")
                    st.stop()

                st.write(f"✅ Found **{len(files)} files** in `{owner}/{repo}` (branch: `{branch}`)")
                st.write("🤖 Sending to Gemini for analysis...")
                prompt = build_prompt(files, owner, repo)
                status.update(label="✅ Files fetched! Analyzing...", state="running")

            except ValueError as e:
                st.error(f"❌ {e}")
                st.stop()
            except Exception as e:
                st.error(f"❌ Unexpected error while fetching repo: {e}")
                st.stop()

        # Step 2 — Stats row
        total_chars = sum(len(f["content"]) for f in files)
        col_a, col_b, col_c = st.columns(3)

        with col_a:
            st.markdown(f"""
            <div class="stat-box">
                <div class="stat-number">{len(files)}</div>
                <div class="stat-label">Files Analyzed</div>
            </div>""", unsafe_allow_html=True)

        with col_b:
            st.markdown(f"""
            <div class="stat-box">
                <div class="stat-number">{total_chars:,}</div>
                <div class="stat-label">Characters Read</div>
            </div>""", unsafe_allow_html=True)

        with col_c:
            st.markdown(f"""
            <div class="stat-box">
                <div class="stat-number">{owner}/{repo}</div>
                <div class="stat-label">Repository</div>
            </div>""", unsafe_allow_html=True)

        st.divider()

        # Step 3 — Call AI with automatic Gemini → Groq fallback
        st.subheader("🧠 Analysis")
        response_placeholder = st.empty()

        full_response = run_with_fallback(prompt, response_placeholder)

        # Final render without cursor
        response_placeholder.markdown(remove_mermaid_block(full_response))

        # Step 4 — Render Mermaid diagram
        mermaid_code = extract_mermaid(full_response)

        if mermaid_code:
            st.divider()
            st.subheader("🗺️ Architecture Diagram")

            # Sanitize common AI-generated Mermaid issues
            def sanitize_mermaid(code: str) -> str:
                import re as _re

                def clean_label(label: str) -> str:
                    """Remove characters that break Mermaid inside node labels."""
                    label = label.replace("(", "").replace(")", "")   # PS/PE error
                    label = label.replace("{", "").replace("}", "")   # diamond issues
                    label = label.replace(">", "").replace("<", "")   # tag issues
                    label = label.replace('"', "").replace("'", "")   # quote issues
                    label = label.strip()
                    return label

                lines = code.strip().splitlines()
                clean = []
                for line in lines:
                    # Fix unicode arrows/dashes
                    line = line.replace("\u2014", "-").replace("\u2192", "-->").replace("\u2190", "<--")
                    # Fix smart quotes
                    line = line.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
                    # Fix -->|label|> (extra >) → -->|label|
                    line = _re.sub(r'(\|[^|]*)\|>', r'\1|', line)
                    # Fix -->[label] style → -->|label|
                    line = _re.sub(r'-->\[([^\]]+)\](?=\s)', r'-->|\1| ', line)
                    # Fix double arrows
                    line = line.replace("-->>", "-->")
                    # Fix spaces inside node IDs like A [label] → A[label]
                    line = _re.sub(r'(\b\w+)\s+(\[)', r'\1\2', line)
                    # Clean parens/special chars INSIDE node labels [...]
                    line = _re.sub(r'\[([^\]]+)\]', lambda m: "[" + clean_label(m.group(1)) + "]", line)
                    # Clean parens/special chars INSIDE edge labels |...|
                    line = _re.sub(r'\|([^|]+)\|', lambda m: "|" + clean_label(m.group(1)) + "|", line)
                    clean.append(line)
                return "\n".join(clean)

            safe_mermaid = sanitize_mermaid(mermaid_code)

            mermaid_html = f"""
            <div style="background:#1a1d2e; border-radius:12px; padding:1.5rem; border:1px solid #3a3f5c;">
                <div id="mermaid-diagram" class="mermaid" style="background:transparent; text-align:center;">
                {safe_mermaid}
                </div>
                <div id="mermaid-error" style="display:none; color:#ff6b6b; padding:1rem; font-family:monospace; font-size:0.85rem;"></div>
            </div>
            <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
            <script>
                mermaid.initialize({{startOnLoad: false, theme: "dark", securityLevel: "loose"}});
                mermaid.run({{
                    querySelector: ".mermaid",
                }}).catch(function(err) {{
                    var el = document.getElementById("mermaid-diagram");
                    var errEl = document.getElementById("mermaid-error");
                    if (el) el.style.display = "none";
                    if (errEl) {{
                        errEl.style.display = "block";
                        errEl.innerHTML = "<b>⚠️ Diagram rendering failed</b><br>The AI generated invalid Mermaid syntax.<br><br><i>" + err.message + "</i><br><br>You can still copy the raw code below and paste it at <a href='https://mermaid.live' target='_blank' style='color:#6c63ff'>mermaid.live</a> to fix it.";
                    }}
                }});
            </script>
            """
            st.components.v1.html(mermaid_html, height=450, scrolling=True)

            with st.expander("📋 View / copy raw Mermaid code"):
                st.code(mermaid_code, language="text")
                st.caption("Paste this at [mermaid.live](https://mermaid.live) to edit and fix the diagram interactively.")

        # Step 5 — Files list
        st.divider()
        with st.expander(f"📂 View {len(files)} files that were analyzed"):
            for f in files:
                st.markdown(f"- `{f['path']}`")

        # Step 6 — Download
        st.divider()
        st.download_button(
            label="⬇️ Download Full Analysis (.md)",
            data=full_response,
            file_name=f"{repo}_analysis.md",
            mime="text/markdown",
            use_container_width=True
        )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
    Built with Gemini API + Streamlit · Works on any public GitHub repository
</div>
""", unsafe_allow_html=True)