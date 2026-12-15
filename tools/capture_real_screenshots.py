from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path("reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/MinhChung/screenshots")
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
    page.goto("http://localhost:8001/accounts/login/", wait_until="networkidle")
    page.locator('input[name="username"]').fill("manager")
    page.locator('input[name="password"]').fill("Demo@12345")
    page.locator('button[type="submit"]').click()
    page.wait_for_load_state("networkidle")
    page.screenshot(path=str(OUT / "01-ticket-list-desktop.png"), full_page=True)
    page.goto("http://localhost:8001/tickets/dashboard/", wait_until="networkidle")
    page.screenshot(path=str(OUT / "02-dashboard-desktop.png"), full_page=True)
    page.goto("http://localhost:8001/tickets/", wait_until="networkidle")
    page.locator('input[name="q"]').fill("VPN")
    page.wait_for_timeout(700)
    page.screenshot(path=str(OUT / "03-htmx-search-desktop.png"), full_page=True)
    mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
    mobile.goto("http://localhost:8001/accounts/login/", wait_until="networkidle")
    mobile.locator('input[name="username"]').fill("manager")
    mobile.locator('input[name="password"]').fill("Demo@12345")
    mobile.locator('button[type="submit"]').click()
    mobile.wait_for_load_state("networkidle")
    mobile.goto("http://localhost:8001/tickets/", wait_until="networkidle")
    mobile.screenshot(path=str(OUT / "04-ticket-list-mobile.png"), full_page=True)
    mobile.locator(".nav-toggle").click()
    mobile.screenshot(path=str(OUT / "05-mobile-menu-open.png"), full_page=True)
    browser.close()
