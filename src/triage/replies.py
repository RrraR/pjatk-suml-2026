"""Template-based draft replies by ticket category."""

TEMPLATES: dict[str, str] = {
    "billing": (
        "Thank you for reaching out regarding your billing inquiry. "
        "We have routed your request to our billing team and will review your account shortly."
    ),
    "technical": (
        "Thank you for reporting this technical issue. "
        "Our engineering support team is investigating and will follow up with next steps."
    ),
    "account": (
        "Thank you for contacting us about your account. "
        "A specialist will verify your details and assist you as soon as possible."
    ),
    "general": (
        "Thank you for contacting support. "
        "We have received your message and a team member will respond shortly."
    ),
}


def draft_reply(category: str) -> str:
    """Return a safe template reply for the predicted category."""
    return TEMPLATES.get(category.lower(), TEMPLATES["general"])
