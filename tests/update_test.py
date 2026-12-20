"""Browser regressions for an HTTP-cached v1 installation and storage failures."""
import shutil
import subprocess
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
base = "2ebee0ad4e5ef97c6ce45fc97d25fa5a9bad5ce4"


class CachedHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache" if self.path == "/sw.js" else "public, max-age=86400")
        super().end_headers()


with TemporaryDirectory() as folder, sync_playwright() as pw:
    site = Path(folder)
    shutil.copytree(root / "wallpapers", site / "wallpapers")
    for name in ("manifest.webmanifest", "icon.svg"):
        shutil.copy(root / name, site)
    for name in ("sw.js", "index.html"):
        (site / name).write_bytes(subprocess.check_output(
            ["git", "show", f"{base}:{name}"], cwd=root))
    server = ThreadingHTTPServer(("127.0.0.1", 0),
                                 lambda *args: CachedHandler(*args, directory=folder))
    Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/#chaos"
    browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page()
    page.set_default_timeout(10000)
    page.goto(url)
    page.wait_for_function("navigator.serviceWorker.controller?.state === 'activated'")
    assert page.evaluate("caches.has('d3n-afterhours-v1')")
    assert not page.locator("#daily-title").count()
    for name in ("index.html", "sw.js"):
        shutil.copy(root / name, site)
    page.evaluate("window.oldController = navigator.serviceWorker.controller; true")
    page.evaluate("async () => (await navigator.serviceWorker.ready).update().then(() => true)")
    page.wait_for_function("""navigator.serviceWorker.controller !== window.oldController
        && navigator.serviceWorker.controller?.state === 'activated'""")
    assert not page.evaluate("caches.has('d3n-afterhours-v1')")
    assert page.evaluate("""async () => (await (await caches.match("./", {cacheName:"d3n-afterhours-v2"})).text()).includes("daily-title")""")
    page.context.set_offline(True)
    response = page.reload()
    assert response.from_service_worker and page.locator("#daily-title").inner_text()
    for script in [
        "Object.defineProperty(window,'localStorage',{get(){throw new DOMException('blocked','SecurityError')}})",
        "localStorage.setItem('afterhours-tasks', '{')",
        "localStorage.setItem('afterhours-tasks', '{}')",
    ]:
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.add_init_script(script)
        page.goto(url)
        assert page.locator("#daily-title").inner_text()
        page.click("#generate")
        assert page.locator("#recent li").count() == 1
        page.click("#daily-complete")
        if "SecurityError" in script:
            assert "Не удалось сохранить" in page.inner_text("#toast")
            assert page.is_enabled("#daily-complete")
        assert not errors, errors
    browser.close()
    server.shutdown()
    server.server_close()
print("Upgrade and storage tests passed")
