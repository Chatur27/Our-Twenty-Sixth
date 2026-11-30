"""Headless cross-engine functional coverage, not physical Safari/Firefox/device benchmarks."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1];html=(root/'index.html').read_text();results=[]
with sync_playwright() as p:
 for name in ['chromium','firefox','webkit']:
  opts={'args':['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']} if name=='chromium' else {}
  browser=getattr(p,name).launch(**opts)
  try:
   for w,h in [(1366,768),(390,844)]:
    page=browser.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html,wait_until='load')
    expect(page.locator('#title')).to_have_text('An ocean of stillness.')
    page.locator('#next').click();expect(page.locator('#title')).to_have_text('A treasure, revealed.')
    page.locator('#shop-nav').click();expect(page.locator('#info')).to_be_visible();expect(page.locator('#price')).to_have_text('€145')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert page.locator('#info').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+.5&&r.top>=0&&r.bottom<=innerHeight+.5}')
    page.locator('#restart').click();expect(page.locator('#progress')).to_have_value('0')
    page.locator('#settings').click();page.locator('#project').select_option('ember');expect(page.locator('#brand')).to_have_text('EMBER');page.locator('#close-settings').click()
    assert not errors,errors
    results.append({'browser':name,'viewport':[w,h],'webgl':not page.locator('#fallback').is_visible(),'status':'functional-pass','limitations':'Software/headless; fallback is valid, not native hardware acceleration'})
    page.close()
  finally:browser.close()
print(json.dumps(results,indent=2));(root/'tests'/'cross-browser-results.json').write_text(json.dumps(results,indent=2)+'\n')
