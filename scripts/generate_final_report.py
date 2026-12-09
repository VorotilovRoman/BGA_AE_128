"""Reproduce fixed-profile analytics from published CSVs; standard library only."""
import argparse
import csv
import math
import hashlib
import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'docs' / 'Итог исследования'
NAMES = ('L32_f1', 'L128_f1', 'L32_f2', 'L128_f2')
KEYS = ('object_tp','object_fp','object_fn','pixel_tp','pixel_fp','pixel_fn')
METRICS = ('precision','recall','f1','f2','dice','iou','fp_per_image')
PAIRS = ((0,1),(2,3),(0,2),(1,3))
BINS = (0,100,500,1000,5000,10000,math.inf)
COLORS = ('#0072B2','#D55E00','#009E73','#CC79A7')

def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def require(ok, message):
    if not ok:
        raise ValueError(message)

def close(a,b):
    return math.isclose(float(a),float(b),rel_tol=0,abs_tol=1e-9)

def metrics(s,n):
    t,p,f,pt,pp,pf=s
    return (t/(t+p),t/(t+f),2*t/(2*t+p+f),5*t/(5*t+p+4*f),
            2*pt/(2*pt+pp+pf),pt/(pt+pp+pf),p/n)

def analyze(m,c,o):
    require([r['profile'] for r in m]==list(NAMES),'Unexpected profiles/order')
    require(len(c)==460 and len(o)==2293,'Unexpected row counts')
    paths=sorted(r['image'] for r in c if r['profile']==NAMES[0])
    require(len(set(paths))==115,'Expected 115 unique images')
    truth=[]; arrays=[]; sizes=[]; errors=[]
    for n,mr in zip(NAMES,m):
        rows=[r for r in c if r['profile']==n]
        objs=[r for r in o if r['profile']==n]
        lookup={r['image']:r for r in rows}
        require(len(rows)==len(lookup)==115 and set(lookup)==set(paths),'Image mismatch '+n)
        require(all(r['status']=='ok' and r['split']=='val' for r in rows),'Invalid case '+n)
        require(mr['eligible']=='True' and mr['split']=='val' and
                all(int(mr[k])==115 for k in ('expected','checked','known')) and
                all(int(mr[k])==0 for k in ('errors','rejected')),'Invalid metrics '+n)
        count=Counter((r['image'],r['outcome']) for r in objs)
        require(all(r['image'] in lookup and r['outcome'] in ('TP','FP','FN')
                    and int(r['area_px'])>0 for r in objs),'Invalid object '+n)
        for r in rows:
            require(all(int(r[k])>=0 for k in KEYS),'Negative counts')
            require(all(count[r['image'],k]==int(r['object_'+k.lower()])
                        for k in ('TP','FP','FN')),'Object/case mismatch '+n)
        refs=[r for r in objs if r['outcome']!='FP']
        tm={(r['image'],r['reference']):r for r in refs}
        require(len(refs)==len(tm)==430,'Duplicate or missing reference '+n)
        if truth:
            require(tm.keys()==truth[0].keys() and all(
                tm[k]['area_px']==truth[0][k]['area_px'] for k in tm),'Reference mismatch')
        truth.append(tm)
        arr=[tuple(int(lookup[p][k]) for k in KEYS) for p in paths]
        arrays.append(arr)
        sums=tuple(map(sum,zip(*arr)))
        require(sums[:3]==tuple(int(mr[k]) for k in ('tp','fp','fn')),'Aggregate mismatch')
        require(all(close(v,mr[k]) for k,v in zip(METRICS,metrics(sums,115))),'Metric mismatch')
        require(sums[3]+sums[5]==int(mr['truth_pixels']) and
                sum(int(r['truth_outside_roi']) for r in rows)==int(mr['roi_missed_pixels']),
                'Pixel/ROI mismatch')
        for low,high in zip(BINS,BINS[1:]):
            b=Counter(r['outcome'] for r in objs if low<=int(r['area_px'])<high)
            total=b['TP']+b['FN']
            sizes.append(dict(profile=n,area_low=low,area_high=high,truth=total,
                tp=b['TP'],fn=b['FN'],fp_predicted_area=b['FP'],
                recall=b['TP']/total if total else ''))
        delta=[r[4]-r[5] for r in arr]
        errors.append(dict(profile=n,images=115,no_tp=sum(r[0]==0 for r in arr),
            no_fp=sum(r[1]==0 for r in arr),no_fn=sum(r[2]==0 for r in arr),
            perfect=sum(r[1]==r[2]==0 for r in arr),mean_area_bias_px=sum(delta)/115,
            mae_area_px=sum(map(abs,delta))/115,
            rmse_area_px=math.sqrt(sum(x*x for x in delta)/115)))
    paired=[]
    for a,b in combinations(range(4),2):
        count=Counter((truth[a][k]['outcome']=='TP',truth[b][k]['outcome']=='TP')
                      for k in truth[a])
        paired.append(dict(a=NAMES[a],b=NAMES[b],both=count[True,True],
            only_a=count[True,False],only_b=count[False,True],neither=count[False,False]))
    state=20261210
    samples=[[[] for _ in METRICS] for _ in NAMES]
    deltas=[[[] for _ in METRICS] for _ in PAIRS]
    for _ in range(10000):
        counts=[0]*115
        for _ in range(115):
            state=(1664525*state+1013904223)&0xffffffff
            counts[(state*115)>>32]+=1
        values=[metrics(tuple(sum(w*r[k] for w,r in zip(counts,arr))
                              for k in range(6)),115) for arr in arrays]
        for j,v in enumerate(values):
            for k,x in enumerate(v): samples[j][k].append(x)
        for j,(a,b) in enumerate(PAIRS):
            for k in range(len(METRICS)): deltas[j][k].append(values[b][k]-values[a][k])
    def interval(v):
        v.sort()
        return dict(low=v[249],high=v[9749])
    ci=[dict(profile=n,metric=k,estimate=float(m[j][k]),**interval(samples[j][i]))
        for j,n in enumerate(NAMES) for i,k in enumerate(METRICS)]
    contrasts=[dict(comparison=NAMES[b]+' minus '+NAMES[a],metric=k,
        estimate=float(m[b][k])-float(m[a][k]),**interval(deltas[j][i]))
        for j,(a,b) in enumerate(PAIRS) for i,k in enumerate(METRICS)]
    return {'bootstrap_ci.csv':ci,'bootstrap_deltas.csv':contrasts,
            'size_recall.csv':sizes,'image_error_summary.csv':errors,'paired_objects.csv':paired}

