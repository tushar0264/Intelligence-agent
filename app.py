import pandas as pd
import streamlit as st
from src.agent import run_enrichment_pipeline
from src.database import clear_records, fetch_all_records, init_db, save_enrichment
from src.models import MODEL_PRICING_PER_1M
from src.scraper import SAMPLE_RAW_LISTINGS, scrape_url_text

st.set_page_config(
    page_title="LeadPulse AI | B2B Lead Intelligence & FinOps",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)
init_db()

# --- CUSTOM SAAS CSS ---
st.markdown(
    """
    <style>
    /* Tighten top padding & clean fonts */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1280px;
    }

    /* Hero Banner */
    .hero-box {
        background: linear-gradient(135deg, #1E1B4B 0%, #111827 55%, #064E3B 100%);
        border: 1px solid rgba(99, 102, 241, 0.35);
        border-radius: 16px;
        padding: 24px 28px;
        margin-bottom: 22px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(99, 102, 241, 0.2);
        color: #A5B4FC;
        border: 1px solid rgba(165, 180, 252, 0.35);
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        color: #FFFFFF;
        margin: 0 0 6px 0;
        line-height: 1.2;
    }
    .hero-sub {
        color: #9CA3AF;
        font-size: 0.95rem;
        margin: 0;
    }

    /* Custom KPI Cards */
    .kpi-card {
        background: #111827;
        border: 1px solid #1F2937;
        border-top: 3px solid #6366F1;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.2);
    }
    .kpi-card.green { border-top-color: #10B981; }
    .kpi-card.amber { border-top-color: #F59E0B; }
    .kpi-card.cyan  { border-top-color: #06B6D4; }
    .kpi-label {
        color: #9CA3AF;
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        margin-bottom: 6px;
    }
    .kpi-value {
        color: #F9FAFB;
        font-size: 1.65rem;
        font-weight: 700;
        line-height: 1.1;
    }
    .kpi-foot {
        color: #6B7280;
        font-size: 0.78rem;
        margin-top: 6px;
    }

    /* Enriched Lead Result Card */
    .lead-card {
        background: #111827;
        border: 1px solid #374151;
        border-radius: 14px;
        padding: 20px 24px;
        margin-top: 12px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    }
    .lead-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
        border-bottom: 1px solid #1F2937;
        padding-bottom: 12px;
        margin-bottom: 14px;
    }
    .lead-role {
        font-size: 1.2rem;
        font-weight: 700;
        color: #F9FAFB;
    }
    .lead-company {
        color: #818CF8;
        font-weight: 600;
        font-size: 0.95rem;
    }
    .score-pill {
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    .score-high { background: rgba(16, 185, 129, 0.18); color: #34D399; border: 1px solid #059669; }
    .score-mid  { background: rgba(245, 158, 11, 0.18); color: #FBBF24; border: 1px solid #D97706; }
    .score-low  { background: rgba(239, 68, 68, 0.18); color: #F87171; border: 1px solid #DC2626; }

    .meta-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 16px;
        margin-bottom: 14px;
        font-size: 0.9rem;
        color: #D1D5DB;
    }
    .meta-tag {
        background: #1F2937;
        padding: 5px 12px;
        border-radius: 8px;
        border: 1px solid #374151;
    }
    .pitch-box {
        background: #0B0F19;
        border-left: 3px solid #10B981;
        padding: 12px 16px;
        border-radius: 0 8px 8px 0;
        color: #E5E7EB;
        font-size: 0.92rem;
        line-height: 1.5;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_lead_card(res: dict) -> None:
    """Renders a sleek visual card for an enriched lead instead of raw JSON."""
    lead = res["lead"]
    score = int(lead.get("lead_quality_score", 5))
    if score >= 8:
        pill_cls, pill_txt = "score-high", f"★ {score}/10 High Intent"
    elif score >= 5:
        pill_cls, pill_txt = "score-mid", f"● {score}/10 Moderate Fit"
    else:
        pill_cls, pill_txt = "score-low", f"▼ {score}/10 Low Fit"

    email = lead.get("contact_email") or "No email listed"
    contact = lead.get("contact_name") or "Direct Contact"
    location = lead.get("location") or "Unspecified"

    st.markdown(
        f"""
        <div class="lead-card">
            <div class="lead-header">
                <div>
                    <div class="lead-role">{lead.get("target_role_or_service", "Opportunity")}</div>
                    <div class="lead-company">🏢 {lead.get("company_name", "Unknown")}</div>
                </div>
                <span class="score-pill {pill_cls}">{pill_txt}</span>
            </div>
            <div class="meta-grid">
                <span class="meta-tag">👤 <b>Contact:</b> {contact}</span>
                <span class="meta-tag">✉️ <b>Email:</b> {email}</span>
                <span class="meta-tag">📍 <b>Location:</b> {location}</span>
                <span class="meta-tag">⚡ <b>Cost:</b> ${res["cost_usd"]:.6f} ({res["latency_ms"]} ms)</span>
            </div>
            <div style="font-size: 0.78rem; color: #9CA3AF; text-transform: uppercase; font-weight: 600; margin-bottom: 6px;">
                AI-Generated Cold Outreach Draft
            </div>
            <div class="pitch-box">{lead.get("personalized_outreach", "")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --- SIDEBAR ---
with st.sidebar:
    st.markdown("### ⚙️ Engine & FinOps Config")
    selected_model = st.selectbox(
        "Active LLM Model",
        options=list(MODEL_PRICING_PER_1M.keys()),
        index=0,
        help="Switch between Google Gemini, OpenAI, or the zero-cost local simulator.",
    )
    rates = MODEL_PRICING_PER_1M[selected_model]

    st.markdown(
        f"""
        <div style="background:#1F2937; border:1px solid #374151; border-radius:10px; padding:12px 14px; margin:10px 0;">
            <div style="font-size:0.75rem; color:#9CA3AF; text-transform:uppercase; font-weight:600;">Token Pricing (per 1M)</div>
            <div style="margin-top:6px; font-size:0.9rem;">📥 Input: <b>${rates['input']:.2f} USD</b></div>
            <div style="margin-top:2px; font-size:0.9rem;">📤 Output: <b>${rates['output']:.2f} USD</b></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    st.markdown("### 🗄️ Workspace Controls")
    if st.button("🗑️ Reset Telemetry Database", use_container_width=True):
        clear_records()
        st.rerun()

# --- HERO HEADER ---
st.markdown(
    f"""
    <div class="hero-box">
        <div class="hero-badge">⚡ Autonomous B2B Intelligence & FinOps</div>
        <h1 class="hero-title">LeadPulse AI Extraction Engine</h1>
        <p class="hero-sub">
            Convert raw social posts, job boards, and vendor listings into Pydantic-validated leads with real-time USD token spend observability.
            Active engine: <b style="color:#A5B4FC;">{selected_model}</b>
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- TOP KPI CARDS ---
df_history = fetch_all_records()
total_leads = len(df_history)
total_usd = float(df_history["cost_usd"].sum()) if total_leads else 0.0
avg_cost = (total_usd / total_leads) if total_leads else 0.0
total_tokens = (
    int(df_history["input_tokens"].sum() + df_history["output_tokens"].sum())
    if total_leads
    else 0
)
avg_score = float(df_history["lead_quality_score"].mean()) if total_leads else 0.0

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Enriched Leads</div>
            <div class="kpi-value">{total_leads}</div>
            <div class="kpi-foot">Avg Quality Score: {avg_score:.1f} / 10</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f"""
        <div class="kpi-card green">
            <div class="kpi-label">Total API Spend (USD)</div>
            <div class="kpi-value">${total_usd:.6f}</div>
            <div class="kpi-foot">Est. 1k leads: ${avg_cost * 1000:.2f} USD</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k3:
    st.markdown(
        f"""
        <div class="kpi-card amber">
            <div class="kpi-label">Avg Cost / Lead</div>
            <div class="kpi-value">${avg_cost:.6f}</div>
            <div class="kpi-foot">Per validated JSON record</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k4:
    st.markdown(
        f"""
        <div class="kpi-card cyan">
            <div class="kpi-label">Tokens Processed</div>
            <div class="kpi-value">{total_tokens:,}</div>
            <div class="kpi-foot">Prompt + Completion tokens</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

# --- EXTRACTION WORKSPACE ---
tab_text, tab_url, tab_csv = st.tabs(
    ["📝 Single Post Extractor", "🌐 Live URL Scraper", "📂 Batch CSV Pipeline"]
)

with tab_text:
    c_left, c_right = st.columns([1.15, 1], gap="large")
    with c_left:
        sample_choice = st.selectbox(
            "Quick-Load Sample Listing",
            options=[
                "Custom Input",
                "Sample 1: Tech Hiring Post",
                "Sample 2: Local Logistics Fleet",
                "Sample 3: Agency Listing",
            ],
        )
        default_text = ""
        if sample_choice == "Sample 1: Tech Hiring Post":
            default_text = SAMPLE_RAW_LISTINGS[0]
        elif sample_choice == "Sample 2: Local Logistics Fleet":
            default_text = SAMPLE_RAW_LISTINGS[1]
        elif sample_choice == "Sample 3: Agency Listing":
            default_text = SAMPLE_RAW_LISTINGS[2]

        raw_input = st.text_area(
            "Raw Unstructured Text",
            value=default_text,
            height=200,
            placeholder="Paste a LinkedIn job post, recruiter blast, or B2B vendor listing...",
        )
        run_single = st.button("⚡ Extract & Enrich Lead", type="primary", use_container_width=True)

    with c_right:
        st.markdown("#### Live Extraction Preview")
        if run_single:
            if not raw_input.strip():
                st.warning("Paste or select a listing on the left first.")
            else:
                try:
                    with st.spinner(f"Running {selected_model}..."):
                        res = run_enrichment_pipeline(raw_input, selected_model)
                        save_enrichment(
                            source_type="Manual Text",
                            lead_data=res["lead"],
                            model_used=res["model"],
                            input_tokens=res["input_tokens"],
                            output_tokens=res["output_tokens"],
                            cost_usd=res["cost_usd"],
                            latency_ms=res["latency_ms"],
                        )
                    render_lead_card(res)
                    with st.expander("View Raw Pydantic JSON Payload"):
                        st.json(res["lead"])
                except Exception as exc:
                    st.error(f"Pipeline error: {exc}")
        else:
            st.info("Select a sample listing and click **Extract & Enrich Lead** to preview the structured card and USD token telemetry.")

with tab_url:
    target_url = st.text_input(
        "Target Webpage URL",
        placeholder="https://example.com/careers",
    )
    if st.button("🌐 Scrape & Enrich URL", type="primary"):
        if not target_url.strip():
            st.warning("Please enter a valid URL.")
        else:
            try:
                with st.spinner("Scraping DOM via BeautifulSoup4 & running LLM extraction..."):
                    scraped_text = scrape_url_text(target_url)
                    res = run_enrichment_pipeline(scraped_text, selected_model)
                    save_enrichment(
                        source_type=f"URL: {target_url[:30]}",
                        lead_data=res["lead"],
                        model_used=res["model"],
                        input_tokens=res["input_tokens"],
                        output_tokens=res["output_tokens"],
                        cost_usd=res["cost_usd"],
                        latency_ms=res["latency_ms"],
                    )
                render_lead_card(res)
            except Exception as exc:
                st.error(f"Scraping/Extraction error: {exc}")

with tab_csv:
    uploaded_csv = st.file_uploader(
        "Upload CSV File (e.g., posts.csv)", type=["csv"]
    )
    if uploaded_csv is not None:
        batch_df = pd.read_csv(uploaded_csv)
        text_col = next(
            (c for c in batch_df.columns if c.lower() in ["post text", "text", "description"]),
            batch_df.columns[0],
        )
        col_a, col_b = st.columns([2, 1])
        with col_a:
            max_rows = st.slider(
                "Rows to process in this batch",
                min_value=1,
                max_value=min(25, len(batch_df)),
                value=min(5, len(batch_df)),
            )
        with col_b:
            st.metric("Detected Text Column", text_col)

        if st.button("🚀 Run Batch Enrichment", type="primary"):
            progress = st.progress(0)
            for idx, row in batch_df.head(max_rows).iterrows():
                res = run_enrichment_pipeline(str(row[text_col]), selected_model)
                save_enrichment(
                    source_type="Batch CSV",
                    lead_data=res["lead"],
                    model_used=res["model"],
                    input_tokens=res["input_tokens"],
                    output_tokens=res["output_tokens"],
                    cost_usd=res["cost_usd"],
                    latency_ms=res["latency_ms"],
                )
                progress.progress((idx + 1) / max_rows)
            st.success(f"Batch complete! Enriched {max_rows} leads.")
            st.rerun()

st.divider()

# --- FINOPS ANALYTICS & AUDIT LOG ---
latest_df = fetch_all_records()

if not latest_df.empty:
    st.subheader("📊 FinOps Telemetry & Lead Quality Analytics")
    chart_col1, chart_col2 = st.columns(2, gap="large")

    with chart_col1:
        st.caption("Token Consumption by Model (Input vs Output)")
        token_by_model = (
            latest_df.groupby("model_used")[["input_tokens", "output_tokens"]]
            .sum()
        )
        st.bar_chart(token_by_model, color=["#6366F1", "#10B981"])

    with chart_col2:
        st.caption("Lead Quality Score Distribution (1–10)")
        score_counts = (
            latest_df["lead_quality_score"]
            .value_counts()
            .sort_index()
        )
        st.bar_chart(score_counts, color="#06B6D4")

    st.subheader("🗂️ Enriched Leads & USD Cost Audit Log")
    display_cols = [
        "created_at",
        "company_name",
        "target_role_or_service",
        "contact_email",
        "lead_quality_score",
        "model_used",
        "input_tokens",
        "output_tokens",
        "cost_usd",
        "latency_ms",
    ]
    st.dataframe(
        latest_df[display_cols],
        use_container_width=True,
        hide_index=True,
        column_config={
            "created_at": st.column_config.TextColumn("Timestamp (UTC)"),
            "company_name": st.column_config.TextColumn("Company"),
            "target_role_or_service": st.column_config.TextColumn("Role / Service"),
            "contact_email": st.column_config.TextColumn("Email"),
            "lead_quality_score": st.column_config.ProgressColumn(
                "Lead Score",
                min_value=0,
                max_value=10,
                format="%d/10",
            ),
            "model_used": st.column_config.TextColumn("Model"),
            "input_tokens": st.column_config.NumberColumn("In Tokens", format="%d"),
            "output_tokens": st.column_config.NumberColumn("Out Tokens", format="%d"),
            "cost_usd": st.column_config.NumberColumn("Cost (USD)", format="$%.6f"),
            "latency_ms": st.column_config.NumberColumn("Latency", format="%d ms"),
        },
    )

    csv_export = latest_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Export Enriched Leads & FinOps CSV",
        data=csv_export,
        file_name="enriched_b2b_leads_finops.csv",
        mime="text/csv",
    )
else:
    st.info("No telemetry recorded yet. Run an extraction above to populate the FinOps charts and audit table.")