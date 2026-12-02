"""pairs.py NN [start] [count] - numbered EN/UA pairs of shard NN (newlines shown as ⏎). Empty UA = needs translation."""
import json,sys
sys.stdout.reconfigure(encoding='utf-8')
nn=sys.argv[1]; st=int(sys.argv[2]) if len(sys.argv)>2 else 0; cnt=int(sys.argv[3]) if len(sys.argv)>3 else 10**9
sh=json.load(open(f'work/shards/{nn}.json',encoding='utf-8'))
i=0
for b,d in sh.items():
    e=json.load(open('work/game/localization/eng/'+b,encoding='utf-8-sig'))
    for k,v in d.items():
        if st<=i<st+cnt:
            print(f'#{i} {b} {k}\n  EN: {e[k].replace(chr(10),"⏎")}\n  UA: {v.replace(chr(10),"⏎") if v else "<<EMPTY - TRANSLATE>>"}')
        i+=1
if st==0: print(f'-- total {i}')
