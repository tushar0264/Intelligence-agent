import sqlite3
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

DB_PATH = Path("leads_telemetry.db")


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS enriched_leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                source_type TEXT NOT NULL,
                contact_name TEXT,
                company_name TEXT NOT NULL,
                target_role_or_service TEXT NOT NULL,
                contact_email TEXT,
                location TEXT,
                lead_quality_score INTEGER,
                personalized_outreach TEXT,
                model_used TEXT NOT NULL,
                input_tokens INTEGER NOT NULL,
                output_tokens INTEGER NOT NULL,
                cost_usd REAL NOT NULL,
                latency_ms INTEGER NOT NULL
            )
            """
        )
        conn.commit()


def save_enrichment(
    source_type: str,
    lead_data: dict,
    model_used: str,
    input_tokens: int,
    output_tokens: int,
    cost_usd: float,
    latency_ms: int,
) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO enriched_leads (
                created_at, source_type, contact_name, company_name,
                target_role_or_service, contact_email, location,
                lead_quality_score, personalized_outreach,
                model_used, input_tokens, output_tokens, cost_usd, latency_ms
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                source_type,
                lead_data.get("contact_name"),
                lead_data.get("company_name", "Unknown"),
                lead_data.get("target_role_or_service", "General"),
                lead_data.get("contact_email"),
                lead_data.get("location", "Unspecified"),
                lead_data.get("lead_quality_score", 5),
                lead_data.get("personalized_outreach", ""),
                model_used,
                input_tokens,
                output_tokens,
                cost_usd,
                latency_ms,
            ),
        )
        conn.commit()


def fetch_all_records() -> pd.DataFrame:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            "SELECT * FROM enriched_leads ORDER BY id DESC", conn
        )


def clear_records() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM enriched_leads")
        conn.commit()