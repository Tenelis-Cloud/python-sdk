"""12 — Managed Search (Brave + Exa Neural Search) & Managed MCP Tools.

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/12_managed_search_brave_and_exa.py
"""

import json

from tenelis import Tenelis, TenelisError


def main() -> None:
    client = Tenelis()

    # 1. List available managed MCP tools
    tools_resp = client.mcp.tools("tools/list")
    tool_names = [t["name"] for t in tools_resp.get("result", {}).get("tools", [])]
    print("Managed MCP tools:", tool_names)

    # 2. Managed Brave Search (uses the Brave key set in the console under Integrations, or the platform's)
    try:
        brave = client.search.brave("Firecracker microVM isolation", count=3)
        results = brave.get("results") or brave.get("web", {}).get("results") or []
        print(f"Brave Search returned {len(results)} results:")
        for r in results[:3]:
            print("  -", r.get("title"), "|", r.get("url"))

        # Same search via Managed MCP tools/call
        mcp_call = client.mcp.tools("tools/call", {"name": "tenelis_web_search", "arguments": {"q": "Tenelis Firecracker", "count": 2}})
        print("MCP tenelis_web_search isError:", mcp_call.get("result", {}).get("isError"))
    except TenelisError as err:
        print(f"Brave Search skipped ({err.status}): add a Brave key in the console (Integrations)")

    # 3. Managed Exa Neural Search (uses the Exa key set in the console under Integrations, or the platform's)
    try:
        exa = client.search.exa("Firecracker microVM AI agent sandboxes", num_results=3)
        print("Exa Search response:", json.dumps(exa)[:240])
    except TenelisError as err:
        print(f"Exa Search skipped ({err.status}): add an Exa key in the console (Integrations)")


if __name__ == "__main__":
    main()
