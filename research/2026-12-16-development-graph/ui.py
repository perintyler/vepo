"""Offline UI checks only. Never executes the archived fixture."""
from pathlib import Path
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True)
    p=b.new_page(viewport={'width':1240,'height':970})
    p.set_default_timeout(3000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto((here/'explore.html').as_uri())
    def counts():return p.locator('#path .number').all_inner_texts()
    assert counts()==['4','6','12','6']
    assert '18 within budget' in p.inner_text('#stats')
    p.click('#swap')
    assert counts()==['4','6','3','6']
    p.click('#pair')
    assert counts()==['4','6','6']
    p.click('#drop')
    assert counts()==['4','6','12']
    p.click('#reset')
    p.check('#gap')
    assert counts()==['4','6','?','6'] and '6 unresolved' in p.inner_text('#stats')
    p.click('#reset')
    p.check('#variant')
    assert counts()==['4','6','12','?']
    assert '18 unresolved' in p.inner_text('#stats')
    p.click('#swap')
    assert counts()==['4','6','?','?']
    p.click('#reset')
    for k,n in [('5',0),('6',14),('8',18),('12',24)]:
        p.select_option('#limit',k)
        assert '· '+str(n)+' within' in p.inner_text('#stats')
    p.click('#reset')
    for i in range(24):
        p.select_option('#order',index=i)
        assert len(counts())==4 and counts()[-1]=='6'
    for j in range(8):
        p.locator('#sweep button').nth(j).click()
        assert p.locator('.selected').count()==1
    p.click('#reset')
    for width in [360,1240]:
        p.set_viewport_size(dict(width=width,height=970))
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors,errors
    b.close()
    print('Verified all 24 orders, 8 comparisons, 4 thresholds, grouping, removal, missing evidence and replacement.')
