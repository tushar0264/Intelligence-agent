from typing import Optional
from pydantic import BaseModel, Field

# Pricing per 1,000,000 tokens in USD
MODEL_PRICING_PER_1M: dict[str, dict[str, float]] = {
    "gemini-3.8-flash": {"input": 0.75, "output": 3.75},
    "gemini-3.1-flash-lite": {"input": 0.25, "output": 1.50},
    "gpt-6-luna": {"input": 0.10, "output": 0.50},
    "gpt-6.2-sol": {"input": 2.00, "output": 10.00},
    "demo-local-simulator": {"input": 0.00, "output": 0.00},
}


class LeadExtraction(BaseModel):
    contact_name: Optional[str] = Field(
        default=None, description="Full name of the recruiter, founder, or vendor contact"
    )
    company_name: str = Field(
        description="Name of the hiring company, agency, or B2B vendor"
    )
    target_role_or_service: str = Field(
        description="Primary job title or B2B service being offered"
    )
    contact_email: Optional[str] = Field(
        default=None, description="Extracted email address if present"
    )
    location: str = Field(
        default="Remote / Unspecified", description="City, state, country, or Remote"
    )
    lead_quality_score: int = Field(
        ge=1, le=10, description="1-10 score based on clarity, direct contact info, and actionability"
    )
    personalized_outreach: str = Field(
        description="A concise 2-sentence cold outreach message tailored to this listing"
    )


def calculate_usd_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """Calculates exact USD cost for a single LLM call based on token usage."""
    rates = MODEL_PRICING_PER_1M.get(model, {"input": 0.0, "output": 0.0})
    input_cost = (input_tokens / 1_000_000) * rates["input"]
    output_cost = (output_tokens / 1_000_000) * rates["output"]
    return round(input_cost + output_cost, 6)