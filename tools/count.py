# 스토리마다 누가 몇 번 말하는지 세기 (대사 원문은 저장하지 않음)
import json,re,collections,os,sys
G=sys.argv[1];R=G+'/kr/gamedata/story/';T=json.load(open(G+'/kr/gamedata/excel/story_review_table.json'));OUT=sys.argv[2]
rx=re.compile(r'^\s*\[\s*name\s*=\s*"([^"]*)"',re.I);mx=re.compile(r'^\s*\[multiline\(name="([^"]*)"([^\]]*)\)\]',re.I)
def parse(t):
    C=collections.Counter();A=collections.Counter();F=collections.Counter();gray=False;prev=[];op=None
    for ln in t.splitlines():
        if re.match(r'^\s*\[background[\(\]]',ln,re.I): prev=[]
        m=re.match(r'^\s*\[cameraeffect\(([^\]]*)',ln,re.I)
        if m and 'grayscale' in m[1].lower():   # 화면이 흑백이면 회상
            q=re.search(r'\bamount\s*=\s*([\d.]+)',m[1]);gray=bool(q) and float(q[1])>0
        m=mx.match(ln);n=None
        if m:
            nm=m.group(1).strip();new=op!=nm;op=None if 'end=true' in m.group(2).lower() else nm
            if not new: continue
            n=nm
        else:
            m=rx.match(ln)
            if not m: continue
            op=None;n=m.group(1).strip()
        if not n: continue
        W=[x.strip() for x in n.split('&') if x.strip()] or [n]
        for w in W: C[w]+=1;F[w]+=gray
        seen=set()
        for q in prev[-3:]:
            for a in q:
                for w in W:
                    if a!=w and a not in W: seen.add(tuple(sorted((a,w))))
        for k in seen: A[k]+=1
        prev.append(W)
    return C,A,F
# 화면에 뜨는 날짜만 모아 스토리의 시기를 정함
K={'':'','봄':'spring','여름':'summer','가을':'autumn','겨울':'winter'}
RX=re.compile(r'^(\d{3,4})년\s*,?\s*(?:(\d{1,2})월(?:\s*(\d{1,2})일)?|(봄|여름|가을|겨울)|초|말)?(?:\s*[,·]?\s*(?:오전|오후)?\s*\d{1,2}\s*[:：]\s*\d\d.*|\s*종전일)?$')
def dates(t):
    o=[]
    for x in t.splitlines():
        m=re.search(r'text\s*=\s*"([^"]*)"',x)
        s=m.group(1) if x.startswith('[') and m else re.sub(r'^\[animtext[^\]]*\]','',x,flags=re.I) if re.match(r'\[animtext',x,re.I) else x
        if s.startswith('['): continue
        for q in re.split(r'<[^>]*>|\\n',s):
            m=RX.match(q.strip())
            if m: o.append((int(m[1]),int(m[2] or 0),int(m[3] or 0),m[4] or ''))
    return o
MID={'봄':4,'여름':7,'가을':10,'겨울':12.5}
def span(E):   # E: 에피소드마다의 날짜 목록
    D=sorted({(d[0]+((d[1] or MID.get(d[3],0) or 6)-1)/12+d[2]/400,)+d for e in E for d in e})
    if not D: return None
    G=[[D[0]]]
    for d in D[1:]:
        if d[0]-G[-1][-1][0]>1.6: G.append([])
        G[-1].append(d)
    def n(g): S={x[1:] for x in g};return sum(any(d in S for d in e) for e in E)
    g=max(G,key=lambda g:(n(g),g[-1][0]))
    if n(g)<2 or n(g)<len(E)*.1: return None
    # 한 화에만 나오고 반년 넘게 혼자 떨어진 끝 날짜는 뺌
    one=lambda d:sum(d[1:] in e for e in E)<2
    while len(g)>2 and one(g[-1]) and g[-1][0]-g[-2][0]>.5: g=g[:-1]
    a,b=g[0][1:],g[-1][1:]
    if (g[-1][0]-g[0][0])>2/12: a,b=(a[0],a[1],0,a[3]),(b[0],b[1],0,b[3])
    return [a[0],a[1],a[2],K[a[3]]]+([b[0],b[1],b[2],K[b[3]]] if b!=a else [])

DT={}
S=[];miss=0;N=collections.Counter()
for k,v in T.items():
    C=collections.Counter();A=collections.Counter();F=collections.Counter();DD=[]
    for f in dict.fromkeys(d['storyTxt'] for d in v['infoUnlockDatas']):
        p=R+f+'.txt'
        if not os.path.exists(p): miss+=1;continue
        x=open(p,encoding='utf-8').read();DD.append(dates(x));c,a,f=parse(x);C+=c;A+=a;F+=f
    if span(DD): DT[k]=span(DD)
    S.append([k,v['name'],C,A,F]);N+=C
assert miss<50 and len(S)>400,(miss,len(S))
print('missing',miss,'events',len(S),'names',len(N))
bad=lambda n:not n.strip('?？… .')
keep={n for n,c in N.items() if c>=5 and not bad(n)}
ix={n:i for i,n in enumerate(sorted(keep,key=lambda n:-N[n]))}
import datetime
out={'v':datetime.date.today().isoformat(),'n':list(ix),'s':[],'d':DT,'f':{}}
for k,n,C,A,F in S:
    c=[];[c.extend((ix[a],b)) for a,b in C.items() if a in ix]
    p=[];[p.extend((ix[a],ix[b],q)) for (a,b),q in A.items() if a in ix and b in ix and q>=2]
    if c: out['s'].append([k,n,c,p])
    f=[ix[a] for a in C if a in ix and F[a]>=C[a]*.8]   # 회상에서만 나오는 사람
    if c and f: out['f'][k]=f
j=json.dumps(out,ensure_ascii=False,separators=(',',':'));
try: old=json.load(open(OUT))
except Exception: old={}
if any(old.get(k)!=json.loads(j)[k] for k in('n','s','d','f')): open(OUT,'w').write(j);print('새 내용으로 바꿈')
else: print('바뀐 것 없음')
print(len(ix),len(out['s']),len(j.encode()))
