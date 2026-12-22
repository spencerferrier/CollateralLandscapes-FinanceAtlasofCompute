"""Second pass: gives every company one place, points every line end at a campus or a company, and checks the result."""
import json,math,re,sys
D=json.load(open(sys.argv[1])); OUT=sys.argv[2]
HUB={'ny':['New York',945,292],'bay':['Bay Area',-4,345],'jp':['Japan',-16,205],'ap':['Asia and Australia',-16,480],'eu':['Europe',1018,112],'gulf':['Gulf states',1026,430],'ca':['Canada',455,-14],'mkt':['Investors with no single place',655,584]}
def hub(h):
    h=h or ''
    if h in('New York, NY','New York area','Greenwich, CT','Livingston, NJ'): return 'ny'
    if re.search(r'(San Francisco|Menlo Park|Redwood City|Santa Clara|Palo Alto|Mountain View), CA',h): return 'bay'
    if h=='Japan': return 'jp'
    if h in('Singapore','Australia'): return 'ap'
    if h in('United Kingdom','France','Germany','Switzerland','Sweden','Netherlands'): return 'eu'
    if h in('United Arab Emirates','Qatar','Kuwait','Saudi Arabia'): return 'gulf'
    if h=='Canada': return 'ca'
REG={'jp':'jp','ap':'ap','eu':'eu','gulf':'gulf','ca':'ca'}
E=D['E']; idx={}
SHORT={'BlackRock and Global Infrastructure Partners':'BlackRock and GIP','AI Infrastructure Partnership (BlackRock, GIP, MGX, Microsoft, Nvidia)':'AI Infrastructure Partnership','U.S. Department of Energy, Office of Energy Dominance Financing':'U.S. Department of Energy','Mitsubishi UFJ Financial Group':'MUFG','Sumitomo Mitsui Banking Corp':'SMBC','Brookfield (Brookfield Asset Management and Brookfield Infrastructure)':'Brookfield','Investment-grade bond index funds, ETFs and insurers':'Investment-grade bond funds','Public bond and loan buyers (insurers, pension funds, asset managers, banks)':'Public bond and loan buyers','Knighthead Capital Management':'Knighthead','Eagle Point Credit Management':'Eagle Point','Doña Ana County, NM':'Doña Ana County'}
ents=[]
def add(k,n,g,d,h,xy=None,hb=None,pl=0):
    if k in idx: return idx[k]
    idx[k]=len(ents); ents.append(dict(n=n,s=SHORT.get(n,re.sub(r'\s*\(.*\)$','',n)),g=g,d=d,h=h,xy=xy,b=hb,pl=pl)); return idx[k]
GG={'Public body or customers':'pub'}
for k,e in E.items():
    b=hub(e['h']); add(k,e['n'].replace('Group N.V','Group').replace('Banking Corp','Banking Corporation') if 'Banking' not in e['n'] else 'Sumitomo Mitsui Banking Corporation',GG.get(e['g'],e['g'] or 'cap'),e['d'],e['h'],None if b else e['xy'],b)
ents[idx['smbc']]['s']='SMBC'
SAME={'WULF Compute LLC (TeraWulf, Lake Mariner)':'TeraWulf Lake Mariner (Somerset, NY)','Cipher Compute LLC (Barber Lake notes issuer)':'Cipher Barber Lake (near Colorado City, TX)','Nscale Ward County Borrower SPV, LLC':'Nscale Ward County campus, TX','Galaxy Helios first-phase borrower':'Galaxy Helios (Dickens County, TX)','Flash Compute LLC (TeraWulf and Fluidstack venture)':'TeraWulf and Fluidstack venture (Abernathy, TX)','APLD ComputeCo 4 LLC (Applied Digital, Delta Forge 1)':'Applied Digital Delta Forge 1','GI Partners (company level)':'GI Partners'}
SITE={'TeraWulf Lake Mariner (Somerset, NY)','Cipher Barber Lake (near Colorado City, TX)','Nscale Ward County campus, TX','Galaxy Helios (Dickens County, TX)','TeraWulf and Fluidstack venture (Abernathy, TX)','Applied Digital Delta Forge 1','Crusoe AI factory campus for Microsoft (Abilene, Texas)','Calvert Cliffs Nuclear Power Plant (Lusby, Md.)'}
MKT=('Public bond','BREIT','Investors in','High-yield','Investment-grade','AI XPV','Broadcom chip','xAI chip')
FIX={'Figure AI':'bay','Crusoe':'bay','GI Partners':'bay','HSBC':'eu','Nordic high-yield bond buyers':'eu','TensorWave':None}
def norm(z,l):
    if 'c' in z: return ['c',z['c'],z.get('via','')]
    if 'e' in z: return ['e',idx[z['e']],'']
    n=SAME.get(z['n'],z['n']); via=z['n'] if n!=z['n'] else ''
    if n in idx: return ['e',idx[n],via]
    if l['v']=='power': return None
    if n in SITE: return ['e',add(n,n,'site','Not in the Compute Atlas campus set; placed at the town its filings or reports name.','',z['p'],None,1),via]
    if n.startswith(MKT): return ['e',add(n,n,'veh' if 'vehicle' in n else 'inv','Many holders, or no published place.','',None,'mkt'),via]
    if n in FIX: return ['e',add(n,n,'cap' if n in('GI Partners','HSBC','Nordic high-yield bond buyers') else 'neo','','',None if FIX[n] else z['p'],FIX[n]),via]
    g='pub' if 'customers' in n else 'cap'
    if n.startswith('CalPERS'): return ['e',add(n,n,'cap','Public pension fund.','Sacramento, CA',[62,268]),via]
    return ['e',add(n,n,g,'Utility customers, drawn in the territory that serves them.' if g=='pub' else ('Aircraft and turbine maker.' if 'Boom' in n else ''),'' ,z['p']),via]
