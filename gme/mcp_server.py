"""Trusted local read-only MCP tools."""
import os
from mcp.server.fastmcp import FastMCP
from .registry import Registry
from .evidence import Evidence
from .core import plan
mcp=FastMCP("GeminiMarketingEvolution")
def registry():return Registry(os.environ.get("GME_DB","gme.db"))
@mcp.tool()
def campaign_plan()->dict:
    """Return current synthetic policy plan; no activation."""
    return plan(registry().active())
@mcp.tool()
def experiment_evidence(root:str,question:str)->list[dict]:
    """Search bounded local synthetic experiment evidence."""
    return Evidence(registry()).retrieve(root,question)
@mcp.tool()
def measurement_summary()->dict:
    """Evaluate the current policy on a fixed synthetic dataset."""
    from .adk_agent import measurement
    return measurement()
@mcp.tool()
def study_history()->list[dict]:
    """List recent synthetic studies, not live data."""
    return registry().history()[:20]
@mcp.tool()
def geo_example()->dict:
    """Return synthetic paired geo experiment analysis."""
    from .causal import analyze,synthetic_pairs
    return {"synthetic":True,**analyze(synthetic_pairs(),permutations=200)}
if __name__=="__main__":mcp.run(transport="stdio")
