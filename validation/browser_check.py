"""Vérification réelle navigateur Chromium / Node, via HTTP local.
Dépendance facultative: pip install playwright; chromium installé ou playwright install chromium.
"""
import functools, http.server, json, pathlib, shutil, subprocess, threading
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root/'docs'))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
results={}
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True,executable_path=shutil.which('chromium'),args=['--no-sandbox'])
  page=browser.new_page(viewport={'width':1280,'height':1000},accept_downloads=True)
  page.goto(f'http://127.0.0.1:{server.server_port}/')
  for n,name,params,key in [(1,'double',{'q':.3,'z':3,'delta':1e-6,'B':None,'maxHorizon':2048},'v_n'),(2,'mining',{'alpha':.35,'gamma':.5,'lmax':30,'eps':1e-6,'tol':1e-9},'rho_hat')]:
   if n==2: page.locator('#tab2').click()
   page.locator('#'+('double' if n==1 else 'mining')+' button').click()
   page.locator(f'#export{n}:enabled').wait_for(timeout=120000)
   with page.expect_download() as info: page.locator(f'#export{n}').click()
   web=json.loads(info.value.path().read_text());local=json.loads(subprocess.check_output(['node',str(root/'validation/cli.mjs'),name,json.dumps(params)],text=True))
   assert abs(web[key]-local[key])<1e-12,(web[key],local[key]);assert web['version']==local['version']
   if n==2: assert web['policy']==local['policy']
   results[name]={'browser':web[key],'node':local[key],'equal':True,'export_json':True}
   page.screenshot(path=str(root/'validation'/f'interface-{n}.png'),full_page=True)
  with page.expect_download() as info: page.locator('#csv2').click()
  assert 'fork,action' in info.value.path().read_text();results['policy_csv']=True
  page.locator('#tab1').click();page.locator('input[name=q]').fill('0.5');page.locator('#double button').click();page.wait_for_function("document.querySelector('#out1').textContent.includes('appartenir')");results['invalid_input']=True
  browser.close()
finally: server.shutdown()
(root/'validation/browser-check.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
