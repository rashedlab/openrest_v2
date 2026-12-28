#!/usr/bin/env python3
"""Private review and public release pipeline; Python 3.9+, standard library only."""
import argparse,csv,datetime as dt,html,json,math,re,sys,zipfile
from pathlib import Path
LICENSE='https://creativecommons.org/licenses/by/4.0/'
TYPES=set('bench shelter parklet bus_stop indoor picnic other'.split())
ATTRS='backrest armrests shelter free_access step_free wheelchair_space'.split()
FIELDS=['id','observed_date','latitude','longitude','location_source','gps_accuracy_m','facility_type','capacity','seat_height_cm',*ATTRS,'condition','material','source','verification_status','license']
ID=re.compile(r'^[A-Za-z0-9_-]{1,80}$')
def fail(s): raise ValueError(s)
def number(v,lo,hi,integer=False):
    if v is None or v=='': return None
    if isinstance(v,bool): fail('Boolean numeric value')
    x=float(v)
    if not math.isfinite(x) or not lo<=x<=hi or (integer and not x.is_integer()): fail(f'Invalid numeric value: {v!r}')
    return int(x) if integer else x
def enum(v,allowed): return v if v in allowed else 'unknown'
def clean(r):
    if not isinstance(r.get('id'),str) or not ID.fullmatch(r['id']): fail('Invalid record ID')
    if r.get('facility_type') not in TYPES: fail('Invalid facility type')
    if r.get('free_access')!='yes': fail('Free public access must be confirmed')
    lat,lon=number(r.get('latitude'),-90,90),number(r.get('longitude'),-180,180)
    if lat is None or lon is None: fail('Missing coordinates')
    date=str(r.get('observed_date') or r.get('observed_at') or '')[:10]
    dt.date.fromisoformat(date)
    return dict(id=r['id'],observed_date=date,latitude=lat,longitude=lon,location_source=enum(r.get('location_source'),{'device_gps','manual'}),gps_accuracy_m=number(r.get('gps_accuracy_m'),0,100000),facility_type=r['facility_type'],capacity=number(r.get('capacity'),1,10000,True),seat_height_cm=number(r.get('seat_height_cm'),0,300),**{k:enum(r.get(k),{'yes','no','unknown'}) for k in ATTRS},condition=enum(r.get('condition'),{'good','fair','poor'}),material=enum(r.get('material'),{'wood','metal','stone','plastic','mixed','other'}),source='field_survey',verification_status='approved',license=LICENSE)
