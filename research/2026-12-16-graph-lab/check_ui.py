"""Offline UI smoke tests, no fixture executions."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
    b=w.chromium.launch(headless=True,channel="chrome")
    page=b.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(Path(sys.argv[1]).as_uri())
    def click(t):
        page.get_by_role("button",name=t,exact=True).click(timeout=1500)
    assert page.locator('nav button').count()==5
    assert page.locator('.big').inner_text()=='6 / 8'
    page.locator('.tile button').last.click()
    assert page.locator('.big').inner_text()=='12 / 8'
    page.locator('nav button').nth(1).click()
    assert page.locator('.big').inner_text()=='0 feasible'
    click('Q is both')
    assert page.locator('.big').inner_text()=='1 feasible'
    page.locator('nav button').nth(2).click()
    for i in range(3): click('Ignore it')
    assert 'examples/golden.log' in page.locator('article pre').first.inner_text()
    click('Keep visible')
    assert page.locator('.big').inner_text()=='1 / 10'
    assert 'except' in page.locator('.token').inner_text()
    click('Undo')
    click('Ignore it')
    assert page.locator('.big').inner_text()=='2 / 10'
    with page.expect_download() as d:
        click('Save check')
    print('saved recipe',d.value.path().read_text())
    click('Reset')
    page.locator('nav button').nth(3).click()
    assert page.locator('.big').inner_text()=='100¢'
    click('A → B → C')
    assert page.locator('.big').inner_text()=='80¢'
    page.locator('nav button').nth(4).click()
    assert page.locator('.big').inner_text()=='6 / 6'
    click('Patch only this example')
    assert 'shortcut' in page.locator('.bad').inner_text()
    for size in (390,1150):
        page.set_viewport_size(dict(width=size,height=830))
        for t in range(5):
            page.locator('nav button').nth(t).click()
            print(size, page.locator('h1').inner_text(),page.evaluate("document.body.scrollWidth"))
            assert page.evaluate('document.body.scrollWidth <= innerWidth'),(size,t)
    page.evaluate("keys='ABCD';show(0)")
    page.screenshot(path=str(Path(__file__).parent/'view.png'))
    assert not errors, errors
    b.close()
