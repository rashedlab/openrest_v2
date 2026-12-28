#!/usr/bin/env python3
"""Import OpenStreetMap amenity=bench nodes as ODbL survey targets, NOT verified facilities."""
import argparse, datetime, json, math, urllib.parse, urllib.request, sys
from pathlib import Path
LICENSE='https://opendatacommons.org/licenses/odbl/1-0/'
DEFAULT_BBOX=(34.675,135.170,34.705,135.215)

def query(bbox):
    if len(bbox)!=4: raise ValueError('bbox must be south west north east')
    s,w,n,e=bbox
    if not all(math.isfinite(x) for x in bbox) or not(-90<=s<n<=90 and -180<=w<e<=180) or (n-s)*(e-w)>.05: raise ValueError('Use a valid small survey bounding box')
    return f'[out:json][timeout:60];node["amenity"="bench"]({s},{w},{n},{e});out meta;'

def convert(doc, bbox, checked=None):
    query(bbox);s,w,n,e=bbox
    if not isinstance(doc,dict) or not isinstance(doc.get('elements'),list) or doc.get('remark'): raise ValueError('Invalid or incomplete Overpass response')
    today=checked or datetime.date.today().isoformat();rows={}
    for x in doc['elements']:
        if x.get('type')!='node' or x.get('tags',{}).get('amenity')!='bench': continue
        if x.get('tags',{}).get('access') in {'private','no','customers'}:continue
        oid=x.get('id');lat=x.get('lat');lon=x.get('lon')
        if type(oid) is not int or oid<=0 or type(lat) not in (int,float) or type(lon) not in (int,float) or not(s<=lat<=n and w<=lon<=e):raise ValueError('Unexpected OSM node ID or position')
        id=f'OSM-{oid}';url=f'https://www.openstreetmap.org/node/{oid}'
        rows[id]={'id':id,'name_en':f'Mapped bench {oid}','name_ja':f'地図登録ベンチ {oid}','facility_type_hint':'bench','municipality':'Unconfirmed / 未確認','location_hint':'Mapped bench point; check actual position and public access in person.','latitude':lat,'longitude':lon,'coordinate_precision':'mapped_point_unverified','coordinate_source':url,'coordinate_license':LICENSE,'source_url':url,'source_type':'openstreetmap','source_checked_date':today,'source_object_timestamp':x.get('timestamp'),'status':'unverified_candidate','reuse_note':'© OpenStreetMap contributors; ODbL. No confirmed public access or condition.'}
    return {'schema_version':'1.0','license':LICENSE,'attribution':'© OpenStreetMap contributors','source_url':'https://www.openstreetmap.org/copyright','query_bbox':list(bbox),'source_snapshot':doc.get('osm3s',{}).get('timestamp_osm_base'),'candidate_count':len(rows),'candidates':sorted(rows.values(),key=lambda v:v['id'])}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bbox',type=float,nargs=4,default=DEFAULT_BBOX,metavar=('S','W','N','E'));p.add_argument('--input',type=Path,help='Use a locally downloaded Overpass JSON response');p.add_argument('--out',type=Path,required=True);p.add_argument('--endpoint',default='https://overpass-api.de/api/interpreter');p.add_argument('--allow-empty',action='store_true');a=p.parse_args();q=query(a.bbox)
    if a.input:doc=json.loads(a.input.read_text(encoding='utf-8-sig'))
    else:
        if urllib.parse.urlsplit(a.endpoint).scheme!='https':raise ValueError('Use HTTPS endpoint')
        req=urllib.request.Request(a.endpoint,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'OpenRest-Japan/2.0 (https://rashedlab.github.io/openrest/)','Accept':'application/json'})
        with urllib.request.urlopen(req,timeout=100) as f:
            b=f.read(30_000_001)
            if len(b)>30_000_000:raise ValueError('Response too large; narrow the bbox')
            doc=json.loads(b)
    result=convert(doc,a.bbox)
    if not result['candidate_count'] and not a.allow_empty:raise ValueError('No candidates; existing file left unchanged (use --allow-empty if intended)')
    a.out.parent.mkdir(parents=True,exist_ok=True);tmp=a.out.with_suffix('.tmp');tmp.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8');tmp.replace(a.out);geo=a.out.with_suffix('.geojson');geo_tmp=geo.with_suffix('.geojson.tmp');geo_tmp.write_text(json.dumps({'type':'FeatureCollection','notice':'UNVERIFIED SURVEY TARGETS; not approved resting facilities','attribution':result['attribution'],'license':LICENSE,'features':[{'type':'Feature','id':c['id'],'geometry':{'type':'Point','coordinates':[c['longitude'],c['latitude']]},'properties':{k:v for k,v in c.items() if k not in ('longitude','latitude')}} for c in result['candidates']]},ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8');geo_tmp.replace(geo);print(f'{result["candidate_count"]} unverified ODbL bench candidates → {a.out}')
if __name__=='__main__':
    try:main()
    except Exception as e:sys.exit('ERROR: '+str(e))
