"""
Crew orchestration for the Multi-Agent Market Research system.

Configures and runs a hierarchical CrewAI crew with a manager LLM
that delegates tasks dynamically to specialized agents.
"""

import os
from crewai import Crew, Process
from crew.agents import (
    create_researcher_agent,
    create_analyst_agent,
    create_writer_agent,
)
from crew.tasks import (
    create_research_task,
    create_analysis_task,
    create_writing_task,
)


def build_crew(query: str) -> Crew:
    """
    Build and configure the hierarchical market research crew.

    Args:
        query: The market research query to investigate.

    Returns:
        A configured Crew ready to be kicked off.
    """
    # Create specialized agents
    researcher = create_researcher_agent()
    analyst = create_analyst_agent()
    writer = create_writer_agent()

    # Create tasks for each agent
    research_task = create_research_task(researcher, query)
    analysis_task = create_analysis_task(analyst, query)
    writing_task = create_writing_task(writer, query)

    # Determine manager LLM from environment
    manager_llm = os.getenv("MANAGER_LLM", "gpt-4")

    # Build hierarchical crew
    crew = Crew(
        agents=[researcher, analyst, writer],
        tasks=[research_task, analysis_task, writing_task],
        process=Process.hierarchical,
        manager_llm=manager_llm,
        verbose=True,
    )

    return crew


def run_crew(query: str) -> str:
    """
    Build and execute the market research crew.

    Args:
        query: The market research query to investigate.

    Returns:
        The final report output as a string.
    """
    crew = build_crew(query)
    result = crew.kickoff()
    return str(result)
