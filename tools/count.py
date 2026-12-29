# 스토리마다 누가 몇 번 말하는지 세기 (대사 원문은 저장하지 않음)
import json,re,collections,os,sys
G=sys.argv[1];R=G+'/kr/gamedata/story/';T=json.load(open(G+'/kr/gamedata/excel/story_review_table.json'));OUT=sys.argv[2]
rx=re.compile(r'^\s*\[\s*name\s*=\s*"([^"]*)"',re.I);mx=re.compile(r'^\s*\[multiline\(name="([^"]*)"([^\]]*)\)\]',re.I)
def parse(t):
    C=collections.Counter();A=collections.Counter();prev=[];op=None
    for ln in t.splitlines():
        if re.match(r'^\s*\[background[\(\]]',ln,re.I): prev=[]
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
        for w in W: C[w]+=1
        seen=set()
        for q in prev[-3:]:
            for a in q:
                for w in W:
                    if a!=w and a not in W: seen.add(tuple(sorted((a,w))))
        for k in seen: A[k]+=1
        prev.append(W)
    return C,A
S=[];miss=0;N=collections.Counter()
for k,v in T.items():
    C=collections.Counter();A=collections.Counter()
    for f in dict.fromkeys(d['storyTxt'] for d in v['infoUnlockDatas']):
        p=R+f+'.txt'
        if not os.path.exists(p): miss+=1;continue
        c,a=parse(open(p,encoding='utf-8').read());C+=c;A+=a
    S.append([k,v['name'],C,A]);N+=C
assert miss<50 and len(S)>400,(miss,len(S))
print('missing',miss,'events',len(S),'names',len(N))
bad=lambda n:not n.strip('?？… .')
keep={n for n,c in N.items() if c>=5 and not bad(n)}
ix={n:i for i,n in enumerate(sorted(keep,key=lambda n:-N[n]))}
import datetime
out={'v':datetime.date.today().isoformat(),'n':list(ix),'s':[]}
for k,n,C,A in S:
    c=[];[c.extend((ix[a],b)) for a,b in C.items() if a in ix]
    p=[];[p.extend((ix[a],ix[b],q)) for (a,b),q in A.items() if a in ix and b in ix and q>=2]
    if c: out['s'].append([k,n,c,p])
j=json.dumps(out,ensure_ascii=False,separators=(',',':'));
try: old=json.load(open(OUT))
except Exception: old={}
if any(old.get(k)!=json.loads(j)[k] for k in('n','s')): open(OUT,'w').write(j);print('새 내용으로 바꿈')
else: print('바뀐 것 없음')
print(len(ix),len(out['s']),len(j.encode()))
