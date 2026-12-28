from pathlib import Path
import json,re
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
# Inlined production HTML+CSS+JS, fixture network/storage only. No live navigation.
mock=r'''const store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=String(v)}}});window.__db=[];Object.defineProperty(window,'indexedDB',{value:{open:()=>{const r={result:{transaction:()=>{let tx={objectStore:()=>({getAll:()=>{let req={result:window.__db};setTimeout(()=>tx.oncomplete?.(),0);return req},put:v=>{window.__db.push(v);let req={result:v.id};setTimeout(()=>tx.oncomplete?.(),0);return req},delete:k=>{window.__db=window.__db.filter(x=>x.id!==k);let req={};setTimeout(()=>tx.oncomplete?.(),0);return req}})};return tx}}};setTimeout(()=>r.onsuccess?.(),0);return r}}});'''
def inline(mod,name='index.html'):
 p=root/mod/name;s=BeautifulSoup(p.read_text(),'html.parser');data={}
 # use URL keys actual code asks for
 for d in ['openrest-dataset','openrest-ontology']:
  for f in (root/d/'data').glob('*.json'):
   data['../'+d+'/data/'+f.name]=json.loads(f.read_text())
   if d==mod:data['data/'+f.name]=json.loads(f.read_text())
 code=mock+'\nconst fixtures='+json.dumps(data,ensure_ascii=False)+';window.fetch=async u=>({ok:Object.hasOwn(fixtures,String(u)),status:Object.hasOwn(fixtures,String(u))?200:404,json:async()=>fixtures[String(u)]});'
 sc=s.new_tag('script');sc.string=code;s.head.insert(0,sc)
 for l in list(s.find_all('link',href=True)):
  href=l['href'];f=p.parent/href
  if 'stylesheet' in l.get('rel',[]) and f.is_file():a=s.new_tag('style');a.string=f.read_text();l.replace_with(a)
  else:l.decompose()
 # preserve script execution order as in deployed page: inline original scripts run before defer scripts.
 defer=[]
 for t in list(s.find_all('script',src=True)):
  f=p.parent/t['src']
  if f.is_file():a=s.new_tag('script');a.string=f.read_text();defer.append(a)
  t.decompose()
 for t in defer:s.body.append(t)
 return str(s)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
 for mod,name in [('openrest','index.html'),('openrest-map','index.html'),('openrest-dataset','index.html'),('openrest-ontology','index.html'),('openrest-ai','index.html'),('openrest-collector','index.html'),('openrest-dataset','seed.html')]:
  pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(inline(mod,name),wait_until='load');pg.wait_for_timeout(100);assert not errors,(mod,name,errors);assert pg.locator('.or-nav a').count()==6,(mod,name)
  # mobile viewport via viewport meta can be larger than viewport in headless mobile; check actual layout
  dim=pg.evaluate('[document.documentElement.scrollWidth,window.innerWidth]');assert dim[0]<=dim[1]+1,(mod,name,dim)
  pg.locator('#lang').click();assert pg.locator('html').get_attribute('lang')=='ja',(mod,name);pg.wait_for_timeout(30);assert pg.locator('.or-nav a').first.inner_text()=='ホーム',(mod,name);pg.locator('#lang').click();assert pg.locator('html').get_attribute('lang')=='en',(mod,name)
  if mod=='openrest':assert pg.locator('#candidates').inner_text()=='11';assert pg.locator('#verified').inner_text()=='0'
  if mod=='openrest-map':assert pg.locator('#total').inner_text()=='0';pg.locator('#demo').click();assert pg.locator('#total').inner_text()=='6';pg.locator('#features input[value=shelter]').check();assert int(pg.locator('#matches').inner_text())<6
  if name=='seed.html':assert pg.locator('#seed-list article').count()==11;assert pg.locator('#seed-list article').nth(3).get_by_text('Start field survey').get_attribute('href')=='../openrest-collector/?target=KOBE-P04';assert pg.locator('#seed-map-status').inner_text().startswith('4 candidates')
  if mod=='openrest-collector':assert pg.locator('#attributes select').count()==6;assert pg.locator('#backrest').input_value()=='unknown';assert pg.locator('#lat').input_value()==''
  assert not errors,(mod,name,errors);print('PASS Chromium inlined fixture UI',mod,name,dim,flush=True);pg.close()
 b.close()
