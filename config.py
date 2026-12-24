"""Configuration for the Fundz AI SDR agent."""

import os

from dotenv import load_dotenv

load_dotenv()

# Fundz
FUNDZWATCH_API_KEY = os.environ.get("FUNDZWATCH_API_KEY")
if not FUNDZWATCH_API_KEY:
    raise ValueError("Set FUNDZWATCH_API_KEY in .env (comes with paid Fundz plans: https://app.fundz.net/pricing)")

# LLM
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
if not ANTHROPIC_API_KEY:
    raise ValueError("Set ANTHROPIC_API_KEY in .env")

# Agent defaults
DEFAULT_MIN_SCORE = 50
DEFAULT_MAX_LEADS = 10
WATCHLIST_THRESHOLD_SCORE = 70  # Auto-add to watchlist above this score
