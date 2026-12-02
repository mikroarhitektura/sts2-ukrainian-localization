"""Build work/ua (current key set, eng order) from work/ua_pub, apply fixed renames, build names table."""
import json,glob,os,sys
ENG='work/game/localization/eng'
RENAMES={'cards.json':{
 'THUNDERCLAP.title':'Гуркіт Грому','HEADBUTT.title':'Бодання','BACKSTAB.title':'Ніж у Спину',
 'MIND_BLAST.title':'Ментальний Вибух','KNOCKOUT_BLOW.title':'Нокаут','ECHOING_SLASH.title':'Відлунне Розсічення',
 'SUCKER_PUNCH.title':'Підступний Стусан','KINGLY_KICK.title':'Королівський Копняк','KINGLY_PUNCH.title':'Королівський Кулак',
 'ROCKET_PUNCH.title':'Реактивний Кулак'}}
if os.path.exists('work/ua') and '--force' not in sys.argv:
    sys.exit('work/ua exists and is the master copy; use --force to rebuild it from work/ua_pub (loses all edits)')
os.makedirs('work/ua',exist_ok=True)
names={}
for f in sorted(glob.glob(ENG+'/*.json')):
    b=os.path.basename(f)
    e=json.load(open(f,encoding='utf-8-sig'))
    u=json.load(open('work/ua_pub/'+b,encoding='utf-8-sig'))
    u.update(RENAMES.get(b,{}))
    out={k:u.get(k,'') for k in e}
    json.dump(out,open('work/ua/'+b,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
    if b in ('cards.json','relics.json','potions.json','powers.json','enchantments.json','card_keywords.json','orbs.json','afflictions.json','characters.json','monsters.json','encounters.json','static_hover_tips.json','modifiers.json','acts.json'):
        for k,v in e.items():
            if k.endswith('.title') or k.endswith('.name'):
                if k.count('.')>1 and b=='monsters.json': continue
                names.setdefault(b[:-5],{})[k]=[v,out[k]]
json.dump(names,open('work/names.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print({k:len(v) for k,v in names.items()})
