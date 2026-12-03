"""Term changes for v1.2.0 (idempotent):
Channel Накликати -> Зарядити, Evoke Активувати -> Розрядити, Summon Прикликати -> Викликати,
Transform Трансформувати -> Перетворити (card Transfigure -> Переображення),
Innate Вроджена -> Початкова, Upgrade Покращити -> Поліпшити.
"""
import json, re, sys, pathlib

sys.stdout.reconfigure(encoding='utf-8')
UA = pathlib.Path(__file__).resolve().parent.parent / 'work' / 'ua'

# exact keys first (special cases)
KEYS = {
    ('cards.json', 'TRANSFIGURE.title'): ('Перетворення', 'Переображення'),
}
# phrase fixes applied before the word map
PHRASES = {
    'cards.json': [('Накликати {Repeat', 'Зарядіть {Repeat'),
                   ('[gold]Накликати Блискавку[/gold]', '[gold]Зарядіть Блискавку[/gold]')],
    'static_hover_tips.json': [('Накликання Сфери поміщає', 'Заряд Сфери поміщає')],
}
# word -> replacement (capitalized key; lowercase handled automatically)
GROUPS = [
    # (words, files excluded, capitalized-only)
    ({'Накликайте': 'Зарядіть', 'Накликану': 'Заряджену', 'Накликати': 'Зарядити', 'Накликає': 'Заряджає',
      'Накликаній': 'Зарядженій', 'Накликаєте': 'Заряджаєте', 'Накликання': 'Заряд'},
     {'monsters.json'}, False),
    ({'Активуйте': 'Розрядіть', 'Активуєте': 'Розряджаєте', 'Активовано': 'Розряджено',
      'Активується': 'Розряджається', 'Активувати': 'Розрядити'},
     {'extensions.json', 'epochs.json'}, True),
    ({'Прикликайте': 'Викличте', 'Прикликають': 'Викликають', 'Прикликання': 'Виклик', 'Прикликати': 'Викликати',
      'Прикликанням': 'Викликом', 'Прикликає': 'Викликає', 'Прикликаєте': 'Викликаєте',
      'Прикликається': 'Викликається', 'Прикличте': 'Викличте', 'Прикликаний': 'Викликаний'},
     set(), False),
    ({'Трансформувати': 'Перетворити', 'Трансформуйте': 'Перетворіть', 'Трансформації': 'Перетворення',
      'Трансформуй': 'Перетвори', 'Трансформована': 'Перетворена', 'Трансформує': 'Перетворює',
      'Трансформовані': 'Перетворені', 'Трансформується': 'Перетворюється', 'Трансформовано': 'Перетворено',
      'Трансформація': 'Перетворення', 'Трансформацію': 'Перетворення', 'Трансформованих': 'Перетворених'},
     set(), False),
    ({'Вроджена': 'Початкова', 'Вродженою': 'Початковою', 'Вроджені': 'Початкові', 'Вродженої': 'Початкової'},
     set(), False),
    ({'Покращте': 'Поліпшіть', 'Покращіть': 'Поліпшіть', 'Покращ': 'Поліпши'}, set(), False),
]
L = "А-ЯІЇЄҐа-яіїєґ'"
UPG = re.compile(rf'(?<![{L}])([Пп])окращ(?=[{L}])')  # remaining Покращ* forms: root swap


def case(src, new):
    return new if src[0].isupper() else new[0].lower() + new[1:]


total = 0
for f in sorted(UA.glob('*.json')):
    data = json.loads(f.read_text(encoding='utf-8'))
    changed = 0
    for k, v in data.items():
        if not isinstance(v, str):
            continue
        nv = v
        if (f.name, k) in KEYS:
            a, b = KEYS[(f.name, k)]
            nv = nv.replace(a, b)
        else:
            for a, b in PHRASES.get(f.name, []):
                nv = nv.replace(a, b)
            for words, excl, cap_only in GROUPS:
                if f.name in excl:
                    continue
                rx = re.compile(rf"(?<![{L}])(" + '|'.join(sorted(words, key=len, reverse=True)) + rf")(?![{L}])",
                                0 if cap_only else re.I)
                nv = rx.sub(lambda m: case(m.group(1), words[m.group(1)[0].upper() + m.group(1)[1:]]), nv)
            nv = UPG.sub(lambda m: m.group(1) + 'оліпш', nv)
        if nv != v:
            data[k] = nv
            changed += 1
            print(f'{f.name}:{k}: {nv[:170]}'.replace('\n', ' '))
    if changed:
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        total += changed
print('strings changed:', total)