def compare(rows, path):
    old=read(path)
    require(len(old)==len(rows),'Published row count mismatch: '+path.name)
    for i,(a,b) in enumerate(zip(rows,old)):
        require(set(a)==set(b),'Published schema mismatch: '+path.name)
        for k,v in a.items():
            ok=(str(v)==b[k]) if not isinstance(v,(int,float)) else close(v,b[k])
            if isinstance(v,float) and math.isinf(v): ok=b[k]=='inf'
            require(ok,f'{path.name}:{i+2}:{k}: {v} != {b[k]}')

def write(path,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)

def svg(title,body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="900" height="500" '
            'viewBox="0 0 900 500"><rect width="100%" height="100%" fill="white"/>'
            '<g font-family="Arial,sans-serif" font-size="14" fill="#222">'
            f'<text x="450" y="30" text-anchor="middle" font-size="20" font-weight="bold">{escape(title)}</text>'
            +body+'</g></svg>')

def text(x,y,s,anchor='middle'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}">{escape(str(s))}</text>'

def line(x,y,xx,yy,color='#ddd',width=1):
    return f'<line x1="{x}" y1="{y}" x2="{xx}" y2="{yy}" stroke="{color}" stroke-width="{width}"/>'

def chart_grid():
    return ''.join(line(75,400-3.4*i,700,400-3.4*i)+text(65,405-3.4*i,i,'end')
                   for i in range(0,101,20))

