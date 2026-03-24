"""Email drafting with event-aware personalization."""


def draft_outreach_email(lead: dict, your_company: str = "our company") -> str:
    """Draft a personalized outreach email based on scored lead data.

    Args:
        lead: A scored lead dict from FundzWatch API.
        your_company: Your company name for the email signature context.

    Returns:
        A formatted email draft string.
    """
    name = lead.get("company_name", "there")
    score = lead.get("score", 0)
    stage = lead.get("buying_stage", "Unknown")
    pain = lead.get("pain_point", "")
    angle = lead.get("outreach_angle", "")
    action = lead.get("recommended_action", "")
    events = lead.get("events", [])
    insights = lead.get("key_insights", [])

    # Pick the most recent event for personalization
    recent_event = events[0] if events else None
    event_hook = ""
    if recent_event:
        event_type = recent_event.get("type", "event")
        title = recent_event.get("title", "")
        if event_type == "funding":
            event_hook = f"Congratulations on the recent funding round ({title}). "
        elif event_type == "hiring":
            event_hook = f"I noticed the recent executive move at {name} ({title}). "
        elif event_type == "acquisition":
            event_hook = f"I saw the news about the acquisition ({title}). "
        elif event_type == "contract":
            event_hook = f"Congrats on the recent contract win ({title}). "
        else:
            event_hook = f"I noticed the recent activity at {name}. "

    subject = f"Quick thought for {name}"
    if pain:
        subject = f"Re: {pain[:50]}" if len(pain) > 10 else subject

    body_lines = [
        f"Subject: {subject}",
        "",
        f"Hi {name} team,",
        "",
        event_hook + (angle if angle else ""),
        "",
    ]

    if insights:
        body_lines.append("A few things stood out to me:")
        for insight in insights[:3]:
            body_lines.append(f"  - {insight}")
        body_lines.append("")

    if action:
        body_lines.append(f"Suggested next step: {action}")
        body_lines.append("")

    body_lines.extend([
        "Would love to share how we might help. Open to a quick chat this week?",
        "",
        "Best,",
        f"[Your Name] | {your_company}",
    ])

    return "\n".join(body_lines)


def format_lead_summary(lead: dict) -> str:
    """Format a single lead as a readable summary."""
    events = lead.get("events", [])
    recent = events[0]["title"] if events else "No recent events"

    return (
        f"**{lead['company_name']}** (Score: {lead.get('score', 0)}/100)\n"
        f"  Stage: {lead.get('buying_stage', 'N/A')} | Priority: {lead.get('priority', 'N/A')}\n"
        f"  Recent Event: {recent}\n"
        f"  Pain Point: {lead.get('pain_point', 'N/A')}\n"
        f"  Outreach: {lead.get('outreach_angle', 'N/A')}\n"
    )
