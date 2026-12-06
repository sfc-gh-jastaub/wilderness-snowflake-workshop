"""Click through the static sample like a visitor, at the URL paths GitHub Pages will use.
Copied from the staub-asset-hub-add-new-project skill; fill in `steps()` for this app.

    uv run --with playwright python scripts/click_through.py --site-root docs --repo my-repo [--images docs/images] [--dark]
    uv run --with playwright python scripts/click_through.py --site-root . --repo staub-apj-assets --path my-demo/try

--site-root  the folder GitHub Pages publishes (docs/ for an own repo; the repo root for the hub)
--repo       the repository name, i.e. the first path segment on github.io
--path       the sample under the site root (default: try)
--password   the sample password, if it was built with SAMPLE_PASSWORD
--images     also save the guide's screenshots (JPEG, 1440x900 at 1.5x) to this folder

Fails on any page error, console error, 4xx/5xx response or "[sample] not recorded" warning: each one is
something a visitor would hit. Desktop only (1440x900, or 1280x900 with --narrow), light or --dark.
"""

import argparse
import functools
import http.server
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("--site-root", required=True)
ap.add_argument("--repo", required=True)
ap.add_argument("--path", default="try")
ap.add_argument("--password")
ap.add_argument("--images")
ap.add_argument("--dark", action="store_true")
ap.add_argument("--narrow", action="store_true")
ap.add_argument("--port", type=int, default=8765)
args = ap.parse_args()

THEME = "dark" if args.dark else "light"
SHOTS = Path(tempfile.gettempdir()) / f"{args.repo}-shots-{THEME}"
SHOTS.mkdir(parents=True, exist_ok=True)
t0 = time.time()


def shot(page: Page, name: str, guide: str | None = None):
    """Save a review shot; with --images also the guide image `guide`.jpg."""
    page.wait_for_timeout(800)
    page.screenshot(path=str(SHOTS / f"{name}.png"))
    note = ""
    if args.images and guide:
        out = Path(args.images)
        out.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(out / f"{guide}{'-dark' if args.dark else ''}.jpg"), type="jpeg", quality=80)
        note = f"  -> {out}/{guide}.jpg"
    print(f"{name:<24} +{time.time() - t0:5.1f}s{note}")


def steps(page: Page, base: str):
    """The planner story, on the one recorded GET /api/plan: overview, NSW filter, the most-short store,
    one sleigh route, then Refresh and the command palette's Refresh data (both replay the recording)."""

    def to_map():
        """Scroll the map card to just under the sticky header, and park the mouse off the map so no
        tooltip is open in the shot."""
        page.evaluate("window.scrollTo(0, 0)")
        box = page.get_by_text("Stores by action").bounding_box()
        page.evaluate(f"window.scrollTo(0, {box['y'] - 90})")
        page.mouse.move(8, 8)

    page.goto(base + "/")
    page.get_by_text("Static sample").first.wait_for(timeout=20000)
    page.get_by_text("5,141").first.wait_for(timeout=20000)  # the tiles' count-up has finished
    page.get_by_text("Recorded 6 Dec 2026").wait_for(timeout=5000)
    page.wait_for_timeout(1200)  # bubbles and sleigh routes animate in
    shot(page, "01-overview", "01-overview")

    page.locator("button[aria-pressed]", has_text="NSW").click()
    page.get_by_text("20 stores · hover").wait_for(timeout=5000)
    to_map()
    page.locator("ul.divide-y button", has_text="Parramatta").first.hover()  # its bubble rings and shows its numbers
    shot(page, "02-state-nsw", "02-state")

    page.locator("ul.divide-y button", has_text="Parramatta").first.click()
    page.get_by_text("Arriving by sleigh").wait_for(timeout=5000)
    page.get_by_text("Still to reorder after transfers").wait_for(timeout=5000)
    to_map()
    shot(page, "03-store-parramatta", "03-store")

    page.locator("button[aria-pressed]", has_text="All").click()
    page.get_by_role("button", name="Close store detail").click()
    route = page.locator("ul.grid button", has_text="Osborne Park").filter(has_text="Alexandria").first
    route.scroll_into_view_if_needed()
    route.click()
    to_map()  # the map, with the lit WA -> NSW arc across the country
    page.wait_for_timeout(600)
    shot(page, "04-route", "04-route")

    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")  # the plan, with the lit route's row
    page.mouse.move(8, 8)
    shot(page, "05-plan", "05-plan")

    page.evaluate("window.scrollTo(0, 0)")
    page.get_by_role("button", name="Refresh", exact=True).click()  # refetch replays the recording
    page.get_by_text("5,141").first.wait_for(timeout=10000)
    page.keyboard.press("Meta+k")
    page.get_by_text("Refresh data").click()
    page.get_by_text("5,141").first.wait_for(timeout=10000)
    page.get_by_role("button", name="Start over").click()  # the ribbon's reset reloads the sample
    page.get_by_text("5,141").first.wait_for(timeout=20000)
    shot(page, "05-start-over")


# Serve <tmp>/<repo>/ -> site root, so every URL matches github.io/<repo>/...
serve_root = Path(tempfile.mkdtemp())
(serve_root / args.repo).symlink_to(Path(args.site_root).resolve(), target_is_directory=True)
class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):  # keep the output to the flow and its problems
        pass


handler = functools.partial(QuietHandler, directory=str(serve_root))
server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{args.port}/{args.repo}/{args.path.strip('/')}"

problems = []
try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        width = 1280 if args.narrow else 1440
        ctx = browser.new_context(viewport={"width": width, "height": 900}, color_scheme=THEME, device_scale_factor=1.5 if args.images else 1)
        ctx.add_init_script(f"try {{ localStorage.setItem('theme', '{THEME}') }} catch (e) {{}}")
        page = ctx.new_page()
        page.on("pageerror", lambda e: problems.append(f"pageerror: {e}"))
        page.on("console", lambda m: problems.append(f"console {m.type}: {m.text}") if m.type == "error" or "[sample] not recorded" in m.text else None)
        page.on("response", lambda r: problems.append(f"{r.status} {r.url}") if r.status >= 400 else None)

        page.goto(base + "/")
        page.evaluate("Object.keys(localStorage).filter(k => k.startsWith('sample:')).forEach(k => localStorage.removeItem(k))")
        if args.password:
            page.reload()
            page.get_by_label("Password").fill(args.password)
            page.get_by_role("button", name="Open the demo").click()
        steps(page, base)

        # A deep link loads on its own (GitHub Pages serves each route's index.html; trailingSlash: true).
        page.goto(base + "/")
        browser.close()
finally:
    server.shutdown()
    shutil.rmtree(serve_root, ignore_errors=True)

print(f"flow took {time.time() - t0:.1f}s; review shots in {SHOTS}")
if problems:
    print("PROBLEMS:\n  " + "\n  ".join(sorted(set(problems))))
    sys.exit(1)
print("no page errors, console errors, failed requests or unrecorded calls")