def legend():
    return ''.join(f'<rect x="725" y="{64+25*i}" width="13" height="13" fill="{COLORS[i]}"/>'
                   +text(745,75+25*i,n,'start') for i,n in enumerate(NAMES))

def figures(m,tables):
    body=chart_grid()+legend()
    for i,k in enumerate(METRICS[:-1]):
        x=100+i*102
        for j,r in enumerate(m):
            h=340*float(r[k])
            body+=f'<rect x="{x+j*18}" y="{400-h}" width="16" height="{h}" fill="{COLORS[j]}"/>'
        body+=text(x+32,424,k)
    result={'final_metrics.svg':svg('Final segmentation metrics (%)',body)}
    body=chart_grid()+legend()
    rows=tables['size_recall.csv']
    for i,label in enumerate(('0–99','100–499','500–999','1000–4999','5000–9999','≥10000')):
        body+=text(90+i*118,424,label)+text(90+i*118,443,'n='+str(rows[i]['truth']))
    for j,n in enumerate(NAMES):
        pts=[(90+i*118,400-340*r['recall']) for i,r in enumerate(
             [r for r in rows if r['profile']==n])]
        body+=f'<polyline points="{" ".join(f"{x},{y}" for x,y in pts)}" stroke="{COLORS[j]}" stroke-width="2.5" fill="none"/>'
        for x,y in pts: body+=f'<circle cx="{x}" cy="{y}" r="4" fill="{COLORS[j]}"/>'
    body+=text(390,478,'Reference void area (source-image px²); recall (%)')
    result['size_recall.svg']=svg('Detection recall by void area',body)
    body=''
    x=lambda v:155+(v-.55)*2400
    for v in range(55,81,5):
        body+=line(x(v/100),60,x(v/100),400)+text(x(v/100),423,str(v)+'%')
    for j,n in enumerate(NAMES):
        for k,metric in enumerate(('f1','f2')):
            r=next(r for r in tables['bootstrap_ci.csv'] if r['profile']==n and r['metric']==metric)
            y=80+j*82+k*27
            body+=text(140,y+4,n+' '+metric.upper(),'end')
            body+=line(x(r['low']),y,x(r['high']),y,COLORS[j],2.5)
            for v in (r['low'],r['high']): body+=line(x(v),y-5,x(v),y+5,COLORS[j])
            body+=f'<circle cx="{x(r["estimate"])}" cy="{y}" r="4" fill="{COLORS[j]}"/>'
    body+=text(450,465,'Paired image bootstrap, 10 000 replicates')
    result['bootstrap_ci.svg']=svg('Final profiles: 95% bootstrap intervals',body)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=ROOT/'experiments'/'report_evidence')
    p.add_argument('--output',type=Path,default=ROOT/'report_reproduced')
    p.add_argument('--check',action='store_true',help='Compare all five tables with published results; write nothing')
    args=p.parse_args()
    paths=[args.source/n for n in ('profile_metrics.csv','profile_cases.csv','profile_objects.csv')]
    m,c,o=map(read,paths)
    tables=analyze(m,c,o)
    for name,rows in tables.items(): compare(rows,REPORT/name)
    if not args.check:
        args.output.mkdir(parents=True,exist_ok=False)
        for name,rows in tables.items(): write(args.output/name,rows)
        for name,data in figures(m,tables).items(): (args.output/name).write_text(data,encoding='utf-8')
        (args.output/'provenance.json').write_text(json.dumps({
            'sources':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
            'bootstrap_replicates':10000,'seed':20261210,'rows':{k:len(v) for k,v in tables.items()}
            },indent=2),encoding='utf-8')
    print('PASS: 460 cases, 2293 objects, 5 published tables reproduced')

if __name__=='__main__':
    main()
