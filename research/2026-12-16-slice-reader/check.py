"""Exercise the private generated HTML in an isolated offline Chrome profile."""
import os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
cache=Path.home()/'.cache/vepo/reader-26126'
url=(cache/'reader.html').as_uri()
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True)
    for width in [1370,390]:
        page=browser.new_page(offline=True,viewport=dict(width=width,height=850))
        page.set_default_timeout(3200)
        errors=[]
        page.on('pageerror',lambda e:errors.append(e.message[:45]))
        page.on('request',lambda r:errors.append(r.url.split('/')[0]) if not r.url.startswith('file:') else None)
        page.goto(url)
        e=page.evaluate
        click=page.click
        assert e("state.key==='lake'&&state.id===111&&groups.ingest.seq.length===18")
        click('#links button:nth-child(3)')
        assert e("state.id===174&&document.querySelector('tr.focus').dataset.b==='39'")
        click('[data-mode=b]')
        assert e("state.mode==='b'&&document.querySelector('tr.focus').dataset.b==='39'")
        click('#back');click('#back')
        assert e("state.id===111")
        click('#links button:nth-child(2)')
        click('#more')
        assert page.locator('#body button').count()>=5
        click('#close');click('#done')
        page.reload()
        assert e("state.id===52&&isRead('lake',52)")
        click('#slices')
        page.get_by_role('button',name='Provider and caller',exact=False).first.click()
        assert e("state.id===37")
        click('#links button:nth-child(2)')
        assert e("state.id===121&&document.querySelector('tr.focus').dataset.b==='363'")
        click('#back')
        assert e("state.id===37")
        page.keyboard.press('/')
        page.fill('#search','parquet_input.rb')
        page.keyboard.press('Enter')
        assert e("state.id===52")
        assert e('document.body.scrollWidth<=innerWidth')
        if width>400:
            e("nav('ice',114);mark();nav('recheck',114);mark()")
            assert e("isRead('ice',114)&&isRead('recheck',114)&&!isRead('all',114)")
            e("nav('base',10);mark()")
            assert e("isRead('base',10)&&!isRead('mount',10)&&!isRead('all',10)")
            e("nav('mount',10);mark()")
            assert e("isRead('all',10)")
            e("mark()")
            assert e("!isRead('all',10)&&isRead('base',10)")
            e("nav('ingest',114);mark();nav('empty',114)")
            assert not e("isRead('empty',114)")
            result=e("""()=>{
              const seen=new Set(),blocked=new Set();
              for(const k of order){
                for(const i of groups[k].seq){
                  state={key:k,id:i,mode:'diff'};selected=null;expanded.clear();
                  drawCode();const v=view(k,i);
                  if(files[i].blocked){
                    if(v||panel.querySelector('tr'))throw Error('unexpected content '+i);
                    blocked.add(i);continue
                  }
                  seen.add(viewKey(k,i));
                  if(panel.querySelectorAll('tr.rm').length!==v.delete||panel.querySelectorAll('tr.ins').length!==v.add)throw Error('wrong rows '+k+' '+i);
                  if(hunks.length!==v.h.length)throw Error('missing hunk '+k+' '+i);
                }
              }return [seen.size,blocked.size]
            }""")
            assert result==[178,12],result
            print('Verified diff coverage',result)
        assert not errors,errors
        print('Navigation passed',width)
        page.close()
    browser.close()
