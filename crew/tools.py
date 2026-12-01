"""
Custom tools for market research data collection and analysis.

Provides:
- web_search_tool: Search the web via SerperDev or Tavily APIs.
- scrape_webpage_tool: Scrape raw text from a web page URL.
- calculate_financial_metrics: Load CSV data and return Pandas summary statistics.
"""

import os
import json
import requests
import pandas as pd
from bs4 import BeautifulSoup
from crewai.tools import tool
from dotenv import load_dotenv

load_dotenv()


@tool
def web_search_tool(query: str) -> str:
    """
    Searches the web for the given query using SerperDev or Tavily API.
    Returns a JSON string with the top search results including titles,
    links, and snippets.
    """
    # Try SerperDev first
    serper_key = os.getenv("SERPER_API_KEY")
    if serper_key:
        return _search_serper(query, serper_key)

    # Fall back to Tavily
    tavily_key = os.getenv("TAVILY_API_KEY")
    if tavily_key:
        return _search_tavily(query, tavily_key)

    return json.dumps({
        "error": "No search API key configured. Set SERPER_API_KEY or TAVILY_API_KEY in .env"
    })


def _search_serper(query: str, api_key: str) -> str:
    """Execute a search using the SerperDev API."""
    url = "https://google.serper.dev/search"
    headers = {"X-API-KEY": api_key, "Content-Type": "application/json"}
    payload = {"q": query, "num": 10}

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        response.raise_for_status()
        data = response.json()

        results = []
        for item in data.get("organic", []):
            results.append({
                "title": item.get("title", ""),
                "link": item.get("link", ""),
                "snippet": item.get("snippet", ""),
            })
        return json.dumps(results, indent=2)
    except requests.RequestException as e:
        return json.dumps({"error": f"SerperDev search failed: {str(e)}"})


def _search_tavily(query: str, api_key: str) -> str:
    """Execute a search using the Tavily API."""
    url = "https://api.tavily.com/search"
    payload = {
        "api_key": api_key,
        "query": query,
        "search_depth": "advanced",
        "max_results": 10,
    }

    try:
        response = requests.post(url, json=payload, timeout=15)
        response.raise_for_status()
        data = response.json()

        results = []
        for item in data.get("results", []):
            results.append({
                "title": item.get("title", ""),
                "link": item.get("url", ""),
                "snippet": item.get("content", "")[:300],
            })
        return json.dumps(results, indent=2)
    except requests.RequestException as e:
        return json.dumps({"error": f"Tavily search failed: {str(e)}"})


@tool
def scrape_webpage_tool(url: str) -> str:
    """
    Scrapes raw text content from a web page URL.
    Returns the cleaned text content of the page, limited to the first
    5000 characters to stay within token limits.
    """
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove script and style elements
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)

        # Collapse multiple blank lines
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        clean_text = "\n".join(lines)

        return clean_text[:5000]
    except requests.RequestException as e:
        return f"Error scraping {url}: {str(e)}"


@tool
def calculate_financial_metrics(csv_path: str) -> str:
    """
    Loads corporate metrics from a CSV file and returns summary statistics
    as a formatted Markdown table. Computes mean, min, max, standard
    deviation, and other descriptive statistics for all numeric columns.
    """
    try:
        df = pd.read_csv(csv_path)
        summary = df.describe().to_markdown()
        return f"## Financial Metrics Summary\n\n{summary}"
    except FileNotFoundError:
        return f"Error: File not found at '{csv_path}'"
    except pd.errors.EmptyDataError:
        return f"Error: The file at '{csv_path}' is empty"
    except Exception as e:
        return f"Error processing CSV: {str(e)}"
