"""v1.2.2 (idempotent): «При підйомі» -> «Підібравши,» (Upon pickup), Undeath -> «Немертвий»."""
import json, sys, pathlib
sys.stdout.reconfigure(encoding='utf-8')
UA = pathlib.Path(__file__).resolve().parent.parent / 'work' / 'ua'
total = 0
for f in sorted(UA.glob('*.json')):
    data = json.loads(f.read_text(encoding='utf-8')); n = 0
    for k, v in data.items():
        if not isinstance(v, str):
            continue
        nv = v.replace('При підйомі ', 'Підібравши, ')
        if f.name == 'cards.json' and k == 'UNDEATH.title':
            nv = 'Немертвий'
        if nv != v:
            data[k] = nv; n += 1
    if n:
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'); total += n
print('strings changed:', total)
