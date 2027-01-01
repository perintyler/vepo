from playwright.sync_api import sync_playwright
from pathlib import Path
d=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True)
    for width in [1120,390]:
        page=browser.new_page(viewport=dict(width=width,height=930),device_scale_factor=2,offline=True)
        page.goto((d/'concept.html').as_uri())
        for state in [0,2,1]:
            page.locator('button').nth(state).click()
            assert page.locator('.link').count()==(2 if state else 0)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if width==1120:
            page.locator('#card').screenshot(path=d/'Vepo-review-concept.png')
            page.locator('#card').screenshot(path=d/'preview.png',scale='css')
        page.close()
    browser.close()
