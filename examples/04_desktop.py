"""04 — Desktop: open a browser in a Linux GUI sandbox and take a screenshot.

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/04_desktop.py
"""

import time

from tenelis import Sandbox

with Sandbox.create("agent-desktop-4g") as sandbox:
    sandbox.desktop.launch("https://example.com")  # or an app: launch("chromium")
    time.sleep(5)  # give the browser a moment to render

    screenshot = sandbox.desktop.screenshot()  # PNG bytes
    with open("screenshot.png", "wb") as f:
        f.write(screenshot)
    print(f"saved screenshot.png ({len(screenshot)} bytes)")

    # Drive the GUI like a user would.
    sandbox.desktop.click(640, 400)
    sandbox.desktop.type("hello")
    sandbox.desktop.key("Return")

    # A signed live-view link you can open in your own browser.
    print("watch live:", sandbox.desktop.stream_url(expires_in_minutes=15))
