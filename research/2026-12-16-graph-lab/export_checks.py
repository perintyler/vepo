"""Read every report decision leaf in Chrome, saving the offered checks without running them."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,itertools
report=Path(sys.argv[1])
out={}
with sync_playwright() as w:
    b=w.chromium.launch(headless=True,channel="chrome")
    p=b.new_page()
    p.goto(report.as_uri())
    for bits in itertools.product([0,1],repeat=4):
        result=p.evaluate("""bits=>{answers=[]; show(2);
            for (let bit of bits) {
              const button=[...document.querySelectorAll('button')].find(b=>b.textContent===(bit?'Ignore it':'Keep visible'));
              if(!button) break;
              button.click();
            }
            return {answers:answers.join(''),refs:[...document.querySelectorAll('.token')].map(s=>s.textContent),script:'#!/bin/sh\\n'+document.getElementById('recipe').textContent+'\\n'};
        }""",list(bits))
        out[result['answers']]=result
    assert len(out)==9
    b.close()
(report.parent/'recipes.json').write_text(json.dumps(out,indent=2))
