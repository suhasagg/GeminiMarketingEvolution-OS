"""Read-only ADK agent factory; operator must configure Gemini model and authorized runtime."""
import os
from .core import plan
from .registry import Registry
def current_plan()->dict:
    """Read current synthetic campaign plan. Never activate campaigns."""
    return plan(Registry(os.environ.get("GME_DB","gme.db")).active())
def create_agent():
    from google.adk.agents import Agent
    return Agent(name="marketing_evidence_agent",model=os.environ["GME_GEMINI_MODEL"],description="Synthetic marketing research assistant",instruction="Use the read-only plan tool. Explain synthetic assumptions and never claim actual advertising lift or activation.",tools=[current_plan])
