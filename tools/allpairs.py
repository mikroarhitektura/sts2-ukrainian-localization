"""allpairs.py <file.json> [start] [count] - EN/UA pairs of a whole file from work/ua."""
import json,sys
sys.stdout.reconfigure(encoding='utf-8')
b=sys.argv[1]; st=int(sys.argv[2]) if len(sys.argv)>2 else 0; cnt=int(sys.argv[3]) if len(sys.argv)>3 else 10**9
e=json.load(open('work/game/localization/eng/'+b,encoding='utf-8-sig')); u=json.load(open('work/ua/'+b,encoding='utf-8'))
for i,k in enumerate(e):
    if st<=i<st+cnt: print(f'#{i} {k}\n  EN: {e[k].replace(chr(10),"⏎")}\n  UA: {u[k].replace(chr(10),"⏎")}')
print(f'-- total {len(e)}')
