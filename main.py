from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
from bs4 import BeautifulSoup

app = FastAPI(title="Wikipedia Outline API")

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/outline")
def get_country_outline(country: str = Query(..., description="Name of the country")):
    """
    Fetch the Wikipedia page for a country, extract headings, and return as Markdown outline.
    """
    # Build the Wikipedia URL
    url = f"https://en.wikipedia.org/wiki/{country.replace(' ', '_')}"
    response = requests.get(url)

    if response.status_code != 200:
        raise HTTPException(status_code=404, detail="Country not found on Wikipedia")

    # Parse HTML content
    soup = BeautifulSoup(response.text, "html.parser")

    # Extract headings (H1–H6)
    headings = soup.find_all([f"h{i}" for i in range(1, 7)])

    if not headings:
        raise HTTPException(status_code=404, detail="No headings found on Wikipedia page")

    # Build Markdown outline
    markdown_outline = "## Contents\n\n"
    for heading in headings:
        level = int(heading.name[1])
        text = heading.get_text(strip=True)
        markdown_outline += "#" * level + f" {text}\n\n"

    return {"country": country, "outline": markdown_outline.strip()}
