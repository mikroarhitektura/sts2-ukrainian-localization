import json,glob,os
for f in sorted(glob.glob('UATranslate[[]OLD]/*.json')):
    b=os.path.basename(f)
    a=json.load(open(f,encoding='utf-8-sig')); p=json.load(open('work/modpck/UkrainianLocalization/localization/eng/'+b,encoding='utf-8-sig'))
    ka,kp=set(a),set(p)
    diff=[k for k in ka&kp if a[k]!=p[k]]
    if ka!=kp or diff:
        print(b,'onlyOLD',len(ka-kp),'onlyPUB',len(kp-ka),'changed',len(diff))
        for k in diff[:3]: print('  ',k,'\n    OLD:',a[k][:150],'\n    PUB:',p[k][:150])
