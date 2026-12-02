"""apply_report.py <report.md> - apply 'Must fix' rows (file | key | current | proposed | why) to work/ua.
Titles and rows whose proposal is not a full string are skipped and listed."""
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
BS = chr(92)
rows = [l for l in open(sys.argv[1], encoding='utf-8') if l.startswith('| ') and '.json |' in l]

def cells(l):
    s = l.strip().replace(BS + '|', '\0')
    return [p.strip().replace('\0', '|') for p in s.split('|')[1:-1]]

applied, skipped = [], []
for l in rows:
    c = cells(l)
    if len(c) < 5:
        skipped.append(l[:80]); continue
    f, k, cur, prop, why = c[:5]
    if k.endswith('.title') or prop.startswith('те саме'):
        skipped.append((f, k)); continue
    d = json.load(open('work/ua/' + f, encoding='utf-8'))
    if k not in d:
        skipped.append((f, k, 'no key')); continue
    d[k] = prop.replace('⏎', '\n')
    json.dump(d, open('work/ua/' + f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    applied.append(k)
print('applied', len(applied))
print('skipped', skipped)
