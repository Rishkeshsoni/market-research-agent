"""
Task definitions for the Multi-Agent Market Research system.

Defines the research, analysis, and writing tasks that are delegated
to agents by the hierarchical manager.
"""

from crewai import Task, Agent


def create_research_task(agent: Agent, query: str) -> Task:
    """
    Create a research task for the Lead Researcher agent.

    Args:
        agent: The researcher agent to assign this task to.
        query: The market research query to investigate.
    """
    return Task(
        description=(
            f"Conduct comprehensive market research on: '{query}'.\n\n"
            "Your objectives:\n"
            "1. Search for recent financial data, market reports, and "
            "analyst opinions related to this query.\n"
            "2. Scrape relevant web pages to gather detailed metrics "
            "including revenue, earnings, market cap, and growth rates.\n"
            "3. Identify at least 5-8 key data points and trends.\n"
            "4. Compile your findings into a structured summary with "
            "source citations.\n\n"
            "Focus on reputable financial sources and recent data."
        ),
        expected_output=(
            "A structured research summary containing:\n"
            "- Key market metrics and financial data points\n"
            "- Notable trends and market movements\n"
            "- Source citations for all data\n"
            "- Raw data suitable for further analysis"
        ),
        agent=agent,
    )


def create_analysis_task(agent: Agent, query: str) -> Task:
    """
    Create a data analysis task for the Analyst agent.

    Args:
        agent: The analyst agent to assign this task to.
        query: The original research query for context.
    """
    return Task(
        description=(
            f"Analyze the financial data gathered from the research on: '{query}'.\n\n"
            "Your objectives:\n"
            "1. Use the financial metrics calculator tool to process "
            "the sample dataset at 'data/sample_metrics.csv'.\n"
            "2. Compute summary statistics (mean, min, max, std dev) "
            "for all numeric financial columns.\n"
            "3. Identify outliers, trends, and notable patterns in the data.\n"
            "4. Cross-reference the statistical findings with the "
            "research data provided by the researcher.\n"
            "5. Present all findings in clean Markdown tables.\n\n"
            "Ensure all calculations are accurate and verifiable."
        ),
        expected_output=(
            "A detailed analytical report containing:\n"
            "- Markdown tables with summary statistics\n"
            "- Trend analysis and key observations\n"
            "- Identified outliers with explanations\n"
            "- Comparative metrics across companies"
        ),
        agent=agent,
    )


def create_writing_task(agent: Agent, query: str) -> Task:
    """
    Create a report writing task for the Writer agent.

    Args:
        agent: The writer agent to assign this task to.
        query: The original research query for context.
    """
    return Task(
        description=(
            f"Write a professional market research report on: '{query}'.\n\n"
            "Your objectives:\n"
            "1. Write an executive summary capturing the key findings.\n"
            "2. Create a 'Market Overview' section with industry context.\n"
            "3. Write a 'Financial Analysis' section incorporating the "
            "statistical tables and metrics from the analyst.\n"
            "4. Write a 'Key Trends & Insights' section highlighting "
            "notable patterns.\n"
            "5. Write a 'Conclusions & Outlook' section with forward-"
            "looking commentary.\n\n"
            "The report should be professional, well-structured, and "
            "suitable for enterprise stakeholders. Use Markdown formatting."
        ),
        expected_output=(
            "A complete, professional market research report in Markdown "
            "format with the following sections:\n"
            "1. Executive Summary\n"
            "2. Market Overview\n"
            "3. Financial Analysis (with data tables)\n"
            "4. Key Trends & Insights\n"
            "5. Conclusions & Outlook\n\n"
            "The report should be at least 800 words and include all "
            "relevant metrics and analysis."
        ),
        agent=agent,
    )
