import requests
from bs4 import BeautifulSoup

SAMPLE_RAW_LISTINGS = [
    """🚀 Urgent Hiring: Lead AI & Python Engineer!
Location: Bengaluru / Hybrid | Experience: 4–7 Years
We are scaling our enterprise LLM platform at Pragma Edge. Looking for strong Python, FastAPI, RAG, and LangGraph skills.
Send your updated resume to durgaprasad.kannam@pragmaedge.com — Durga Prasad Kannam, Talent Acquisition Lead.""",

    """Direct Fleet & Tempo Partner Onboarding — Sadar Bazar & Azad Market Hub
Contact: Rajesh Sharma (Apex Cargo Movers)
We operate 12 Tata Ace and Eeco commercial vehicles for same-day wholesale textile & hosiery dispatch across Delhi NCR.
Reach out at dispatch@apexcargodelhi.in for B2B monthly rate cards.""",

    """Role: Senior Fullstack Java & React Developer
Company: BlueRock Talent Group
Location: Remote (USA)
Experience building scalable APIs with Spring Boot and React/TypeScript.
Send resumes to: careers@bluerocktalentgroup.com"""
]


def scrape_url_text(url: str, max_chars: int = 6000) -> str:
    """Fetches a webpage and extracts clean, readable text using BeautifulSoup."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        )
    }
    response = requests.get(url, headers=headers, timeout=12)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
        tag.decompose()

    lines = [line.strip() for line in soup.get_text(separator="\n").splitlines()]
    clean_text = "\n".join(line for line in lines if line)
    return clean_text[:max_chars]