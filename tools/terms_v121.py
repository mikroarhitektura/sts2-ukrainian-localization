"""Term changes for v1.2.1 (idempotent): Doom Приреченість -> Кара, Ethereal Ефемерна -> Примарна,
Sovereign Blade -> Клинок Володаря, Seeking Edge -> Лезо-Шукач."""
import json, re, sys, pathlib

sys.stdout.reconfigure(encoding='utf-8')
UA = pathlib.Path(__file__).resolve().parent.parent / 'work' / 'ua'
L = "А-ЯІЇЄҐа-яіїєґ'"

KEYS = {('powers.json', 'DOOM_POWER.title'): 'Кара'}
PHRASES = [
    ('Суверенний Клинок', 'Клинок Володаря'), ('Суверенного Клинка', 'Клинка Володаря'),
    ('Суверенному Клинку', 'Клинку Володаря'), ('Суверенним Клинком', 'Клинком Володаря'),
    ('Шукаюче Лезо', 'Лезо-Шукач'),
]
DOOM = {'Приреченість': 'Кару', 'Приреченості': 'Кари', 'Приреченістю': 'Карою', 'Приреченостей': 'Кар'}
DRE = re.compile(rf"(?<![{L}])({'|'.join(DOOM)})(?![{L}])")
ETH = re.compile(rf"(?<![{L}])([Ее])фемерн(?=[{L}])")

total = 0
for f in sorted(UA.glob('*.json')):
    data = json.loads(f.read_text(encoding='utf-8'))
    changed = 0
    for k, v in data.items():
        if not isinstance(v, str):
            continue
        if (f.name, k) in KEYS:
            nv = KEYS[(f.name, k)]
        else:
            nv = v
            for a, b in PHRASES:
                nv = nv.replace(a, b)
            nv = DRE.sub(lambda m: DOOM[m.group(1)], nv)
            nv = ETH.sub(lambda m: ('П' if m.group(1) == 'Е' else 'п') + 'римарн', nv)
        if nv != v:
            data[k] = nv
            changed += 1
            print(f'{f.name}:{k}: {nv[:170]}'.replace('\n', ' '))
    if changed:
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        total += changed
print('strings changed:', total)
