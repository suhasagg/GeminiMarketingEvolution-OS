"""Static, escaped local dashboard. No external scripts or customer identifiers."""
import html,argparse
from pathlib import Path
from .registry import Registry
from .temporal import simulate
def render(reg):
    p=reg.active();result=simulate(p,weeks=8)
    rows=[]
    for e in reg.history()[:30]:
        r=reg.get(e["id"])["report"]
        rows.append("<tr><td>"+html.escape(e["id"])+"</td><td>"+html.escape(e["status"])+"</td><td>"+f'{r["mean_delta"]:.2f}'+"</td></tr>")
    max_value=max(x["incremental_revenue"] for x in result["timeline"])
    bars=[]
    for x in result["timeline"]:
        width=100*x["incremental_revenue"]/max_value
        bars.append(f'<p>Week {x["week"]}: {x["incremental_revenue"]:.0f} synthetic units</p><div class="bar" style="width:{width:.2f}%"></div>')
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>GeminiMarketingEvolution OS</title><style>body{font-family:system-ui;max-width:1000px;margin:32px auto;padding:16px;color:#0f172a;background:#f1f5f9}section{background:white;padding:20px;border-radius:12px;margin:16px 0}.bar{height:10px;background:#2563eb;border-radius:5px}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:9px;border-bottom:1px solid #cbd5e1;overflow-wrap:anywhere}</style>
<h1>GeminiMarketingEvolution OS</h1><p>Synthetic research evidence; no measured real-world advertising lift.</p><section><h2>Temporal campaign twin</h2>"""+f'<p>Incremental ROAS: {result["iroas"]:.3f} (synthetic)</p>'+''.join(bars)+"""</section><section><h2>Study evidence</h2><table><thead><tr><th>Study</th><th>Status</th><th>Paired net delta</th></tr></thead><tbody>"""+''.join(rows)+"""</tbody></table></section></html>"""
def main():
    p=argparse.ArgumentParser();p.add_argument("--db",default="gme.db");p.add_argument("--out",default="dashboard.html");a=p.parse_args()
    Path(a.out).write_text(render(Registry(a.db)),encoding="utf-8")
if __name__=="__main__":main()
