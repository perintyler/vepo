"""Optional offline UI checks for an already-installed Playwright browser."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

if not __debug__:
    raise SystemExit("Assertions required. Run without -O.")
url = (Path(__file__).resolve().parents[1] / "review.html").as_uri()
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv("BROWSER_EXECUTABLE"))
    for width in (375,1100):
        page = browser.new_page(viewport={"width":width,"height":900},offline=True)
        errors, requests = [], []
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.on("request",lambda request:requests.append(request.url))
        page.goto(url)
        assert "Remove only" in page.inner_text("#action")
        assert "18 of 18" in page.inner_text("#summary")
        assert "cannot" in page.inner_text("#mutant")
        page.select_option("#at","8/9")
        assert "Resolve" in page.inner_text("#action")
        assert "Conflict" in page.inner_text("#outcomes")
        page.select_option("#at","6/6")
        assert "Keep clamp" in page.inner_text("#action")
        page.select_option("#at","6/12")
        assert "Corrected" in page.inner_text("#note")
        page.select_option("#mode","against_floor")
        assert "4 of 4" in page.inner_text("#summary")
        page.click("#clear")
        assert "0 of 4" in page.inner_text("#summary")
        page.click("#all")
        assert "catches" in page.inner_text("#mutant")
        page.select_option("#binding","binding_resolved")
        assert "Evaluate" in page.inner_text("#scope")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        assert requests == [url], requests
        page.close()
        print(f"PASS offline review controls and viewport at {width}px")
    browser.close()
