"""Optional browser check. Run with Playwright and Chromium installed."""
import shutil
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import sync_playwright

handler = partial(SimpleHTTPRequestHandler, directory=str(Path(__file__).resolve().parents[1]))
server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
Thread(target=server.serve_forever, daemon=True).start()
home = f"http://127.0.0.1:{server.server_port}/"

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=shutil.which("chromium"))
    for width in (360, 1280):
        page = browser.new_page(viewport={"width": width, "height": 800},
                                timezone_id="America/New_York")
        page.set_default_timeout(4000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.clock.install(time="2026-03-07T23:59:50-05:00")
        page.goto(home)
        page.locator('.hero a[href="#chaos"]').click()
        button = page.locator("#daily-complete")
        streak = page.locator("#daily-streak")
        title = page.locator("#daily-title")
        task = title.inner_text()
        assert task and streak.inner_text() == "Серия: 0 дней"
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator('input[value="helpful"]').check()
        page.locator("#generate").click()
        assert page.locator("#recent li").count() == 1
        assert title.inner_text() == task
        button.click()
        page.reload()
        assert title.inner_text() == task and button.is_disabled()
        assert streak.inner_text() == "Серия: 1 день"
        page.clock.fast_forward(15000)
        assert title.inner_text() != task and button.is_enabled()
        button.click()
        assert streak.inner_text() == "Серия: 2 дня"
        page.clock.fast_forward(23 * 3600000)
        button.click()
        assert streak.inner_text() == "Серия: 3 дня"
        page.clock.fast_forward(48 * 3600000)
        assert streak.inner_text() == "Серия: 0 дней"
        assert not errors, errors
        page.close()

    # Seed the origin before the first page that registers the service worker.
    page = browser.new_page()
    page.set_default_timeout(10000)
    page.goto(home + "icon.svg")
    page.evaluate("""async () => {
        await caches.open('d3n-afterhours-v1');
        const other = await caches.open('other-app');
        await other.put('/', new Response('other app data'));
    }""")
    page.goto(home)
    page.wait_for_function("navigator.serviceWorker.controller?.state === 'activated'")
    assert not page.evaluate("caches.has('d3n-afterhours-v1')")
    assert page.evaluate("""async () => {
        const response = await caches.match('/', {cacheName: 'other-app'});
        return response?.text();
    }""") == "other app data"
    page.context.set_offline(True)
    response = page.reload()
    assert response.ok and response.from_service_worker
    page.locator('.hero a[href="#chaos"]').click()
    assert page.locator("#daily-title").inner_text()
    page.locator("#generate").click()
    assert page.locator("#recent li").count() == 1
    page.close()
    browser.close()
server.shutdown()
server.server_close()
print("Daily challenge checks passed")
