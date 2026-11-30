"""Exercise actual standalone UI and WebGL when required; retain failure evidence in CI."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import json,os,time
root=Path(__file__).resolve().parents[1];html=(root/'index.html').read_text();results=[]
require_gpu=os.environ.get('AXE_REQUIRE_WEBGL')=='1';capture=os.environ.get('AXE_CAPTURE')=='1'
flags=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
with sync_playwright() as p:
 opts={'args':flags};custom=os.environ.get('CHROMIUM_PATH');
 if custom:opts['executable_path']=custom
 b=p.chromium.launch(**opts)
 for w,h in [(1440,900),(390,844),(360,800),(844,390)]:
  page=b.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));gpu_messages=[];page.on('console',lambda m:gpu_messages.append(m.text) if 'WebGL' in m.text or 'GL_' in m.text else None);page.set_content(html,wait_until='load');expect(page.locator('#title')).to_have_text('An ocean of stillness.');gpu=not page.locator('#fallback').is_visible();assert gpu or not require_gpu,page.locator('#fallback').get_attribute('data-reason');expect(page.locator('#info')).to_be_hidden();
  # Graphics and project settings are intentionally inside a dialog.
  page.locator('#settings').click();expect(page.locator('#settings-dialog')).to_be_visible();page.locator('#quality').select_option('performance');page.locator('#close-settings').click();expect(page.locator('#settings-dialog')).to_be_hidden()
  if gpu:
   page.wait_for_function("document.querySelector('#scene').dataset.resolution?.includes('×')",timeout=15000)
   def assert_clean_gl(stage):
    info=page.evaluate("()=>{const gl=document.querySelector('#scene').getContext('webgl');if(!gl)return {missing:true};const codes=[];for(let i=0;i<16;i++){let code=gl.getError();if(!code)break;codes.push(code)}return {lost:gl.isContextLost(),codes,alpha:gl.getParameter(gl.ALPHA_BITS),width:gl.drawingBufferWidth,height:gl.drawingBufferHeight}}")
    assert not info.get('missing') and not info.get('lost') and not info['codes'],{'stage':stage,'viewport':[w,h],'gl':info,'console':gpu_messages[-12:]}
   assert_clean_gl('initial / smooth')
   for quality in ['auto','detail','fullhd','performance']:
    page.locator('#settings').click();page.locator('#quality').select_option(quality);page.locator('#close-settings').click()
    for progress in ['0','200','600','1000']:
     page.locator('#progress').fill(progress);page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))");assert_clean_gl(quality+' '+progress)
   page.locator('#restart').click()
  page.locator('#shop-nav').click();expect(page.locator('#info')).to_be_visible();expect(page.locator('#progress')).to_have_value('1000');expect(page.locator('#price')).to_have_text('€145');page.locator('#sizes button').nth(1).click();expect(page.locator('#price')).to_have_text('€215');page.locator('#add-bag').click();expect(page.locator('#bag-dialog')).to_be_visible();expect(page.locator('#bag-total')).to_have_text('€215');page.locator('#bag-items button').click();expect(page.locator('#bag-total')).to_have_text('€0');page.locator('#close-bag').click();expect(page.locator('#bag-dialog')).to_be_hidden();
  # Controls must remain in viewport, including narrow phones. Panel may internally scroll.
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert page.locator('#info').evaluate('(e)=>{let r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+.5&&r.top>=0&&r.bottom<=innerHeight+.5}');
  if capture:page.screenshot(path=str(root/'tests'/f'dev9-finale-{w}x{h}.png'))
  page.locator('#save').click();expect(page.locator('#save')).to_have_attribute('aria-pressed','true');page.locator('#restart').click();expect(page.locator('#progress')).to_have_value('0');expect(page.locator('#info')).to_be_hidden();expect(page.locator('#save')).to_have_attribute('aria-pressed','false');page.locator('#next').click();expect(page.locator('#title')).to_have_text('A treasure, revealed.');page.locator('#prev').click();expect(page.locator('#progress')).to_have_value('0');page.locator('#play').click();page.wait_for_function("+document.querySelector('#progress').value>0",timeout=10000);page.locator('#restart').click();expect(page.locator('#progress')).to_have_value('0');
  page.evaluate('window.scrollTo(0, (document.documentElement.scrollHeight-innerHeight)*.5)');page.wait_for_function("Math.abs(+document.querySelector('#progress').value-500)<5");page.locator('#progress').fill('250');page.set_viewport_size({'width':h,'height':w});page.wait_for_function("Math.abs(+document.querySelector('#progress').value-250)<5");page.set_viewport_size({'width':w,'height':h});page.locator('#settings').click();page.locator('#project').select_option('ember');expect(page.locator('#brand')).to_have_text('EMBER');# project change leaves settings dialog open
  if page.locator('#settings-dialog').is_visible():page.locator('#close-settings').click()
  page.locator('#shop-nav').click();expect(page.locator('#price')).to_have_text('€90');page.locator('#object-nav').click();expect(page.locator('#progress')).to_have_value('0');assert not errors,errors;results.append({'viewport':f'{w}x{h}','status':'pass','webgl':gpu});page.close()
 page=b.new_page(viewport={'width':390,'height':844},reduced_motion='reduce');page.set_content(html);expect(page.locator('#play')).to_be_disabled();page.locator('#next').click();expect(page.locator('#title')).to_have_text('A treasure, revealed.');results.append({'viewport':'390x844 reduced motion','status':'pass','webgl':not page.locator('#fallback').is_visible()});b.close()
(root/'tests/browser-results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
