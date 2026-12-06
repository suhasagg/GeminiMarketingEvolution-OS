"""Native ADK-to-A2A factory, loopback only; external authenticated gateway required."""
import os
from .adk_agent import create_agent
def create_app():
    from google.adk.a2a.utils.agent_to_a2a import to_a2a
    port=int(os.environ.get("GME_A2A_PORT","8090"))
    if not 1024<=port<=65535:raise ValueError("invalid port")
    return to_a2a(create_agent(),host="127.0.0.1",port=port)
