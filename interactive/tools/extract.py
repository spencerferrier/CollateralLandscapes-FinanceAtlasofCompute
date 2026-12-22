"""Reads the 14 published plates and writes data/atlas.json. Nothing is typed in by hand: every record comes from a plate."""
import re,html,json,sys,math
from collections import defaultdict,OrderedDict
P=sys.argv[1]; OUT=sys.argv[2]
raw={f:open(f'{P}/finance-atlas-plate-F-{f}.html',encoding='utf-8').read() for f in '1-0 1-1 1-2 1-3 1-4 2-0 2-1 2-2 2-3 2-4 3-0 3-1 3-2 3-3'.split()}
U=html.unescape
def grp(f,gid):
    s=raw[f]; i=s.find(f'<g id="{gid}"'); assert i>=0,(f,gid); d=0
    for m in re.finditer(r'<g\b[^>]*?(/?)>|</g>',s[i:]):
        if m[0]=='</g>': d-=1
        elif m[1]!='/': d+=1
        if d==0: return s[i:i+m.end()]
def leaves(f,g):
    for x in re.findall(r'<g\b[^>]*>(?:(?!<g\b).)*?</g>',grp(f,g),re.S):
        t=re.search(r'<title>(.*?)</title>',x,re.S)
        if t: yield x,U(t[1])
