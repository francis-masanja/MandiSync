#!/usr/bin/env python3
"""Capture live screenshots of MandiSync for the CA3 report.

The demo accounts live in data/users.json with hashed passwords, so the script
mints a signed NextAuth JWT for each role, plants it as the session cookie and
opens the real pages served by `npm run dev`. Nothing is mocked: every screen is
rendered by the running application against the in-memory demo data set.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "ca3" / "assets" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
BASE = os.environ.get("MANDISYNC_BASE", "http://localhost:3000")
CHROME = "/home/norissa/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"

USERS = {
    "farmer": {"sub": "U1", "name": "Farmer Demo", "email": "farmer@example.com", "role": "farmer"},
    "operator": {"sub": "U2", "name": "Operator Demo", "email": "operator@example.com", "role": "operator"},
    "admin": {"sub": "U3", "name": "Admin Demo", "email": "admin@example.com", "role": "admin"},
}


def read_secret() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("NEXTAUTH_SECRET="):
            return line.split("=", 1)[1].strip().strip('"')
    raise RuntimeError("NEXTAUTH_SECRET not found in .env")


def make_token(user: dict, secret: str) -> str:
    payload = json.dumps({"token": {**user, "email": user["email"]}, "secret": secret, "maxAge": 2592000})
    js = (
        "const {encode}=require('next-auth/jwt');"
        f"encode({payload}).then(t=>console.log(t));"
    )
    result = subprocess.run(
        ["node", "-e", js], capture_output=True, text=True, cwd=str(ROOT)
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    return result.stdout.strip()


def clean(page: Page) -> None:
    page.add_style_tag(
        content="""
        nextjs-portal, script[data-nextjs-dev-overlay], [data-nextjs-toast],
        [data-nextjs-dev-tools-button], [data-nextjs-dev-tools] { display: none !important; }
        """
    )
    page.evaluate(
        """() => {
            document.querySelectorAll('nextjs-portal').forEach(e => e.remove());
            document.querySelectorAll('script[data-nextjs-dev-overlay]').forEach(e => e.remove());
            document.querySelectorAll('[data-nextjs-dev-tools-button]').forEach(e => e.remove());
        }"""
    )


def shot(page: Page, name: str, full_page: bool = False) -> None:
    page.wait_for_timeout(400)
    clean(page)
    page.wait_for_timeout(200)
    page.screenshot(path=str(OUT / name), full_page=full_page)
    print(f"wrote {name}")


def context_for(browser, token: str | None, width: int = 1440, height: int = 1000, theme: str = "light"):
    context = browser.new_context(
        viewport={"width": width, "height": height}, device_scale_factor=2
    )
    if token:
        context.add_cookies(
            [
                {
                    "name": "next-auth.session-token",
                    "value": token,
                    "domain": "localhost",
                    "path": "/",
                    "httpOnly": True,
                    "sameSite": "Lax",
                }
            ]
        )
    page = context.new_page()
    page.add_init_script(
        "try{localStorage.setItem('mandisync.theme', %s);"
        "localStorage.setItem('mandisync.verbose.v1','true');}catch(e){}" % json.dumps(theme)
    )
    return context, page


def open_page(page: Page, path: str) -> None:
    page.goto(f"{BASE}{path}", wait_until="networkidle", timeout=90000)
    page.wait_for_timeout(1200)


def main() -> int:
    if not Path(CHROME).exists():
        raise SystemExit(f"Chromium not found at {CHROME}")
    secret = read_secret()
    tokens = {role: make_token(user, secret) for role, user in USERS.items()}

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True, args=["--no-sandbox"])

        # Public pages -------------------------------------------------------
        ctx, page = context_for(browser, None)
        open_page(page, "/login")
        shot(page, "01-login.png")
        open_page(page, "/signup")
        shot(page, "02-signup.png")
        open_page(page, "/")
        shot(page, "03-landing-hero.png")
        shot(page, "04-landing-full.png", full_page=True)
        ctx.close()

        # Mobile landing -----------------------------------------------------
        ctx, page = context_for(browser, None, width=390, height=844)
        open_page(page, "/")
        shot(page, "05-landing-mobile.png")
        ctx.close()

        # Farmer flow --------------------------------------------------------
        ctx, page = context_for(browser, tokens["farmer"])
        open_page(page, "/farmer")
        shot(page, "06-farmer-1-gps.png", full_page=True)
        page.get_by_role("button", name=re.compile("Screen 2: Mandi Quota")).click()
        page.wait_for_timeout(500)
        shot(page, "07-farmer-2-mandi.png", full_page=True)
        page.get_by_role("button", name=re.compile("Screen 3: Slot Booking")).click()
        page.wait_for_timeout(500)
        shot(page, "08-farmer-3-slot.png", full_page=True)

        # Reserve the slot through the real API so the rest of the capture uses
        # this booking (gate verification, weights and ledger).
        with page.expect_response(lambda r: "/api/v1/bookings/create" in r.url) as info:
            page.get_by_role("button", name=re.compile("Confirm & Reserve Slot")).click()
        booking = info.value.json()["booking"]
        print("created booking", booking["id"], booking["rfidTag"])
        page.wait_for_timeout(900)
        shot(page, "09-farmer-4-pass.png", full_page=True)
        page.get_by_role("button", name=re.compile("Screen 5: Scale Receipt")).click()
        page.wait_for_timeout(500)
        shot(page, "10-farmer-5-receipt.png", full_page=True)
        rfid = booking["rfidTag"]
        booking_id = booking["id"]
        qr_token = booking["hmacToken"]

        # Farmer settings / dark theme
        open_page(page, "/settings")
        shot(page, "11-settings-light.png")
        ctx.close()

        ctx, page = context_for(browser, tokens["farmer"], theme="dark")
        open_page(page, "/settings")
        shot(page, "12-settings-dark.png")
        open_page(page, "/farmer")
        shot(page, "13-farmer-dark.png", full_page=True)
        ctx.close()

        # Operator: gate desk -------------------------------------------------
        ctx, page = context_for(browser, tokens["operator"])
        open_page(page, "/gate")
        shot(page, "14-gate-idle.png", full_page=True)
        page.fill('input[aria-label="QR pass token"]', qr_token)
        page.get_by_role("button", name="Verify QR").first.click()
        page.wait_for_timeout(1600)
        shot(page, "15-gate-open.png", full_page=True)
        page.wait_for_timeout(7000)
        open_page(page, "/queue")
        shot(page, "16-queue-after-gate.png")
        ctx.close()

        # Admin: overview ------------------------------------------------------
        ctx, page = context_for(browser, tokens["admin"])
        open_page(page, "/admin")
        shot(page, "17-admin-overview.png")
        shot(page, "18-admin-full.png", full_page=True)
        ctx.close()

        # Operator: complete the weighing cycle through the real API ----------
        ctx, page = context_for(browser, tokens["operator"])
        open_page(page, "/gate")
        payloads = [
            {"booking_id": booking_id, "rfid_tag": rfid, "weight_kg": 6450,
             "measurement_type": "GROSS", "moisture_percentage": 11.8,
             "device_id": "SCALE-01", "source": "LIVE_SENSOR_ADC"},
            {"booking_id": booking_id, "rfid_tag": rfid, "weight_kg": 3950,
             "measurement_type": "TARE", "moisture_percentage": 11.8,
             "device_id": "SCALE-01", "source": "LIVE_SENSOR_ADC"},
        ]
        for payload in payloads:
            res = page.evaluate(
                """async (body) => {
                    const r = await fetch('/api/v1/telemetry/weighbridge', {
                      method: 'POST',
                      headers: { 'Content-Type': 'application/json' },
                      body: JSON.stringify(body)
                    });
                    return { status: r.status, body: await r.json() };
                }""",
                payload,
            )
            print("weighbridge", payload["measurement_type"], res["status"])
        open_page(page, "/queue")
        shot(page, "19-queue-completed.png")

        # Farmer's server-fed booking list, now showing the completed load.
        open_page(page, "/farmer")
        shot(page, "22-farmer-completed.png", full_page=True)

        open_page(page, "/settings")
        shot(page, "20-settings-logs.png")
        ctx.close()

        browser.close()

    print(f"\nAll screenshots written to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
