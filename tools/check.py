"""check.py [NN] - structural check vs current ENG (placeholders, BBCode tags, numbers, line breaks, plural syntax, empty).
No arg: checks work/ua. ERROR = must fix; WARN = look and decide."""
import json,glob,os,re,sys
sys.stdout.reconfigure(encoding='utf-8')
ENG='work/game/localization/eng'
PH=re.compile(r'\{([A-Za-z_#%][A-Za-z0-9_.%]*)')
TAG=re.compile(r'\[/?([a-z_]+)(?:=[^\]]*)?\]')
NUM=re.compile(r'(?<![\w{])\d+(?:[.,]\d+)?')
LAT=re.compile(r'[A-Za-z]'); CYR=re.compile(r'[А-Яа-яІіЇїЄєҐґ]')
def nums(s):
    s=re.sub(r'\{[^{}]*\}','',s); s=re.sub(r'(?<=\d) (?=\d{3}\b)','',s)
    return sorted(x.replace(',','.') for x in NUM.findall(s))
def plurals(s):
    res=[]
    for m in re.finditer(r'\{([\w.]+):plural(?:\([^)]*\))?:',s):
        st=m.end(); d=1; j=st
        while j<len(s) and d>0:
            d+= (s[j]=='{') - (s[j]=='}'); j+=1
        body=s[st:j-1]; parts=[];d=0;cur=''
        for ch in body:
            d+=(ch=='{')-(ch=='}')
            if ch=='|' and d==0: parts.append(cur);cur=''
            else: cur+=ch
        parts.append(cur); res.append((m.group(1),parts))
    return res
def braces_ok(s):
    d=0
    for ch in s:
        d+=(ch=='{')-(ch=='}')
        if d<0: return False
    return d==0
def check(b,k,ev,uv):
    errs=[];warns=[]
    if not uv.strip(): return (['EMPTY'] if ev.strip() else []),[]
    if not braces_ok(uv): errs.append('unbalanced {}')
    pe,pu=set(PH.findall(ev)),set(PH.findall(uv))
    if pe!=pu: errs.append(f'placeholders: missing {sorted(pe-pu)} extra {sorted(pu-pe)}')
    if sorted(set(TAG.findall(ev)))!=sorted(set(TAG.findall(uv))) or (not plurals(uv) and sorted(TAG.findall(ev))!=sorted(TAG.findall(uv))): errs.append(f'tags: EN {sorted(TAG.findall(ev))} UA {sorted(TAG.findall(uv))}')
    if ev.count('\n')!=uv.count('\n'): errs.append(f'line breaks EN {ev.count(chr(10))} UA {uv.count(chr(10))}')
    pe_,pu_=plurals(ev),plurals(uv)
    for name,parts in pu_:
        if len(parts) not in (2,3): errs.append(f'plural {name} has {len(parts)} forms (use 2 or 3)')
    if nums(ev)!=nums(uv): warns.append(f'numbers EN {nums(ev)} UA {nums(uv)}')
    for w in re.findall(r'[\w\'ʼ’]+',uv):
        if LAT.search(w) and CYR.search(w): errs.append(f'mixed Latin/Cyrillic: {w}')
    if '"' in re.sub(r'\[[^\]]*\]','',uv) and '"' not in ev: warns.append('straight quotes; use «»')
    if '“' in uv or '”' in uv: warns.append('curly quotes; use «»')
    if uv==ev and CYR.search(ev) is None and LAT.search(ev) and len(ev)>3: warns.append('identical to English')
    return errs,warns
def run(pairs):
    ne=nw=0
    for b,k,ev,uv in pairs:
        errs,warns=check(b,k,ev,uv)
        for x in errs: print(f'ERROR {b} {k}: {x}'); ne+=1
        for x in warns: print(f'WARN  {b} {k}: {x}'); nw+=1
    print(f'-- errors {ne}, warnings {nw}')
def eng(b): return json.load(open(f'{ENG}/{b}',encoding='utf-8-sig'))
if len(sys.argv)>1:
    sh=json.load(open(f'work/shards/{sys.argv[1]}.json',encoding='utf-8'))
    run([(b,k,eng(b)[k],v) for b,d in sh.items() for k,v in d.items()])
else:
    ps=[]
    for f in sorted(glob.glob(ENG+'/*.json')):
        b=os.path.basename(f); e=eng(b); u=json.load(open('work/ua/'+b,encoding='utf-8'))
        if set(e)!=set(u): print(f'ERROR {b}: key set differs')
        ps+=[(b,k,e[k],u[k]) for k in e]
    run(ps)