def tables(f):
    out=[]
    for t in re.findall(r'<table.*?</table>',raw[f],re.S):
        rows=[[c.strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',r,re.S)] for r in re.findall(r'<tr.*?</tr>',t,re.S)]
        out.append(rows)
    return out
strip=lambda c:U(re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',c))).strip()
def two(c): # bold line and small note
    p=re.split(r'<br>\s*<i>',c,maxsplit=1); return strip(p[0]),strip(p[1]) if len(p)>1 else ''
SRC=OrderedDict()
def srcs(c):
    o=[]
    for h,t in re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>',c): o.append(SRC.setdefault((strip(t),U(h)),len(SRC)))
    return o
def pos(x):
    m=re.search(r'cx="([\d.]+)" cy="([\d.]+)"',x)
    if m: return float(m[1]),float(m[2])
    m=re.search(r'<rect x="([\d.-]+)" y="([\d.-]+)" width="([\d.]+)" height="([\d.]+)"',x)
    if m: return float(m[1])+float(m[3])/2,float(m[2])+float(m[4])/2
    m=re.search(r'points="([^"]+)"',x) or re.search(r' d="([^"]+)"',x)
    n=[float(v) for v in re.findall(r'-?\d+\.?\d*',m[1])]; return sum(n[0::2])/len(n[0::2]),sum(n[1::2])/len(n[1::2])
def ends(x):
    n=[float(v) for v in re.findall(r'-?\d+\.?\d*',re.findall(r'<path d="(M[^"]+)"[^>]*stroke="transparent"',x)[0])]; return (n[0],n[1]),(n[-2],n[-1])
# ---------- campuses (F1.1)
C=[]; T11=tables('1-1')[0][1:]
bytitle={}
LT=['user','reit','platform','jv','neocloud','miner','developer']
tab={}
for r in T11: n,pl=two(r[0]); tab[(n,pl)]=r
ltypes=set()
for x,t in leaves('1-1','landlords'):
    k=re.search(r'data-t="([^"]+)"',x)[1]; ltypes.add(k); px=pos(x)
    hit=[(n,p,r) for (n,p),r in tab.items() if t.startswith(n+'. ')]
    hit.sort(key=lambda h:-len(h[0])); same=[h for h in hit if h[0]==hit[0][0]]
    if len(same)>1:
        c=[h for h in same if h[1].split(',')[0].split(' (')[0] in t and re.search(re.escape(strip(h[2][1]).split(' ')[0])+' MW',t)] ; same=c or same
    n,p,r=same[0]; tab.pop((n,p))
    mw=re.match(r'([\d,]+|not[^(]*|)\s*(?:\(([\d,]*)\))?',strip(r[1])); num=lambda s:int(s.replace(',','')) if s and s[0].isdigit() else 0
    C.append(dict(n=n,p=p,x=round(px[0],2),y=round(px[1],2),k=k,mw=num(mw[1]),lv=num(mw[2] or ''),st=strip(r[2]),ll=strip(r[3]),ow=strip(r[5]),tn=strip(r[6]),b=strip(re.sub(r'<a .*','',r[7])).rstrip('; '),s=srcs(r[7])))
print('campuses',len(C),'left',len(tab),ltypes)
def near(p,tol=2.6):
    b=min(range(len(C)),key=lambda i:math.dist(p,(C[i]['x'],C[i]['y']))); return b if math.dist(p,(C[b]['x'],C[b]['y']))<tol else None
CN={}
for i,c in enumerate(C): CN.setdefault(c['n']+' ('+c['p']+')',i)
def campus(name):
    if name in CN: return CN[name]
    b=re.sub(r' \([^()]*(?:\([^()]*\))?[^()]*\)$','',name)
    for k,i in CN.items():
        if C[i]['n']==b or C[i]['n']==name: return i
# ---------- companies
E=OrderedDict()
SEG={'capital':'cap','ai lab':'lab','hyperscaler':'hyp','developer or landlord':'dev','neocloud or converted miner':'neo','neocloud or chip vehicle':'neo','power company':'pow','chips':'chip','chipmaker':'chip','lender':'cap','bank':'cap','power and grid':'pow'}
AL={'amazon':'amazon','aws':'amazon','google':'google','alphabet':'google','xai':'xai','xai / spacex':'xai','mitsubishi ufj financial group':'mufg','mufg':'mufg','sumitomo mitsui banking':'smbc','smbc':'smbc','gip':'blackrock and gip','blackrock':'blackrock and gip','blackrock and global infrastructure partners':'blackrock and gip','jpmorgan':'jpmorgan chase','apollo':'apollo global management','blue owl':'blue owl capital','qts':'qts data centers','aligned':'aligned data centers','softbank':'softbank group','vantage':'vantage data centers','constellation':'constellation energy','carlyle':'carlyle','calpers':'calpers'}
def key(n):
    b=re.sub(r'\s*\(.*$','',n).strip().rstrip('.').lower().replace('&','and'); b=re.sub(r',? (inc|llc|plc|corp|co)\.?$','',b); return AL.get(b,b)
def ent(n,seg=None,desc='',xy=None,home=''):
    k=key(n)
    if k not in E: E[k]=dict(n=re.sub(r'\s*\(incl\..*?\)$','',n).rstrip('.'),g=seg or '',d='',xy=None,h='')
    e=E[k]
    if seg and not e['g']: e['g']=seg
    if desc and len(desc)>len(e['d']): e['d']=desc
    if xy and not e['xy']: e['xy']=xy
    if home and not e['h']: e['h']=home
    return k
for f in ('1-0','1-4','3-0'):
    for x,t in leaves(f,'entities'):
        m=re.match(r"(.*?)\. (Capital|AI lab|Hyperscaler|Developer or landlord|Neocloud or converted miner|Power company|Chips|[A-Z][a-z ]+); (headquarters, |foreign: |legal shell[^,]*, ?)([^.]*(?:\. ?Louis[^.]*)?)\.\s*(.*)$",t)
        if not m: print('ENT?',f,t[:110]); continue
        ent(m[1],SEG.get(m[2].lower(),m[2]),m[5],pos(x),m[4])
for x,t in leaves('3-1','nodes'):
    m=re.match(r"(.*) \(([^;()]+); (.*)\)\. On loops? ",t)
    if not m: print('NODE?',t[:120]); continue
    loc=m[3].replace('headquarters, ','').replace('foreign: ',''); 
    if 'shell' in loc or 'no single' in loc or 'box' in loc: print('  loop special',m[1],'|',m[2],'|',loc); 
    ent(m[1],SEG.get(m[2].lower(),m[2]),'',pos(x),loc)
for x,t in leaves('2-3','buyers'):
    m=re.match(r'(.*), headquarters (.*)$',t)
    if m: ent(m[1],'','',pos(x),m[2])
    else:
        m=re.match(r'(.*) \((\w+)\)$',t); ent(m[1],'cap','',pos(x),m[2])
L=[] # lines
def parties(s,A,B,f):
    """Splits 'X to Y' using the names already known."""
    c=[m.start() for m in re.finditer(' to ',s)]
    best=None
    for i in c:
        a,b=s[:i],s[i+4:]; sc=(key(a) in E)*2+(key(b) in E)*1+(campus(b) is not None)+(campus(a) is not None)
        if best is None or sc>best[0]: best=(sc,a,b)
    return best[1],best[2]
unk=defaultdict(int)
VIA={}
def node(name,p,f):
    if name in VIA: return dict(c=VIA[name],via=name)
    k=key(name)
    i=campus(name)
    if i is not None: return dict(c=i)
    if k in E and (E[k]['xy'] and E[k]['g']!='shell'): return dict(e=k)
    i=near(p)
    if i is not None: VIA[name]=i; return dict(c=i,via=name)
    unk[(f,name,tuple(round(v) for v in p))]+=1
    return dict(p=[round(p[0],1),round(p[1],1)],n=name)
KIND={'Loan or bond':'lend','Ownership stake':'own','Securitization':'sec'}
def dealsrc(f):
    d={}
    for t in tables(f):
        h=[strip(c) for c in t[0]]
        if 'Sources' in h and h[0] in('Deal','New deal record'):
            for r in t[1:]:
                n,note=two(r[0]); d[n]=dict(note=note,s=srcs(r[-1]),r=[strip(c) for c in r])
    return d
def money(t):
    m=re.search(r'\$([\d.,]+)(B|M)',t); return round(float(m[1].replace(',',''))*(1 if m[2]=='B' else .001),3) if m else 0
def tail(s,k,stop=('Status:','Confidence:','Line not weighted','Term:','Value:','Money:','What the lenders','Secured on:','Drawn')):
    i=s.find(k)
    if i<0: return ''
    r=s[i+len(k):]; c=[r.find(z) for z in stop if r.find(z)>0]; return r[:min(c)].strip().rstrip('.') if c else r.strip().rstrip('.')
for f,v in (('1-0','lenders'),('1-4','abroad')):
    D=dealsrc(f)
    for x,t in leaves(f,'edges'):
        thr=''; m=re.match(r'Through ([^.]*?), (owned by [^.]*|[^.]*)\. (?=(Loan|Owner|Secur|Lease|Vendor|Guar|Stake|Co|Long|Chip))',t)
        if m: thr=m[0].strip(); t=t[m.end():]
        kd,rest=t.split(': ',1); dn=next((n for n in sorted(D,key=len,reverse=True) if '. '+n+'. ' in rest),None)
        if not dn: print('DEAL?',f,t[:200]); continue
        a,b=parties(rest[:rest.index('. '+dn+'. ')],0,0,f); after=rest[rest.index('. '+dn+'. ')+len(dn)+4:]
        A,B=ends(x); am=re.match(r'(.*?)\s*\((.*?)\)\.',after)
        L.append(dict(v=v,k=KIND.get(kd,kd),a=node(a,A,f),b=node(b,B,f),d=dn,am=am[1] if am else after.split('.')[0],ba=am[2] if am else '',st=tail(after,'Status:'),cf=tail(after,'Confidence:').split('.')[0],nt=D[dn]['note'],s=D[dn]['s'],th=thr,w=round(float(re.findall(r'stroke-width="([\d.]+)"',x)[0]),2)))
# loops
rows=tables('3-1'); arcs=rows[0][1:]; lt=rows[1][1:]; LP=OrderedDict()
asrc={}
for r in arcs:
    r2=[strip(c) for c in r]; n,nm=r2[0].split('. ',1); LP.setdefault(int(n),dict(n=nm,arcs=[]))
    LP[int(n)]['arcs'].append(dict(a=r2[2],b=r2[3],t=r2[4],d=r2[5],am=r2[6],ba=r2[7],st=r2[8],cf=r2[9],s=srcs(r[10]),z=r2[1])); asrc[r2[5]]=srcs(r[10])
D31=dealsrc('3-1'); lk={}
LL=list(leaves('3-1','loop-lines'))
for r in lt:
    r=[strip(c) for c in r]; h=[(x,t) for x,t in LL if (': '+r[2]+' to '+r[3]+'. ') in t and r[5] in t] or [(x,t) for x,t in LL if (r[2]+' to '+r[3]+'. ') in t]
    if not h: print('LOOP?',r[:6]); continue
    x,t=h[0]; LL.remove(h[0]); A,B=ends(x)
    k=re.search(r'data-t="([^"]+)"',x)[1]; lk[k]=r[1]
    st=tail(t,'Status:',('Confidence:','On loop'))
    amt=re.search(r'(\$[\d.,]+[BM])[^(]*\(([^)]*)\)',t); info=D31.get(r[5],{})
    L.append(dict(v='loops',k=k,a=node(r[2],A,'3-1'),b=node(r[3],B,'3-1'),d=r[5],am=(amt[1] if amt else ''),ba=(amt[2] if amt else ''),st=st,cf=r[7],nt=info.get('note',''),s=info.get('s') or asrc.get(r[5],[]),lp=[int(z) for z in re.findall(r'\d+',r[4])]))
print('loop kinds',lk)
# power deals
T=tables('2-3'); pd={two(r[0])[0]:r for r in T[0][1:]}; bd={two(r[0])[0]:r for r in T[1][1:]}
for g in ('power-lines','take-lines'):
    for x,t in leaves('2-3',g):
        src=pd if g=='power-lines' else bd; n=next((n for n in sorted(src,key=len,reverse=True) if t.startswith(n)),None)
        if not n: n=next((n for n in sorted({**pd,**bd},key=len,reverse=True) if n in t),None); src={**pd,**bd}
        if not n: print('PWR?',g,t[:160]); continue
        r=src[n]; q=[strip(c) for c in r]; A,B=ends(x); note=two(r[0])[1]
        if n in pd: L.append(dict(v='power',k='ppa',a=node(q[1],B,'2-3'),b=dict(p=[round(A[0],1),round(A[1],1)],n=q[10] or n),d=n,am=q[4],ba=q[3],st=q[13],cf=q[14],nt=note,s=srcs(r[-1]),x=dict(Seller=q[2],Term=q[6],First=q[8],Money=q[12])))
        else: 0 and print('  BO',n[:50],A,B,'|',q[1][:60],'|',q[2][:40]); L.append(dict(v='power',k='buyout',a=dict(p=[round(A[0],1),round(A[1],1)],n=q[1]),b=dict(p=[round(B[0],1),round(B[1],1)],n=q[2]),d=n,am=q[4],ba=q[3],st=q[8],cf=q[9],nt=note,s=srcs(r[-1]),x=dict(Buyers=q[1],Target=q[2],_t=t[:80])))
# risk
RT={}
for r in tables('3-3')[0][1:]: RT.setdefault((strip(r[1]).split(' (the company')[0],strip(r[2])),r)
rr=tables('3-3')[0][1:]
def rn(s): return re.sub(r' \(the company.*','',s)
for x,t in leaves('3-3','risk-lines'):
    cls,rest=t.split(': ',1); r=next((r for r in rr if two(r[4])[0] in t and strip(r[2]).split(' (')[0] in t),None)
    if not r: r=next((r for r in rr if two(r[4])[0] in t),None)
    if not r: print('RISK?',t[:160]); continue
    q=[strip(c) for c in r]; A,B=ends(x); w,note=two(r[4])
    if cls.startswith('Banks'): q[2]=rest.split('. From ')[0]
    L.append(dict(v='risk',k=re.search(r'marker-end="url\(#ra-(\w+)\)"',x)[1] if 'ra-' in x else 'x',a=node(rn(q[1]),A,'3-3'),b=node(q[2],B,'3-3'),d=w,am=q[5],ba='',st=q[6],cf=q[8],nt=note,s=srcs(r[-1]),cls=q[3]))
# ruptures
RU=[]; r32=tables('3-2'); rl=r32[1][1:]
mk={}
for x,t in leaves('3-2','ruptures'): mk[t]=pos(x)
for r in r32[0][1:]:
    q=[strip(c) for c in r]; n,_=two(r[3]); hit=next((p for t,p in mk.items() if n in t),None); w=re.sub(r' \(company level\)','',q[4]); i=campus(q[4]); en=key(w) if key(w) in E else None
    RU.append(dict(dt=q[0],k=q[1],st=q[2],n=n,w=q[4],h=q[5],am=q[6],r=q[7],cf=q[8],s=srcs(r[9]),c=i,e=en,xy=[round(z,1) for z in hit] if hit else None))
BL_=list(leaves('3-2','rupture-lines'))
for r in rl:
    q=[strip(c) for c in r]; h=[z for z in BL_ if (q[2]+' to '+q[3]) in z[1]]
    if not h: print('BRK?',q[:4]); continue
    x,t=h[0]; BL_.remove(h[0]); A,B=ends(x)
    L.append(dict(v='breaks',k='cut' if q[1].startswith('broke') else 'new',a=node(q[2],A,'3-2'),b=node(q[3],B,'3-2'),d=q[6],am='',ba=q[1],st=q[5],cf=q[7],nt='',s=[],ro=q[1]))
print('rupture roles',set(strip(r[1]) for r in rl),'no place',[r['n'] for r in RU if not r['xy'] and r['c'] is None and not r['e']])
# debt
DB=[]
for r in tables('1-2')[0][1:]:
    q=[strip(c) for c in r]; n,note=two(r[0]); at=[campus(re.sub(r'\*$','',z.strip())) for z in q[4].split(';')]
    DB.append(dict(d=n,k=q[1],a=money(q[2]),am=q[2],yr=q[3],on=q[4],c=[z for z in at if z is not None],re=q[5],st=q[6],cf=q[7],nt=note,s=srcs(r[8]),xy=None))
for x,t in leaves('1-2','debt'):
    for d in DB:
        if d['d'] in t and not d['xy'] and 'also secured' not in t: d['xy']=[round(z,1) for z in pos(x)]
print('debt',len(DB),'unplaced',[(d['d'][:50],d['on'][:60]) for d in DB if not d['c']])
# on site
OS=[]; o24={two(r[0])[0]:r for r in tables('2-4')[0][1:]}
for x,t in leaves('2-4','onsite-plants'):
    n=next((n for n in sorted(o24,key=len,reverse=True) if t.startswith(n)),None)
    if not n: print('ONS?',t[:120]); continue
    r=o24[n]; q=[strip(c) for c in r]; p=pos(re.sub(r'<circle[^>]*fill="none"[^>]*>','',x)); m=re.search(r'([\d.,]+) (GW|MW)',q[3]); mw=float(m[1].replace(',',''))*(1000 if m[2]=='GW' else 1) if m else 0
    f=re.search(r'fill="(#[0-9a-fA-F]+)"',x); OS.append(dict(n=n,at=q[1],mc=q[2],am=q[3],mw=round(mw),st=q[10],ow=re.sub(r' \(([^()]*)\)$','',q[5]),oc=(re.search(r'\(([^()]*)\)$',q[5]) or [0,''])[1],us=q[6],ct=q[7],mo=q[8],pm=q[9],cf=q[11],nt=two(r[0])[1],s=srcs(r[12]),xy=[round(p[0],1),round(p[1],1)],f=f[1] if f else ''))
# local public deals
PU=[]; t13=tables('1-3'); pt={two(r[0])[0]:r for r in t13[1][1:]}
for x,t in leaves('1-3','public'):
    n=next((n for n in sorted(pt,key=len,reverse=True) if n in t),None)
    if not n: print('PUB?',t[:120]); continue
    r=pt[n]; q=[strip(c) for c in r]; p=pos(x); PU.append(dict(n=n,k=q[1],c=near(p,4),at=q[2],by=q[3],am=q[4],te=q[5],st=q[6],cf=q[7],nt=two(r[0])[1],s=srcs(r[8]),xy=[round(p[0],1),round(p[1],1)]))
# ---------- shapes
SH=OrderedDict()
def shape(x):
    ds=[d for d in re.findall(r'<path d="([^"]+)"',x)]; d=''.join(ds[:1]); return SH.setdefault(d,len(SH))
st={strip(r[0]):r for r in t13[0][1:]}; ST=[]
for x,t in leaves('1-3','states'):
    n=t.split(':')[0]; r=st.get(n); q=[strip(c) for c in r] if r else ['']*6
    ST.append(dict(n=n,g=shape(x),f=re.search(r'fill="([^"]+)"',x)[1],w=q[1] or t.split(': ',1)[-1],ch=q[2],nt=q[3],co=q[4],s=srcs(r[5]) if r else []))
UT=[]; t20={two(r[0])[0]:r for r in tables('2-0')[0][1:]}
for x,t in leaves('2-0','grid-territories'):
    m=re.match(r'(.*?) \(owned by (.*?)\)\. ',t); o=m[2] if m else ''; r=t20.get(o); q=[strip(c) for c in r] if r else None
    if not r: print('UT?',t[:120])
    UT.append(dict(n=m[1],o=o,g=shape(x),f=re.search(r'fill="([^"]+)"',x)[1]))
OWN={o:dict(gr=q[2],cp=q[3],ld=q[4],pk=q[5],cf=q[6],nt=two(r[0])[1],s=srcs(r[7])) for o,r in t20.items() for q in [[strip(c) for c in r]]}
CR=[]
for x,t in leaves('2-1','cap-regions'):
    n,d=t.split(': ',1); CR.append(dict(n=n,g=shape(x),f=re.search(r'fill="([^"]+)"',x)[1],d=d))
t21=tables('2-1'); PJ=[dict(y=q[0],a=q[1],p=float(q[2].strip('$')),z=two(r[3])[0],nt=two(r[3])[1],cap=q[4],un=q[5],tot=q[6],dc=q[7],s=srcs(r[8])) for r in t21[0][1:] for q in [[strip(c) for c in r]]]
BL=[dict(u=two(r[0])[0],nt=two(r[0])[1],m=q[1],w=q[2],p=q[3],by=q[4],s=srcs(r[6])) for r in t21[2][1:] for q in [[strip(c) for c in r]]]
TF=[]
tr={}
for r in tables('2-2')[0][1:]: tr.setdefault(two(r[0])[0],[]).append(r)
for x,t in leaves('2-2','tariff-territories'):
    n=t.split('. ')[0]; ks=[k for k in tr if k and k in t]; ks.sort(key=len,reverse=True)
    if not ks: print('TF?',t[:200]); rs=[]
    else: rs=tr[ks[0]]
    TF.append(dict(n=re.sub(r' \(\d{4} territory\)','',n),g=shape(x),f=re.search(r'fill="([^"]+)"',x)[1],t=[dict(u=two(r[0])[0],n=two(r[1])[0],k=two(r[1])[1],st=strip(r[2]),by=two(r[3])[0],fr=strip(r[4]),te=strip(r[5]),mi=strip(r[6]),co=strip(r[7]),ex=strip(r[8]),cf=strip(r[9]),s=srcs(r[10])) for r in rs[:2]]))
TS=[dict(n=strip(r[0]),l=strip(r[1]),w=strip(r[2]),k=strip(r[3]),s=srcs(r[4])) for r in tables('2-2')[1][1:]]
RP=[]; tp={strip(r[0]):r for r in tables('3-3')[2][1:]}
for x,t in leaves('3-3','rp-territories'):
    n=next((k for k in tp if k.replace(' customers','') in t or strip(tp[k][1]).split(' (')[0].lower() in t.lower()),None); r=tp.get(n)
    if not r: print('RP?',t[:100]); continue
    q=[strip(c) for c in r]; RP.append(dict(n=n,g=shape(x),w=q[2],cv=q[3],s=srcs(r[4])))
CK=OrderedDict()
for r in tables('3-3')[1][1:]:
    n,p=two(r[0]); q=[strip(c) for c in r]; seg=[[float(a),b] for a,b in re.findall(r'([\d.]+) (firm|option|life)',q[2])]
    CK.setdefault(n,dict(p=p,r=[]))['r'].append(dict(c=q[1],g=seg,t=q[3],s=srcs(r[4])))
bm=grp('1-1','bm-states') if '<g id="bm-states"' in raw['1-1'] else re.search(r'<path[^>]*id="bm-states"[^>]*>',raw['1-1'])[0]
states=re.findall(r' d="([^"]+)"',bm)
data=dict(C=C,E=E,L=L,LP=LP,RU=RU,DB=DB,OS=OS,PU=PU,ST=ST,UT=UT,OWN=OWN,CR=CR,PJ=PJ,BL=BL,TF=TF,TS=TS,RP=RP,CK=CK,SH=list(SH),SB=states,S=[list(k) for k in SRC])
json.dump(data,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
0 and print([(r['n'],r['w']) for r in RU if not r['xy'] and r['c'] is None and not r['e']])
0 and print({e['n']:(e['h'],e['g'],e['xy'] and [round(v) for v in e['xy']]) for e in E.values()})
from collections import Counter
print(Counter(l['v'] for l in L),'ents',len(E),'shapes',len(SH),sum(map(len,SH)),'src',len(SRC),'bytes',len(open(OUT).read()))
0 and [print('  ',k,v) for k,v in unk.items()]
