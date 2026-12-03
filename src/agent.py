import os
import re
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from openai import OpenAI
from src.models import LeadExtraction, calculate_usd_cost

load_dotenv()

SYSTEM_PROMPT = (
    "You are an expert B2B Data Extraction & Lead Intelligence Agent. "
    "Extract structured fields from unstructured job posts, recruiter blasts, or vendor listings. "
    "Score lead_quality_score from 1 to 10 (10 = verified email + clear company + specific role/service). "
    "Write a sharp, 2-sentence personalized cold outreach email tailored to the extracted details."
)


def _simulate_extraction(raw_text: str) -> tuple[LeadExtraction, int, int]:
    """Zero-cost deterministic fallback when no API key is configured."""
    email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", raw_text)
    email = email_match.group(0) if email_match else None

    first_line = next((l.strip() for l in raw_text.splitlines() if l.strip()), "Target Opportunity")
    company = email.split("@")[1].split(".")[0].capitalize() if email else "Independent Organization"

    extracted = LeadExtraction(
        contact_name="Hiring / Vendor Contact",
        company_name=company,
        target_role_or_service=first_line[:65],
        contact_email=email,
        location="Hybrid / Remote",
        lead_quality_score=8 if email else 4,
        personalized_outreach=(
            f"Hi team at {company}, I came across your listing regarding {first_line[:45]} "
            f"and would love to connect. I have hands-on experience delivering production Python and AI automation solutions."
        ),
    )
    est_in = max(50, len(raw_text) // 4)
    est_out = 115
    return extracted, est_in, est_out


def run_enrichment_pipeline(raw_text: str, model: str) -> dict:
    """Runs LLM extraction, measures latency, and calculates exact USD API cost."""
    start_time = time.perf_counter()

    if model == "demo-local-simulator":
        parsed, in_tokens, out_tokens = _simulate_extraction(raw_text)

    elif model.startswith("gemini"):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing in your .env file.")
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model,
            contents=raw_text,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                response_schema=LeadExtraction,
                temperature=0.2,
            ),
        )
        parsed = LeadExtraction.model_validate_json(response.text)
        usage = response.usage_metadata
        in_tokens = getattr(usage, "prompt_token_count", 0) or 0
        out_tokens = getattr(usage, "candidates_token_count", 0) or 0

    elif model.startswith("gpt"):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is missing in your .env file.")
        client = OpenAI(api_key=api_key)
        completion = client.beta.chat.completions.parse(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": raw_text},
            ],
            response_format=LeadExtraction,
            temperature=0.2,
        )
        parsed = completion.choices[0].message.parsed
        in_tokens = completion.usage.prompt_tokens
        out_tokens = completion.usage.completion_tokens

    else:
        raise ValueError(f"Unsupported model: {model}")

    latency_ms = int((time.perf_counter() - start_time) * 1000)
    cost_usd = calculate_usd_cost(model, in_tokens, out_tokens)

    return {
        "lead": parsed.model_dump(),
        "model": model,
        "input_tokens": in_tokens,
        "output_tokens": out_tokens,
        "cost_usd": cost_usd,
        "latency_ms": latency_ms,
    }