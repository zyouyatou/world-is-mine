# 한국어 이름 -> 공유 깃헙(ArknightsAssets/ArknightsAssets2, cn)의 인물 이미지, 스토리 -> 표지
import json,re,sys
def no(n): return re.sub(r'''[\s·:：\-–—,，.…!！?？'"‘’“”「」()（）~]''','',str(n or '').lower())
c=json.load(open(sys.argv[1]));c=c.get('chars',c);e=json.load(open(sys.argv[2]));e=e.get('enemyData',e);t=json.load(open(sys.argv[3]))
P=[x.strip() for x in open(sys.argv[4])];H='assets/dyn/'
def idx(*d): return {p.split('/')[-1][:-4].lower():p[len(H):] for p in P if p.endswith('.png') and p.startswith(tuple(H+x for x in d))}
A=idx('arts/charavatars/');E=idx('arts/enemies/');S=idx('arts/ui/storyreview/hubs/activity/','arts/ui/storyreview/hubs/mini/storyentrypic/');M=idx('arts/ui/mainmission/');G=idx('avg/characters/');o={}
for k,v in e.items():
    if k.lower() in E: o.setdefault(no(v['name']),E[k.lower()])
C={}
for k,v in c.items():
    if k.startswith('char_') and k.lower() in A: C.setdefault(no(v['name']),A[k.lower()])
o.update(C)
for n,f in {'박사':'npc_001_doctor','닥터':'npc_001_doctor','탈룰라':'npc_011_talula','패트리어트':'npc_025_patriot','클로저':'npc_007_closure','웨이 옌우':'npc_2005_wywu','후미즈키':'npc_2006_fmzuki','테레시아':'npc_1296_tersia','테레시스':'npc_1297_theresis','레온투초':'char_427_vigil','드미트리':'char_4037_demetr','프로스트노바':'char_1505_frstar','옐레나':'char_1505_frstar'}.items():
    if f in A: o[no(n)]=A[f]
# 스토리 일러스트에서 얼굴만 잘라 쓰는 인물: 파일|왼쪽,위,크기 (1024 기준)
for n,f,b in (('메피스토','char_1507_mephisto_1','400,75,215'),('파우스트','char_1508_faust_1','375,65,205'),('스컬슈레더','char_1500_skulsr','400,5,230')):
    if f in G: o[no(n)]=G[f]+'|'+b
s={}
for k,v in t.items():
    f=(v.get('storyEntryPicId') or '').lower()
    if f in S: s[k]=S[f]
    elif k in M: s[k]=M[k]
# 에피소드 이름 -> 스토리
ep={}
for k,v in t.items():
    for d in v.get('infoUnlockDatas') or []:
        n=no(d.get('storyName'))
        if n and k not in ep.setdefault(n,[]): ep[n].append(k)
# 국가·도시·조직 이름 -> 로고. 이름표를 못 받으면 지난번 것을 그대로 둠
import urllib.request
try: old=json.load(open(sys.argv[5])).get('l',{})
except Exception: old={}
L=idx('arts/camplogo/');Q=idx('arts/ui/siracusamap/areapointicon/');lg={}
try:
    tm=json.load(urllib.request.urlopen('https://raw.githubusercontent.com/ArknightsAssets/ArknightsGamedata/HEAD/kr/gamedata/excel/handbook_team_table.json',timeout=60))
    for k,v in tm.items():
        f=L.get('logo_'+k.lower())
        if f: lg.setdefault(no(v['powerName'].split('-')[-1]),f)
except Exception as x: print('로고 이름표를 받지 못함',x);lg=dict(old)
for n,f in (('로도스 아일랜드','logo_rhodes_override'),('로도스','logo_rhodes_override')):
    if f in L: lg[no(n)]=L[f]
for n,f in (('벨로네','areaicon_bellone'),('살루초','areaicon_saluzzo'),('로사티','areaicon_rossati')):
    if f in Q: lg[no(n)]=lg[no(n+' 패밀리')]=Q[f]
import silver
try: sp=json.load(open(sys.argv[5])).get('sp')
except Exception: sp=None
sp=silver.make(sp)
assert len(o)>1500 and len(s)>60,(len(o),len(s))
json.dump({'p':o,'s':s,'e':ep,'l':lg,'sp':sp},open(sys.argv[5],'w'),ensure_ascii=False,separators=(',',':'),sort_keys=True);print(len(o),len(s))
