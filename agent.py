#!/usr/bin/env python3
"""FundzWatch AI SDR Agent -- finds, scores, and drafts outreach for high-intent companies.

Usage:
    python agent.py
    python agent.py "Find healthtech companies that just raised Series B"
"""

import sys

from crewai import Agent, Crew, Task
from fundzwatch import FundzWatch
from fundzwatch.tools.crewai import get_fundzwatch_tools

import config
from outreach import draft_outreach_email, format_lead_summary


def run_standalone(query: str = None):
    """Run the agent in standalone mode (no CrewAI, direct API calls).

    This is the simplest way to use the agent -- no LLM needed beyond
    what FundzWatch already provides via its AI scoring engine.
    """
    fw = FundzWatch(api_key=config.FUNDZWATCH_API_KEY)

    print("\nFundzWatch AI SDR Agent")
    print("=" * 50)

    # Step 1: Get scored leads
    print("\nFetching AI-scored leads for your ICP...")
    data = fw.get_leads(
        min_score=config.DEFAULT_MIN_SCORE,
        max_results=config.DEFAULT_MAX_LEADS,
    )

    leads = data.get("signals", [])
    if not leads:
        print("No leads found. Your ICP may need adjustment at fundzwatch.ai/dashboard")
        return

    print(f"\nFound {data['signals_found']} scored leads (showing top {len(leads)}):\n")

    # Step 2: Display leads and draft outreach
    watchlist_adds = []
    for i, lead in enumerate(leads, 1):
        print(f"\n{i}. {format_lead_summary(lead)}")

        # Draft outreach for high-scoring leads
        if lead.get("score", 0) >= 60:
            email = draft_outreach_email(lead)
            print(f"  Draft Email:\n  {'  '.join(email.splitlines(True))}\n")

        # Auto-watchlist high-intent companies
        if lead.get("score", 0) >= config.WATCHLIST_THRESHOLD_SCORE and lead.get("domain"):
            watchlist_adds.append(lead["domain"])

    # Step 3: Add high-priority to watchlist
    if watchlist_adds:
        print(f"\nAdding {len(watchlist_adds)} high-priority companies to watchlist...")
        try:
            result = fw.add_to_watchlist(watchlist_adds)
            print(f"Added {result['added']} companies. Total tracked: {result['total_tracked']}")
        except Exception as e:
            print(f"Watchlist update failed: {e}")

    # Step 4: Market context
    print("\nMarket Context:")
    try:
        pulse = fw.get_market_pulse()
        p = pulse["pulse"]
        print(f"  This week: {p['funding']['count_7d']} funding rounds "
              f"(${p['funding']['total_raised_7d'] / 1_000_000:.0f}M), "
              f"{p['acquisitions']['count_7d']} acquisitions, "
              f"{p['executive_moves']['count_7d']} exec moves")
    except Exception as e:
        print(f"  Could not fetch market data: {e}")

    fw.close()
    print("\nDone.")


def run_crew(query: str):
    """Run the full CrewAI agent for complex queries."""
    fw = FundzWatch(api_key=config.FUNDZWATCH_API_KEY)
    tools = get_fundzwatch_tools(fw)

    researcher = Agent(
        role="Sales Intelligence Analyst",
        goal="Find the highest-intent companies that match our ICP and are most likely to buy right now",
        backstory=(
            "You are an elite sales intelligence analyst with access to real-time business events "
            "via FundzWatch. You analyze funding rounds, acquisitions, executive moves, and other "
            "signals to identify companies in active buying cycles. You score leads based on buyer "
            "intent and recommend specific outreach strategies based on the events driving their score."
        ),
        tools=tools,
        verbose=True,
    )

    outreach_writer = Agent(
        role="Sales Outreach Specialist",
        goal="Draft personalized, event-aware outreach emails that get responses",
        backstory=(
            "You write concise, personalized outreach emails that reference specific business events "
            "and pain points. You never send generic templates. Every email ties back to a real event "
            "or signal that makes the outreach timely and relevant."
        ),
        verbose=True,
    )

    research_task = Task(
        description=(
            f"Research and find the best sales leads based on this request: {query}\n\n"
            "Use the FundzWatch tools to:\n"
            "1. Get AI-scored leads (start with min_score=50)\n"
            "2. Check recent events for context\n"
            "3. Look at market pulse for trends\n"
            "4. Add any high-scoring companies (70+) to the watchlist\n\n"
            "Return a detailed analysis of each lead with their score, buying stage, "
            "recent events, and why they are a good prospect right now."
        ),
        expected_output="A ranked list of qualified leads with scores, events, and analysis.",
        agent=researcher,
    )

    outreach_task = Task(
        description=(
            "For each lead identified by the researcher, draft a personalized outreach email that:\n"
            "1. References a specific recent event (funding, hire, acquisition, etc.)\n"
            "2. Connects the event to a likely pain point\n"
            "3. Positions our solution as timely and relevant\n"
            "4. Keeps it under 150 words\n"
            "5. Has a clear, specific call to action\n\n"
            "Do NOT use generic templates. Each email must be unique to the company and event."
        ),
        expected_output="Personalized outreach emails for each qualified lead.",
        agent=outreach_writer,
        context=[research_task],
    )

    crew = Crew(
        agents=[researcher, outreach_writer],
        tasks=[research_task, outreach_task],
        verbose=True,
    )

    result = crew.kickoff()
    print("\n" + "=" * 50)
    print("RESULTS")
    print("=" * 50)
    print(result)

    fw.close()


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else None

    if query:
        # Complex query -> use CrewAI agents
        run_crew(query)
    else:
        # No query -> simple standalone mode
        run_standalone()
