"""Offline interaction and layout checks. Uses Playwright and installed Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,channel='chrome')
    for w in [390,1280]:
        page=browser.new_page(offline=True,viewport=dict(width=w,height=850))
        errors=[]
        page.on('pageerror',lambda error: errors.append(str(error)))
        page.on('request',lambda r: errors.append(r.url) if r.url.startswith('http') else None)
        page.goto(Path(__file__).with_name('demo.html').resolve().as_uri())
        def layout():
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), w
        layout()
        page.click('#compare')
        assert page.locator('#outcome').is_visible()
        assert 'line 102' in page.inner_text('#outcome')
        page.locator('#share summary').click()
        layout()
        counts=[0,0]
        for i in range(8):
            page.select_option('#pair',str(i))
            counts[0]+=page.inner_text('#files').count('Same edit')
            counts[1]+=page.inner_text('#files').count('Different edit')
            layout()
        assert counts==[14,2]
        page.click('#reset')
        assert not page.locator('#outcome').is_visible()
        page.click('#second')
        for base in ['base','parent']:
            page.select_option('#parent',base)
            for variant,result in [('original','accepted'),('provider','missing keyword'),('caller','unknown keyword'),('both','accepted')]:
                page.click('[data-id='+variant+']')
                assert result in page.inner_text('#verdict')
                assert len(page.inner_text('#tree'))==17
                layout()
        page.click('#first')
        assert page.locator('#compare').is_visible()
        assert not errors, errors
        page.close()
        print(w,'passed')
    browser.close()
