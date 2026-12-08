"""16 — Language servers, chart data from run_code, R and Java, and a preview URL.

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/16_code_intelligence_charts_and_preview.py
"""

import time
import urllib.request

from tenelis import Sandbox

APP = '''import json


class Invoice:
    def __init__(self, total: float) -> None:
        self.total = total

    def with_tax(self, rate: float) -> float:
        return round(self.total * (1 + rate), 2)


inv = Invoice(100)
inv.wi
json.dump
'''

with Sandbox.create("code-interpreter", metadata={"example": "16"}) as sandbox:
    # 1. Ask a language server about code in the sandbox (zero-based line, character).
    sandbox.fs.write("/workspace/billing/app.py", APP)
    with sandbox.create_lsp_server("python", "/workspace/billing") as lsp:
        print("completions:", lsp.completions("app.py", 12, 6).labels)   # after "inv.wi": ['with_tax(rate)']
        for sym in lsp.document_symbols("app.py"):
            print(f"  {sym.kind:<8} {sym.name} (line {sym.line})")
        print("hover:", lsp.hover("app.py", 7, 9).text)                  # signature of with_tax

    # 2. Charts come back as an image and as data.
    res = sandbox.run_code(
        "import matplotlib.pyplot as plt\n"
        "fig, ax = plt.subplots()\n"
        "ax.plot([2023, 2024, 2025], [1.2, 1.9, 2.7], label='ARR')\n"
        "ax.set_title('Growth'); ax.set_ylabel('Revenue (M USD)')\n"
        "plt.show()"
    )
    chart = res.chart
    print(f"{chart.type} chart '{chart.title}' in {chart.y_unit}:", chart.elements[0].points)
    res.results[0].save("growth.png")

    # 3. Other languages in the same sandbox.
    print("R:", sandbox.run_code("mean(c(4, 8, 15, 16, 23, 42))", language="r").stdout.strip())
    print("Java:", sandbox.run_code('System.out.println(Math.max(3, 7));', language="java").stdout.strip())

    # 4. Serve something and open it through its preview URL.
    sandbox.fs.write("/workspace/site/index.html", "<h1>hello from the sandbox</h1>")
    server = sandbox.run("python3 -m http.server 3000 --directory /workspace/site", background=True)
    time.sleep(1)
    url = sandbox.private_preview_url(3000)   # works whether previews are public or private
    print("preview:", "https://" + sandbox.get_host(3000))
    req = urllib.request.Request(url, headers={"User-Agent": "tenelis-example"})
    print(urllib.request.urlopen(req, timeout=30).read().decode())
    server.kill()
