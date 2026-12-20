"""Exercise packaged resources in mobile Chromium, without an Android device."""
from pathlib import Path
from zipfile import ZipFile
import shutil
from playwright.sync_api import sync_playwright

origin = "https://appassets.androidplatform.net/"
with ZipFile(Path(__file__).with_name("AFTERHOURS.apk")) as apk, sync_playwright() as pw:
    assert apk.testzip() is None
    assert len([p for p in apk.namelist() if p.startswith("assets/wallpapers/")]) == 8
    assert b"serviceWorker" not in apk.read("assets/index.html")
    browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(viewport={"width": 360, "height": 740}, is_mobile=True)
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))

    def respond(route):
        url = route.request.url
        path = "assets/" + url[len(origin):]
        if not url.startswith(origin) or path not in apk.namelist():
            errors.append(url)
            route.abort()
            return
        route.fulfill(body=apk.read(path), content_type={
            "html": "text/html; charset=utf-8", "svg": "image/svg+xml",
            "webmanifest": "application/manifest+json"
        }[path.split(".")[-1]])

    page.route("**/*", respond)
    page.goto(origin + "index.html")
    page.locator('.hero a[href="#chaos"]').click()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.click("#daily-complete")
    page.reload()
    assert page.is_disabled("#daily-complete")
    assert page.inner_text("#daily-streak") == "Серия: 1 день"
    page.click("#generate")
    assert page.locator("#recent li").count() == 1
    page.evaluate("location.replace('#home')")
    page.wait_for_selector("#home.active")
    assert not errors, errors
    browser.close()
print("Packaged web assets passed")
