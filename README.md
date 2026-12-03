# LeadPulse AI — B2B Lead Intelligence & LLM FinOps Engine

**LeadPulse AI** is an end-to-end Python AI pipeline and FinOps command center that converts unstructured web listings, job boards, and B2B vendor posts into **Pydantic-validated JSON leads**—complete with automated lead scoring, tailored cold outreach drafts, and real-time **USD API token spend observability**.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/UI-Streamlit_Dark_SaaS-FF4B4B?logo=streamlit&logoColor=white)
![Pydantic](https://img.shields.io/badge/Schema-Pydantic_v2-E92063?logo=pydantic&logoColor=white)
![SQLite](https://img.shields.io/badge/Telemetry-SQLite-003B57?logo=sqlite&logoColor=white)

---

## Dashboard Preview

> *Add your dashboard screenshot to `assets/dashboard.png` and uncomment the line below before pushing to GitHub.*

<!-- ![LeadPulse AI Dashboard](assets/dashboard.png) -->

---

## Key Engineering Highlights

- **Schema-Enforced Structured Outputs (`Pydantic v2`):** Guarantees deterministic JSON extraction (`contact_name`, `company_name`, `target_role_or_service`, `contact_email`, `location`, `lead_quality_score`, and `personalized_outreach`) across both **Google Gemini** and **OpenAI** SDKs.
- **Real-Time LLM FinOps & Cost Observability:** Tracks exact prompt tokens, completion tokens, API latency (`ms`), and per-request **USD spend** in SQLite, projecting 1,000-lead batch costs dynamically.
- **Dark SaaS Command-Center UI:** Custom-themed Streamlit interface featuring KPI cards, color-coded lead-intent badges, interactive token & score bar charts, and a filterable audit log with progress bars.
- **Multi-Source Ingestion Pipeline:**
  - **Single Post Extractor:** Paste raw LinkedIn posts, recruiter blasts, or directory listings with instant card preview.
  - **Live URL Scraper:** Fetches and cleans webpage DOM text using `requests` + `BeautifulSoup4`.
  - **Batch CSV Pipeline:** Processes multi-row CSV datasets with live progress bars and one-click CSV export.
- **Zero-Cost Demo Mode (`demo-local-simulator`):** Built-in deterministic fallback so recruiters and reviewers can test the full UI and telemetry logging immediately without configuring API keys.

---

## System Architecture

```mermaid
flowchart LR
    A[Raw Text / Live URL / CSV] --> B[BeautifulSoup4 Cleaner]
    B --> C{LLM Model Router}
    C -->|Gemini SDK| D[Pydantic v2 Validator]
    C -->|OpenAI SDK| D
    C -->|Demo Simulator| D
    D --> E[USD Token Cost Calculator]
    E --> F[(SQLite Telemetry DB)]
    F --> G[Streamlit SaaS Dashboard & CSV Export]
```

---

## Example: Unstructured Input $\rightarrow$ Validated JSON Output

**Raw Input Post:**
> `We're Hiring | Generative AI Engineer | Experience: 5–12 Years | Company: Pragma Edge | Location: Hyderabad | Share your updated resume at durgaprasad.kannam@pragmaedge.com — Durga Prasad Kannam, Talent Acquisition Lead.`

**Extracted JSON & FinOps Telemetry:**
```json
{
  "lead": {
    "contact_name": "Durga Prasad Kannam",
    "company_name": "Pragma Edge",
    "target_role_or_service": "Generative AI Engineer",
    "contact_email": "durgaprasad.kannam@pragmaedge.com",
    "location": "Hyderabad",
    "lead_quality_score": 9,
    "personalized_outreach": "Hi Durga, I saw Pragma Edge is hiring a Generative AI Engineer in Hyderabad and would love to connect. I have hands-on experience building production LLM, RAG, and Python automation pipelines."
  },
  "model": "gpt-6-luna",
  "input_tokens": 142,
  "output_tokens": 118,
  "cost_usd": 0.000073,
  "latency_ms": 640
}
```

---

## FinOps Cost Benchmark (Per 1,000 Leads)

Benchmarked on a real dataset of **263 scraped LinkedIn job & vendor posts** (yielding **137 deduplicated recipient leads**), assuming an average of **~450 input tokens** and **~120 output tokens** per enriched lead:

| Provider & Model | Input Rate / 1M | Output Rate / 1M | Est. Cost / 1,000 Leads | Best Use Case |
| :--- | :---: | :---: | :---: | :--- |
| **`gpt-6-luna`** | $0.10 | $0.50 | **$0.11 USD** | High-volume batch CSV enrichment |
| **`gemini-3.1-flash-lite`** | $0.25 | $1.50 | **$0.29 USD** | Fast classification & low-cost extraction |
| **`gemini-3.8-flash`** | $0.75 | $3.75 | **$0.79 USD** | Balanced extraction & outreach generation |
| **`gpt-6.2-sol`** | $2.00 | $10.00 | **$2.10 USD** | Complex multi-role parsing & custom pitches |
| **`demo-local-simulator`** | $0.00 | $0.00 | **$0.00 USD** | Local UI testing without API keys |

---

## Project Structure

```text
b2b-lead-intelligence-agent/
├── .streamlit/
│   └── config.toml          # Custom dark SaaS theme configuration
├── src/
│   ├── __init__.py
│   ├── models.py            # Pydantic schemas & USD per-1M token pricing engine
│   ├── database.py          # SQLite persistence for enriched leads & FinOps logs
│   ├── scraper.py           # BeautifulSoup4 HTML parser & curated sample listings
│   └── agent.py             # Multi-provider LLM orchestrator (Gemini / OpenAI / Demo)
├── app.py                   # Streamlit SaaS dashboard & visual analytics
├── requirements.txt         # Project dependencies
├── .env.example             # Environment variable template
├── .gitignore               # Excludes .env, .venv, and local SQLite databases
└── README.md
```

---

## Quickstart

### 1. Clone & Create Virtual Environment

```bash
git clone https://github.com/YOUR_USERNAME/b2b-lead-intelligence-agent.git
cd b2b-lead-intelligence-agent
python -m venv .venv
```

Activate the virtual environment:

- **Windows (Command Prompt):**
  ```cmd
  .venv\Scripts\activate.bat
  ```
- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 2. Install Dependencies & Configure API Keys

```bash
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and add at least one API key (or leave blank to test using `demo-local-simulator` in the UI):

```env
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Launch the Dashboard

```bash
streamlit run app.py
```

Open **`http://localhost:8501`** in your browser.

---

## Roadmap

- [ ] **Semantic Embedding Deduplication:** Skip reposted job/vendor blasts via cosine similarity before invoking the LLM to cut batch token spend by ~35%.
- [ ] **Async FastAPI Backend:** Add concurrent worker endpoints (`/enrich`, `/batch`) with rate-limit backoff.
- [ ] **Hard USD Budget Circuit Breaker:** Automatically pause batch runs when cumulative spend hits a user-defined `$` cap.

---

## Tech Stack

- **Core:** Python 3.11+, Pydantic v2, SQLite3, Pandas
- **AI / LLM SDKs:** `google-genai`, `openai`
- **Web Scraping:** `requests`, `beautifulsoup4`
- **Frontend & Visualization:** Streamlit + Custom CSS