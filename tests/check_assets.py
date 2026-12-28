from pathlib import Path
import json, subprocess, tempfile, sys, hashlib
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1]
modules=[p for p in root.iterdir() if p.is_dir() and p.name.startswith('openrest')]
for name in ['openrest-ui.css','openrest-ui.js','openrest-icon.png']:
 assert len({hashlib.sha256((p/name).read_bytes()).hexdigest() for p in modules})==1,name
assert json.loads((root/'openrest-dataset/docs/schema.json').read_text())==json.loads((root/'openrest-ontology/docs/source-schema.json').read_text())
count=0
for p in modules:
 for js in p.glob('*.js'):
  subprocess.run(['node','--check',str(js)],check=True);count+=1
 for f in p.glob('*.html'):
  s=BeautifulSoup(f.read_text(),'html.parser')
  for a in s.find_all(['a','link','script','img']):
   u=a.get('href') or a.get('src') or '';parts=urlsplit(u)
   if not parts.scheme and not parts.netloc and parts.path:
    target=(p/unquote(parts.path)).resolve();assert target.exists(),(f,u)
  for sc in s.find_all('script',src=False):
   if sc.get('type','text/javascript') not in ['text/javascript','application/javascript','module']:continue
   with tempfile.NamedTemporaryFile(suffix='.js',mode='w') as tmp:
    tmp.write(sc.get_text());tmp.flush();subprocess.run(['node','--check',tmp.name],check=True);count+=1
print('PASS common assets, source schema, relative links, JS syntax',count)
sys.path.insert(0,str(root/'openrest-dataset/tools'))
import import_osm
bbox=import_osm.DEFAULT_BBOX
mock={'elements':[{'id':1,'type':'node','lat':34.69,'lon':135.19,'tags':{'amenity':'bench'}},{'id':2,'type':'node','lat':34.69,'lon':135.19,'tags':{'amenity':'bench','access':'private'}}]}
r=import_osm.convert(mock,bbox,'2026-12-28');assert r['candidate_count']==1 and r['candidates'][0]['status']=='unverified_candidate' and r['license']==import_osm.LICENSE
base=root/'openrest-dataset/data';rows=[x for name in ['seed-candidates.json','osm-candidates.json'] for x in json.loads((base/name).read_text())['candidates']]
assert len(rows)==11 and len({x['id'] for x in rows})==11 and all(x['status']=='unverified_candidate' and x['source_url'].startswith('https://') for x in rows)
assert sum(x['latitude'] is not None and x['longitude'] is not None for x in rows)==4
assert json.loads((base/'openrest.json').read_text())['records']==[]
print('PASS offline OSM importer and seed separation')
