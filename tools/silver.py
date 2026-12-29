# 실버 팰리스: 막·의뢰마다 누가 몇 번 말하는지, 인물 사진과 생일 (대사 원문은 저장하지 않음)
import json,re,collections,urllib.request
U='https://raw.githubusercontent.com/mc-ctrl/SilverPalaceWiki/HEAD/WikiOutput/'
def no(n): return re.sub(r'''[\s·:：\-–—,，.…!！?？'"‘’“”「」()（）~]''','',str(n or '').lower())
def get(f): return json.load(urllib.request.urlopen(U+f,timeout=120))
def make(old):
    try: C,D,H=get('commissions.json'),get('commissions_dialogues.json'),get('characters.json')
    except Exception as x: print('실버 팰리스 자료를 받지 못해 지난번 것을 씀:',x);return old
    ko=lambda x:(x or {}).get('ko') or ''
    def who(i):
        n=re.split('[·・]',ko(D['speakers'].get(str(i))))[0].strip()
        if n in('{PlayerName}','{SecondPlayerName}'): return '{P}' if n=='{PlayerName}' else '{S}'   # 플레이어와 남매
        return '' if '{' in n or not n.strip('?？… .') else n
    S=collections.OrderedDict();E={}
    for t in C['tasks']:
        T=D['tasks'].get(str(t['id']));nm=ko(t['names']).strip();sh=ko(t.get('subheads'))
        if not T or not re.search('[가-힣]',nm) or t['id']>=99000 and t['id']<100000: continue
        if t['type_id']==1:
            m=re.match(r'(?:제(\d+)막|第([一二三四五六七八九])幕)',sh);ch=t['id']//1000-10
            if '프롤로그' in sh: a=0
            elif m: a=int(m[1] or '一二三四五六七八九'.index(m[2])+1)
            else: a=None
            if ch>9: ch=1
            if a==0: ch=0
            if a is None: a=max([int(k.split('_')[2]) for k in S if k.startswith('sp_%d_'%ch)] or [1])
            k='sp_%d_%d'%(ch,a);n='프롤로그' if a==0 else ('제%d장 '%ch if ch>1 else '')+'제%d막'%a
            for q in {no(nm),no(sh.split('·')[-1])}:
                if len(q)>1 and not re.match('제\\d+[막절장]$|第.[节幕]$|프롤로그$',q) and k not in E.setdefault(q,[]): E[q].append(k)
        elif t['type_id'] in(2,3,7,8,10): k='q_'+no(nm);n=re.sub(r'·\d+$','',nm)
        else: continue
        x=S.setdefault(k,[n,collections.Counter(),collections.Counter(),set()])
        for s in T['scenarios']:
            if s['id'] in x[3]: continue
            x[3].add(s['id']);pv=[]
            for b in s['blocks']:
                w=who(b['speaker']) if b.get('kind')=='line' and b.get('speaker') is not None else ''
                if not w: continue
                x[1][w]+=1
                for p in {p for p in pv[-3:] if p!=w}: x[2][tuple(sorted((p,w)))]+=1
                pv.append(w)
    N=collections.Counter()
    for x in S.values(): N+=x[1]
    ix={n:i for i,n in enumerate(sorted((n for n in N if N[n]>1),key=lambda n:(-N[n],n)))}
    s=[]
    for k,(n,c,p,_) in S.items():
        a=[];[a.extend((ix[w],c[w])) for w in sorted(c) if w in ix]
        q=[];[q.extend((ix[i],ix[j],v)) for (i,j),v in sorted(p.items()) if i in ix and j in ix and v>1]
        if a: s.append([k,n,a,q])
    P={};B={}
    for c in H['characters']:
        n=no(ko(c['names']));f=c['icons'].get('head','').split('/')[-1]
        if f and n not in P: P[n]=re.sub('png$','webp',f)
        b=(c.get('bio') or {}).get('birthday');m=re.match(r'(\d+)월\s*(\d+)일$',ko(b) if isinstance(b,dict) else '')
        if m: B.setdefault(n,[int(m[1]),int(m[2])])
    if len(s)<20 or len(P)<15: print('실버 팰리스 자료가 이상해서 지난번 것을 씀',len(s),len(P));return old
    print('실버 팰리스',len(s),len(ix),len(P),len(B))
    return {'n':list(ix),'s':s,'p':P,'b':B,'e':E}
