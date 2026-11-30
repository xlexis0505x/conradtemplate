import functools
import http.server
import socketserver
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest


@pytest.mark.health
def test_prepaint_dismiss_under_throttling(page, base_url):
    """Cover screen must dismiss within 6s even on a throttled connection (1.6 Mbps, 150ms RTT)."""
    cdp = page.context.new_cdp_session(page)
    cdp.send("Network.enable")
    cdp.send(
        "Network.emulateNetworkConditions",
        {
            "offline": False,
            "latency": 150,
            "downloadThroughput": int(1.6 * 1024 * 1024 / 8),
            "uploadThroughput": int(750 * 1024 / 8),
        },
    )

    t0 = time.monotonic()
    page.goto(f"{base_url}/", wait_until="commit")
    page.wait_for_selector("#conrad-prepaint-hero", state="hidden", timeout=6000)
    elapsed = time.monotonic() - t0
    assert elapsed < 6.0, f"Prepaint hero took {elapsed:.2f}s to dismiss"


@pytest.mark.health
def test_built_site_payload_and_image_decode(browser, tmp_path):
    """Built _site artifact keeps home transfer under 5 MB and decodes all WebP-reencoded images."""
    repo_root = Path(__file__).resolve().parent.parent
    out_dir = tmp_path / "_site"

    res = subprocess.run(
        [
            sys.executable,
            str(repo_root / "scripts" / "build_site.py"),
            "--src",
            str(repo_root / "conrad.prototype"),
            "--out",
            str(out_dir),
            "--base",
            "/",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Built" in res.stdout

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out_dir))
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            pg = ctx.new_page()
            total_bytes = 0

            def on_finished(req):
                nonlocal total_bytes
                try:
                    total_bytes += req.sizes().get("responseBodySize", 0)
                except Exception:
                    pass

            pg.on("requestfinished", on_finished)
            pg.goto(f"http://127.0.0.1:{port}/", wait_until="networkidle", timeout=30000)
            pg.wait_for_timeout(1000)

            assert total_bytes < 5 * 1024 * 1024, (
                f"Home initial transfer {total_bytes / 1e6:.2f} MB exceeds 5 MB budget"
            )

            broken_imgs = pg.evaluate(
                """() => [...document.querySelectorAll('img')]
                    .filter(img => img.getAttribute('src') && !img.getAttribute('src').startsWith('data:'))
                    .filter(img => !img.complete || img.naturalWidth === 0)
                    .map(img => img.getAttribute('src'))"""
            )
            assert not broken_imgs, f"Broken or undecodable images found: {broken_imgs}"
            ctx.close()
        finally:
            httpd.shutdown()
