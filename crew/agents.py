"""
Agent definitions for the Multi-Agent Market Research system.

Three specialized agents managed under a hierarchical CrewAI process:
- Lead Researcher Agent (Market Research Specialist)
- Data Analyst Agent (Financial Data Analyst)
- Content Writer Agent (Technical Reports Writer)
"""

from crewai import Agent
from crew.tools import web_search_tool, scrape_webpage_tool, calculate_financial_metrics


def create_researcher_agent() -> Agent:
    """Create the Lead Researcher Agent."""
    return Agent(
        role="Market Research Specialist",
        goal=(
            "Query search networks, locate financial data sources, "
            "and scrape company metrics for the requested market sector. "
            "Gather comprehensive data from multiple sources to build "
            "a thorough market overview."
        ),
        backstory=(
            "You are an experienced market research specialist with deep "
            "expertise in financial data sourcing. You know how to find "
            "reliable financial metrics, quarterly reports, and market "
            "analysis from reputable sources across the web. You excel at "
            "identifying key data points that drive investment decisions."
        ),
        tools=[web_search_tool, scrape_webpage_tool],
        verbose=True,
        allow_delegation=False,
    )


def create_analyst_agent() -> Agent:
    """Create the Data Analyst Agent."""
    return Agent(
        role="Financial Data Analyst",
        goal=(
            "Parse data matrices using Pandas, compute averages, "
            "standard deviations, and other statistical summaries. "
            "Verify numeric consistency across all gathered metrics "
            "and identify key trends and outliers."
        ),
        backstory=(
            "You are a quantitative financial analyst who specializes in "
            "parsing large datasets and extracting meaningful statistical "
            "insights. You are meticulous about data accuracy and always "
            "cross-check calculations. You present findings in clean, "
            "structured tabular formats that are easy to interpret."
        ),
        tools=[calculate_financial_metrics],
        verbose=True,
        allow_delegation=False,
    )


def create_writer_agent() -> Agent:
    """Create the Content Writer Agent."""
    return Agent(
        role="Technical Reports Writer",
        goal=(
            "Synthesize research findings and analytical insights into "
            "a well-structured, professional market report. Write clear "
            "executive summaries, detailed analysis sections, and "
            "actionable conclusions."
        ),
        backstory=(
            "You are a seasoned technical writer who specializes in "
            "financial and market reports for enterprise audiences. "
            "You transform raw data and analysis into compelling, "
            "readable narratives. Your reports are known for their "
            "clarity, logical structure, and professional tone."
        ),
        tools=[],
        verbose=True,
        allow_delegation=False,
    )
