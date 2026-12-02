"""Global mechanical fixes on work/ua (run right after prep.py)."""
import json,glob,os,re
NARRATIVE={'events.json','ancients.json','epochs.json'}
VI=re.compile(r'(?<![\w\[/=])(ви|вас|вам|вами|ваш|ваша|ваше|ваші|вашого|вашої|вашому|вашій|вашим|вашими|ваших|вашу)(?!\w)')
WORDS=[('Ловкості','Спритності'),('Ловкість','Спритність'),('Ловкістю','Спритністю'),('Неграбельні','Неігрові'),('Неграбельна','Неігрова')]
n=0
for f in sorted(glob.glob('work/ua/*.json')):
    b=os.path.basename(f); d=json.load(open(f,encoding='utf-8'))
    for k,v in d.items():
        nv=v
        if b not in NARRATIVE: nv=VI.sub(lambda m:m.group(1)[0].upper()+m.group(1)[1:],nv)
        for a,c in WORDS: nv=re.sub(r'\b'+a+r'\b',c,nv)
        nv=re.sub(r'([Пп])ризрачн',lambda m:m.group(1)+'римарн',nv)
        nv=nv.replace('“','«').replace('”','»')
        if nv!=v: d[k]=nv; n+=1
    json.dump(d,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('fixups changed',n)
