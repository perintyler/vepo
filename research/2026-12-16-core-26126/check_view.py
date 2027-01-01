"""Run only the offline planner. No Core code or internet requests."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
url=(root/'explorer.html').as_uri()
plan=json.loads((root/'plan.json').read_text())
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome",headless=True)
    for width in (1280,390):
        p=browser.new_page(viewport={'width':width,'height':880},offline=True)
        errors,requests=[],[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:requests.append(r.url))
        p.goto(url)
        p.set_default_timeout(2200)
        assert p.locator('#list button').count()==16
        assert p.locator('#pathlist .file').count()==2
        p.select_option('#filter','tests')
        assert p.locator('#pathlist .file').count()==1
        p.fill('#q','ManageTab.spec')
        assert p.locator('#list button').count()==1
        p.fill('#q','')
        ids=set()
        for s in plan['slices']:
            p.locator(f'#list [data-id="{s["id"]}"]').click()
            ids.update(p.locator("#threads a").evaluate_all("a=>a.map(x=>x.hash)"))
            assert p.inner_text('#title')==s['title']
            assert p.locator('#pathlist .file').count()==len(s['files'])
            assert p.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        assert len(ids)==43
        p.locator('#list [data-id="base"]').click()
        p.select_option('#filter','shared')
        assert p.locator('#pathlist .file').count()==1
        p.click('#defer')
        assert p.inner_text('#scenario').startswith('2 of 16')
        p.click('#reset')
        p.locator('#list [data-id="provider"]').click()
        p.click('#defer')
        assert p.inner_text('#scenario').startswith('11 of 16')
        p.click('#defer')
        assert p.inner_text('#scenario').startswith('16 of 16')
        assert not errors and requests==[url],(errors,requests)
        print('Verified',width,'px, 16 slices, file filters, downstream holds, restore and local-only requests.')
        p.close()
    browser.close()
