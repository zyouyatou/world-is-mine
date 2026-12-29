# 한국어 이름 -> 공유 깃헙(yuanyan3060/ArknightsGameResource) 이미지 파일
import json,re,sys
def no(n): return re.sub(r'''[\s·:：\-–—,，.…!！?？'"‘’“”「」()（）~]''','',str(n or '').lower())
c=json.load(open(sys.argv[1]));c=c.get('chars',c);e=json.load(open(sys.argv[2]));e=e.get('enemyData',e)
F={x.strip() for x in open(sys.argv[3])};o={}
for k,v in e.items():
    f=f'enemy/{k}.png'
    if f in F: o.setdefault(no(v['name']),f)
C={}
for k,v in c.items():
    f=f'avatar/{k}.png'
    if k.startswith('char_') and f in F: C.setdefault(no(v['name']),f)
o.update(C)
for n,f in {'박사':'npc_001_doctor','닥터':'npc_001_doctor','탈룰라':'npc_011_talula','패트리어트':'npc_025_patriot','클로저':'npc_007_closure','웨이 옌우':'npc_2005_wywu','후미즈키':'npc_2006_fmzuki','테레시아':'npc_1296_tersia','테레시스':'npc_1297_theresis','레온투초':'char_427_vigil','드미트리':'char_4037_demetr','프로스트노바':'char_1505_frstar','옐레나':'char_1505_frstar'}.items():
    if f'avatar/{f}.png' in F: o[no(n)]=f'avatar/{f}.png'
json.dump(o,open(sys.argv[4],'w'),ensure_ascii=False,separators=(',',':'),sort_keys=True);print(len(o))
