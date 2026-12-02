"""work/names.tsv from work/ua: category, key, EN, UA for titles/names."""
import json,glob,os
CATS=('cards','relics','potions','powers','enchantments','card_keywords','orbs','afflictions','characters','monsters','encounters','static_hover_tips','modifiers','acts')
rows=[]
for c in CATS:
    e=json.load(open(f'work/game/localization/eng/{c}.json',encoding='utf-8-sig')); u=json.load(open(f'work/ua/{c}.json',encoding='utf-8'))
    for k,v in e.items():
        if (k.endswith('.title') or k.endswith('.name')) and not (c=='monsters' and k.count('.')>1):
            rows.append(f'{c}\t{k}\t{v}\t{u[k]}')
open('work/names.tsv','w',encoding='utf-8').write('\n'.join(rows)+'\n'); print(len(rows))
