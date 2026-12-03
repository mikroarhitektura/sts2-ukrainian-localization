"""Term changes for v1.1.2: Exhaust -> Спалити/Спалення, Slimed -> Слиз. Idempotent."""
import json, re, sys, pathlib

sys.stdout.reconfigure(encoding='utf-8')
UA = pathlib.Path(__file__).resolve().parent.parent / 'work' / 'ua'
NARRATIVE = {'events.json', 'ancients.json', 'epochs.json'}  # only capitalized (mechanic) forms there

PHRASES = [
    ('Перегляд Виснаження', 'Перегляд Спалених'),
    ('Колода виснаження', 'Колода спалених'),
    ('Колоді виснаження', 'Колоді спалених'),
    ('Колоди виснаження', 'Колоди спалених'),
    ('Колоду виснаження', 'Колоду спалених'),
    ('Заслизнення', 'Слиз'),
]
WORDS = {
    'Виснажте': 'Спаліть', 'Виснаження': 'Спалення', 'Виснаженням': 'Спаленням',
    'Виснажено': 'Спалено', 'Виснажену': 'Спалену', 'Виснажуєте': 'Спалюєте',
    'Виснажити': 'Спалити', 'Виснажується': 'Спалюється', 'Виснажені': 'Спалені',
    'Виснажений': 'Спалений', 'Виснажена': 'Спалена', 'Виснажили': 'Спалили',
    'Виснаженим': 'Спаленим', 'Виснажують': 'Спалюють', 'Виснажує': 'Спалює',
    'Виснажиться': 'Спалиться', 'Виснажуйте': 'Спалюйте', 'Виснажених': 'Спалених',
}
WRE = re.compile(r"(?<![А-ЯІЇЄҐа-яіїєґ'])(" + '|'.join(sorted(WORDS, key=len, reverse=True)) + r")(?![А-ЯІЇЄҐа-яіїєґ'])", re.I)


def wrepl(m, narrative):
    w = m.group(1)
    if w[0].islower() and narrative:
        return w
    new = WORDS[w[0].upper() + w[1:]]
    return new if w[0].isupper() else new[0].lower() + new[1:]


total = 0
for f in sorted(UA.glob('*.json')):
    data = json.loads(f.read_text(encoding='utf-8'))
    narrative = f.name in NARRATIVE
    changed = 0
    for k, v in data.items():
        if not isinstance(v, str):
            continue
        nv = v
        for a, b in PHRASES:
            nv = nv.replace(a, b)
        nv = WRE.sub(lambda m: wrepl(m, narrative), nv)
        if nv != v:
            data[k] = nv
            changed += 1
            print(f'{f.name}:{k}: {nv[:160]}'.replace('\n', ' '))
    if changed:
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        total += changed
print('strings changed:', total)
