"""split: work/ua -> work/shards/NN.json ; merge: shards -> work/ua"""
import json,glob,os,sys
ENG='work/game/localization/eng'; TARGET=75000
def load(p): return json.load(open(p,encoding='utf-8-sig'))
if sys.argv[1]=='split':
    os.makedirs('work/shards',exist_ok=True)
    shards=[];cur={};size=0
    for f in sorted(glob.glob(ENG+'/*.json'),key=lambda p:-os.path.getsize(p)):
        b=os.path.basename(f); e=load(f); u=load('work/ua/'+b)
        for k in e:
            s=len(e[k])+len(u[k])
            if size+s>TARGET and size>TARGET*0.5:
                shards.append(cur);cur={};size=0
            cur.setdefault(b,{})[k]=u[k]; size+=s
    shards.append(cur)
    for i,sh in enumerate(shards,1):
        with open(f'work/shards/{i:02}.json','w',encoding='utf-8') as fo:
            fo.write('{\n')
            items=[]
            for b,d in sh.items():
                body=',\n'.join(f'  {json.dumps(k,ensure_ascii=False)}: {json.dumps(v,ensure_ascii=False)}' for k,v in d.items())
                items.append(f' {json.dumps(b)}: {{\n{body}\n }}')
            fo.write(',\n'.join(items)+'\n}\n')
        print(i, {b:len(d) for b,d in sh.items()})
elif sys.argv[1]=='merge':
    for p in sorted(glob.glob('work/shards/*.json')):
        for b,d in load(p).items():
            u=load('work/ua/'+b); u.update(d)
            json.dump(u,open('work/ua/'+b,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
    print('merged')
