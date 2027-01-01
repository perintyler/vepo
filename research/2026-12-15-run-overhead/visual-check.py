"""Check the standalone visual without a network connection and save its default view."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import datetime as dt
import json
root = Path(__file__).resolve().parent
rows = json.loads((root/'durations.json').read_text())
tail = [r for r in rows if r[0] >= 10000000]
assert len(tail)==26 and round(100*sum(r[0] for r in tail)/sum(r[0] for r in rows),1)==64.5
print(dt.datetime.now(dt.timezone.utc).isoformat(), 'Runs at or above 10 seconds of overhead:', len(tail), 'account for 64.5%')
out = root/'vepo-warm-runs.html'
assert out.exists()
with sync_playwright() as playwright:
    browser=playwright.chromium.launch(channel="chrome",headless=True)
    print("Browser",browser.version)
    errors=[]
    for width,height in [(1440,1024),(900,1100),(390,844),(320,650)]:
        c=browser.new_context(viewport={'width':width,'height':height},offline=True,reduced_motion='reduce')
        p=c.new_page()
        p.on('pageerror',lambda error: errors.append(str(error)))
        p.on('request',lambda r:errors.append(r.url) if r.url.startswith(('http:','https:')) else None)
        p.goto(out.as_uri())
        p.wait_for_timeout(300)
        print(width,p.evaluate('document.body.scrollHeight'),p.evaluate('document.documentElement.scrollWidth'))
        if width==1440:
            print(p.locator('button,select,[role=radio],input').evaluate_all("els=>els.map(b=>b.ariaLabel||b.textContent.trim().slice(0,60)).slice(0,12)"))
            print(p.locator('body').inner_text()[:900])
        if width in [1440,390]:
            p.screenshot(path=str(root/('preview.png' if width==1440 else 'mobile.png')),full_page=True,animations='disabled')
        assert p.evaluate('document.documentElement.scrollWidth')<=width
        assert "76.5" in p.locator('body').inner_text()
        report=json.loads((root/'report.json').read_text())
        for key in ('capture_on','capture_off','warm'):
            btn=p.locator(f'button[data-group="{key}"]')
            btn.focus()
            btn.press('Enter')
            expected=report[key]
            assert btn.get_attribute('aria-pressed')=='true'
            assert abs(float(p.locator('#pct').inner_text().rstrip('%'))-expected['mount_pct'])<0.01
            for what in ('mount','overhead','remainder'):
                total=float(p.locator('#'+what).inner_text().split()[0])
                assert abs(total-expected[what][2])<0.0051
            assert p.evaluate('document.documentElement.scrollWidth')<=width
            bars=p.locator("#bars")
            assert p.evaluate("runs")==rows
            assert p.locator("#bars .run").count()==expected["n"]
            assert int(bars.get_attribute("aria-valuenow"))==(95*expected["n"]+99)//100
            for action,value in [("End",expected["n"]),("Home",1),("ArrowRight",2)]:
                bars.press(action)
                assert int(bars.get_attribute('aria-valuenow'))==value
        c.close()
    browser.close()
    assert not errors,errors
print('Offline rendering, viewport widths and script error checks passed.')
