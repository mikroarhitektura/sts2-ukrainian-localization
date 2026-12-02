import json,glob,os,sys
ENG='work/game/localization/eng'; UA='work/ua_pub'
out=open('work/reports/keydiff.txt','w',encoding='utf-8')
tot_new=tot_rm=0
for f in sorted(glob.glob(ENG+'/*.json')):
    b=os.path.basename(f)
    e=json.load(open(f,encoding='utf-8-sig'))
    up=os.path.join(UA,b)
    u=json.load(open(up,encoding='utf-8-sig')) if os.path.exists(up) else {}
    new=[k for k in e if k not in u]; rm=[k for k in u if k not in e]
    tot_new+=len(new); tot_rm+=len(rm)
    if new or rm:
        out.write(f'== {b}: eng {len(e)} ua {len(u)} new {len(new)} removed {len(rm)}\n')
        for k in new: out.write(f'  + {k}: {e[k]}\n')
        for k in rm: out.write(f'  - {k}: {u[k]}\n')
out.write(f'TOTAL new {tot_new} removed {tot_rm}\n')
print('new',tot_new,'removed',tot_rm)