def read_csv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write_csv(p,fields,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def write_json(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def prepare(inputs,out):
    if out.exists():fail('Choose a NEW private review directory (avoid replacing decisions).')
    out.mkdir(parents=True); (out/'photos').mkdir(); records={}; images={}
    for path in inputs:
        with zipfile.ZipFile(path) as z:
            info=z.getinfo('observations.json')
            if info.file_size>50_000_000:fail('Observation file too large')
            rs=json.loads(z.read(info))
            if not isinstance(rs,list):fail('Expected list of observations')
            for r in rs:
                rid=r.get('id')
                if not isinstance(rid,str) or not ID.fullmatch(rid):fail('Invalid observation ID')
                if rid in records:
                    if records[rid]!=r:fail(f'Conflicting duplicate ID: {rid}')
                    continue
                records[rid]=r;images[rid]=[]
                for i,name in enumerate(r.get('photo_files',[])[:3],1):
                    if name!=f'photos/{rid}/{i}.jpg':fail(f'Unexpected photo path: {name}')
                    info=z.getinfo(name)
                    if info.file_size>15_000_000:fail('Photo too large')
                    b=z.read(info)
                    if not b.startswith(b'\xff\xd8\xff'):fail('Expected JPEG photo')
                    dest=f'photos/{rid}-{i}.jpg';(out/dest).write_bytes(b);images[rid].append(dest)
    write_json(out/'private_records.json',list(records.values()))
    review=[];sections=[]
    def esc(x):return html.escape(str(x),quote=True)
    for rid,r in records.items():
        lat,lon=r.get('latitude'),r.get('longitude');near=[]
        try:
            latf,lonf=float(lat),float(lon)
            for oid,o in records.items():
                if oid==rid:continue
                try:
                    dx=(float(o['longitude'])-lonf)*111320*math.cos(math.radians(latf));dy=(float(o['latitude'])-latf)*111320
                    if math.hypot(dx,dy)<12:near.append(oid)
                except (ValueError,TypeError,KeyError):pass
        except (ValueError,TypeError):pass
        review.append(dict(id=rid,decision='pending',privacy_checked='',coordinates_checked='',duplicate_checked='',consent_checked='',review_note=''))
        photos=''.join(f'<a href="{esc(p)}"><img src="{esc(p)}" loading="lazy" alt="Survey photo"></a>' for p in images[rid]); fields=''.join(f'<dt>{esc(k)}</dt><dd>{esc(v)}</dd>' for k,v in r.items() if k not in {'photo_files','id'})
        sections.append(f'<article><h2>{esc(rid)}</h2><p>Possible nearby observations (within ~12 m): {esc(", ".join(near) or "none")}</p><div>{photos}</div><dl>{fields}</dl></article>')
    write_csv(out/'review.csv',['id','decision','privacy_checked','coordinates_checked','duplicate_checked','consent_checked','review_note'],review)
    (out/'review.html').write_text('<!doctype html><meta charset="utf-8"><title>PRIVATE OpenRest review</title><style>body{font:16px system-ui;max-width:1000px;margin:25px auto;padding:15px}article{border:1px solid #ccc;padding:15px;margin:15px 0}img{max-width:30%;max-height:220px;margin:5px}dl{display:grid;grid-template-columns:220px 1fr;gap:5px}dd{margin:0;overflow-wrap:anywhere}</style><h1>PRIVATE review — never publish this folder</h1><p>Compare photos and records. Edit review.csv: decision=approved only if free public access, consent, coordinates, duplicates, privacy and all attributes are checked. Enter yes in all four check columns. Reject or leave pending otherwise. Do not publish private notes/photos. Nearby flags are candidates only.</p>'+''.join(sections),encoding='utf-8')
    print(f'{len(records)} observations prepared in {out}. Keep this directory PRIVATE.')
def release(rows,out):
    unique={}
    for r in rows:
        c=clean(r)
        if c['id'] in unique and unique[c['id']]!=c:fail(f'Conflicting duplicate {c["id"]}')
        unique[c['id']]=c
    rows=sorted(unique.values(),key=lambda r:r['id']);out.mkdir(parents=True,exist_ok=True)
    meta={'title':'OpenRest Japan — approved public resting-place observations','release_date':dt.date.today().isoformat(),'license':LICENSE,'attribution':'OpenRest Japan / Rashed Lab','records':rows}
    write_json(out/'openrest.json',meta);write_csv(out/'openrest.csv',FIELDS,rows)
    write_json(out/'openrest.geojson',{'type':'FeatureCollection','license':LICENSE,'features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[r['longitude'],r['latitude']]},'properties':{k:v for k,v in r.items() if k not in {'latitude','longitude'}}} for r in rows]})
    print(f'{len(rows)} approved public records written to {out}. Only these three files belong on the public site.')
def publish(folder,out,existing=None):
    rs={r['id']:r for r in json.loads((folder/'private_records.json').read_text())}; approved=[];seen=set()
    for row in read_csv(folder/'review.csv'):
        rid=row['id']
        if rid not in rs or rid in seen:fail(f'Unknown or repeated review ID {rid}')
        seen.add(rid)
        if row['decision'].strip().lower()!='approved':continue
        if any(row.get(k,'').strip().lower()!='yes' for k in ['privacy_checked','coordinates_checked','duplicate_checked','consent_checked']):fail(f'Missing review confirmations: {rid}')
        r=rs[rid]
        if not r.get('consent_at') or not r.get('consent_version'):fail(f'Missing consent: {rid}')
        approved.append(r)
    if existing:
        old=json.loads(existing.read_text())['records']; approved=old+approved
    release(approved,out)
def main():
    p=argparse.ArgumentParser(description=__doc__);sp=p.add_subparsers(dest='cmd',required=True)
    a=sp.add_parser('prepare');a.add_argument('--out',required=True,type=Path);a.add_argument('zips',nargs='+',type=Path)
    a=sp.add_parser('publish');a.add_argument('--review',required=True,type=Path);a.add_argument('--out',required=True,type=Path);a.add_argument('--existing',type=Path,help='Prior public JSON to preserve earlier releases (review duplicates across releases manually)')
    a=sp.add_parser('approved-csv');a.add_argument('csv',type=Path);a.add_argument('--out',required=True,type=Path)
    args=p.parse_args()
    if args.cmd=='prepare':prepare(args.zips,args.out)
    elif args.cmd=='publish':publish(args.review,args.out,args.existing)
    else:
        rows=read_csv(args.csv)
        if any(r.get('verification_status')!='approved' for r in rows):fail('Only already approved database exports are accepted')
        release(rows,args.out)
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError,zipfile.BadZipFile) as e:sys.exit(f'ERROR: {e}')