BUY={'GIP and EQT':['blackrock and gip','eqt'],'Blackstone Inf':['blackstone'],'CPP Inv':['cpp investments','blackrock and gip'],'Brookfield buys':['brookfield'],'Alphabet':['google'],'KKR and PSP':['kkr','psp investments'],'Amazon buys':['amazon']}
seen={}; L=[]
def pname(l):
    n=re.sub(r'^.*?: ','',l['d']); return n[0].upper()+n[1:]
for l in D['L']:
    if l['v']=='power':
        if l['k']=='buyout':
            t=next(v for k,v in BUY.items() if l['d'].startswith(k)); i=seen.get(l['d'],0); seen[l['d']]=i+1; a=['e',idx[t[i]],'']
            tn=re.sub(r'\s*\(.*','',l['x']['Target']); b=['e',add('tgt:'+tn,tn,'pow','Bought, or partly bought: '+l['d'][0].lower()+l['d'][1:]+'.' if 0 else 'A grid or power company bought, or partly bought, by the investors shown.','',l['b']['p']),'']
            if 'txnm energy' in tn.lower(): b=['e',idx['txnm energy'],'']
        else:
            a=norm(l['a'],l); p=l['b']['p']; b=['e',add('plant:%s'%p,pname(l),'plant',l['b']['n'],'',p),'']
            if a is None: a=['e',idx['google' if 'Google' in l['a']['n'] else 'meta'],'']
        l['x'].pop('_t',0)
    else: a,b=norm(l['a'],l),norm(l['b'],l)
    if a[:2]==b[:2]: continue
    o={k:l[k] for k in('v','k','d','am','ba','st','cf','nt','s') if l.get(k)}; o['a'],o['b']=a,b
    for k in('lp','cls','w','th','x','ro'):
        if l.get(k): o[k]=l[k]
    L.append(o)
# rafts: busiest company in the middle
deg=[0]*len(ents)
for l in L:
    for z in(l['a'],l['b']):
        if z[0]=='e': deg[z[1]]+=1
for h,(nm,cx,cy) in HUB.items():
    m=sorted([i for i,e in enumerate(ents) if e['b']==h],key=lambda i:-deg[i]); sp=9.5; pts=[]
    for q in range(-6,7):
        for r in range(-6,7): pts.append((sp*(q+r/2),sp*r*.866))
    pts.sort(key=lambda p:(round(math.hypot(p[0],p[1]*1.02),2),p)); R=0
    for i,p in zip(m,pts): ents[i]['xy']=[round(cx+p[0],1),round(cy+p[1],1)]; R=max(R,math.hypot(*p))
    HUB[h]=[nm,cx,cy,round(R+8,1),len(m)]
# headquarters in one city: nudge apart
for e in ents:
    if not e['b'] and e['h']=='Dallas, TX' and e['g'] in('dev','neo'): e['xy']=[493,446]
fx=[i for i,e in enumerate(ents) if not e['b'] and e['g'] not in('site','plant','pub')]
for _ in range(60):
    for i in fx:
        for j in fx:
            if i<j:
                a,b=ents[i]['xy'],ents[j]['xy']; d=math.dist(a,b)
                if d<5:
                    ux,uy=((a[0]-b[0])/d,(a[1]-b[1])/d) if d>.01 else (math.cos(i),math.sin(i)); k=(5-d)/2; ents[i]['xy']=[a[0]+ux*k,a[1]+uy*k]; ents[j]['xy']=[b[0]-ux*k,b[1]-uy*k]
