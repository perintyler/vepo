import json,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 page=b.new_page(viewport=dict(width=1280,height=850))
 errors=[]
 page.on('pageerror',lambda err:errors.append(str(err)))
 page.goto((Path.cwd()/'review.html').as_uri())
 page.set_default_timeout(2800)
 print(errors)
 # Run against the self-contained report only.
 count=0
 for t in ('hash','plans','independent','dashboard','invoice'):
  page.locator('[data-task="'+t+'"]').click()
  page.wait_for_selector('[data-task="'+t+'"][aria-pressed=true]')
  print(t,page.locator('h2').text_content())
  for key in page.locator('[data-answer]').evaluate_all('els=>els.map(x=>x.dataset.answer)'):
   page.locator('[data-answer="'+key+'"]').click()
   with page.expect_download() as info: page.locator('#save').click()
   res=json.loads(info.value.path().read_text())
   assert res['task']==t and res['evidence']['meta']['base']
   if key not in ('defer','neither'):
    with page.expect_download() as patch:page.locator('#patch').click()
    assert patch.value.path().read_text()==res['selectedDiff'] and res['matching']
   else: assert res['selectedDiff'] is None and not page.locator('#patch').count()
   count+=1
  page.locator('#panel summary').click()
  page.locator('#record').select_option(index=1)
  page.locator('#src').select_option(index=1)
  for width in (360,1280):
   page.set_viewport_size(dict(width=width,height=830))
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),t
 assert not errors,errors
 print('verified',count,'choices')
 b.close()