for e in ents: e['xy']=[round(e['xy'][0],1),round(e['xy'][1],1)]
# breaks: a place for the ones the plate lists without a map point
RP={'Ohio paused':[728,262],'14 Ohio':[722,268],'Texas froze':[462,492],'Texas halted':[470,500],'Amazon withdrew':[858,293]}
for r in D['RU']:
    if not r['xy']:
        for k,p in RP.items():
            if r['n'].startswith(k): r['xy']=p
    if r['c'] is None and not r['e'] and not r['xy']:
        for k,n in (('Pure DC','eu'),('Firmus','ap'),('AirTrunk','ap'),('Microsoft left','eu')):
            if r['n'].startswith(k): r['xy']=[HUB[n][1],HUB[n][2]+HUB[n][3]+5]
        if r['n'].startswith('Crusoe'): r['e']='Crusoe'
        if r['n'].startswith('Banks wavered'): r['e']=next(k for k in idx if k.startswith('Broadcom chip'))
        if r['n'].startswith('Microsoft declined'): r['e']='Nscale Ward County campus, TX'
    r['e']=idx.get(r['e']) if r['e'] else None
    assert r['xy'] or r['c'] is not None or r['e'] is not None,r['n']
# starred debt sites
for d in D['DB']:
    d['e']=None
    for k,n in (('Galaxy Helios','Galaxy Helios (Dickens County, TX)'),('TeraWulf Lake','TeraWulf Lake Mariner (Somerset, NY)'),('Cipher Barber','Cipher Barber Lake (near Colorado City, TX)'),('TeraWulf and','TeraWulf and Fluidstack venture (Abernathy, TX)'),('Nscale Ward','Nscale Ward County campus, TX')):
        if d['d'].startswith(k): d['e']=idx.get(n)
    if d['e'] is None and not d['c']:
        w=re.match(r'(CoreWeave|Lambda|Nscale|QTS|CloudHQ|Aligned|CyrusOne|Amazon|Oracle|Alphabet|Meta)',d['d'])
        if w: d['e']=idx[{'qts':'qts data centers','aligned':'aligned data centers','alphabet':'google'}.get(w[1].lower(),w[1].lower())]; d['co']=1
    assert d['c'] or d['e'] is not None,d['d']
D['L'],D['E'],D['H']=L,ents,HUB
D['asof']={'lenders':'Dec. 9','owners':'Dec. 11','debt':'Nov. 23','public':'Nov. 23','abroad':'Nov. 24','utilities':'Nov. 24','capacity':'Nov. 24','tariffs':'Nov. 24','power':'Nov. 24','onsite':'Nov. 25','tangle':'Nov. 23','loops':'Nov. 26','breaks':'Nov. 26','risk':'Nov. 26'}
D['DB']=[{k:v for k,v in d.items() if v not in(None,'',[]) or k=='c'} for d in D['DB']]
# which lines repeat across views (for company profiles and the Tangle)
seen=set()
for l in L:
    k=(l['k'],tuple(l['a'][:2]),tuple(l['b'][:2]),l['d']); k2=(l['d'],tuple(l['a'][:2]),tuple(l['b'][:2]))
    m=re.search(r'\$([\d.]+)B',l.get('am','') ); k3=(l['k'],tuple(l['a'][:2]),tuple(l['b'][:2]),round(float(m[1]),1)) if m and l['v']!='risk' else None
    k3=k3 and ('own' if k3[0] in('own','invest_back','buyout') else k3[0],)+k3[1:]
    if k2 in seen or (k3 and k3 in seen): l['dup']=1
    seen.add(k2); k3 and seen.add(k3)
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
def rows(k,v): # one record per line, so a change in one record is one line in the history
    if isinstance(v,list): return J(k)+':[\n'+',\n'.join(J(x) for x in v)+'\n]'
    if isinstance(v,dict): return J(k)+':{\n'+',\n'.join(J(a)+':'+J(b) for a,b in v.items())+'\n}'
    return J(k)+':'+J(v)
with open(OUT,'w',encoding='utf-8') as fh: fh.write('{\n'+',\n'.join(rows(k,v) for k,v in D.items())+'\n}\n')
from collections import Counter
print('lines',len(L),Counter((l['v'],l['k']) for l in L)); print('ents',len(ents),{k:v[4] for k,v in HUB.items()},'dups',sum(1 for l in L if l.get('dup')))
print('no-line ents',[ents[i]['n'] for i in range(len(ents)) if not deg[i]]); print('SB',len(D['SB']),sum(map(len,D['SB']))); print(Counter(c['k'] for c in D['C'])); print(sorted({r['k'] for r in D['RU']}),{r['st'] for r in D['RU']}); print({(o['oc'],o['f']) for o in D['OS']}); print({d['k'] for d in D['DB']}); print(D['LP']['2']['n'],[a['z'] for a in D['LP']['2']['arcs']]); print({p['k'] for p in D['PU']})
print([ (e['n'],e['xy']) for e in ents if e['g'] in('site','plant')][:40]); print(len(open(OUT).read()))
