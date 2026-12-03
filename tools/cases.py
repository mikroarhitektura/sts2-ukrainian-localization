"""Number agreement for counted debuffs/buffs: "1 Слабкість, 2 Слабкості, 5 Слабкостей".

Replaces "{Var...} [gold]Слабкості[/gold]" with a 3-form plural on the same variable,
and "[blue]1[/blue] [gold]Слабкості[/gold]" with the singular. Idempotent.
"""
import json, re, sys, pathlib

sys.stdout.reconfigure(encoding='utf-8')
UA = pathlib.Path(__file__).resolve().parent.parent / 'work' / 'ua'

FORMS = {
    'Слабкості': ('Слабкість', 'Слабкості', 'Слабкостей'),
    'Вразливості': ('Вразливість', 'Вразливості', 'Вразливостей'),
    'Кволості': ('Кволість', 'Кволості', 'Кволостей'),
    'Невловимості': ('Невловимість', 'Невловимості', 'Невловимостей'),
}
NOUN = '|'.join(FORMS)
PAT = re.compile(
    r'(?P<num>(?:\[blue\])?\{(?P<var>\w+)[^{}]*\}(?:\[/blue\])?|\[blue\]1\[/blue\]) '
    r'\[gold\](?P<n1>' + NOUN + r')\[/gold\]'
    r'(?: та \[gold\](?P<n2>' + NOUN + r')\[/gold\])?')


def repl(m):
    n1, n2 = m['n1'], m['n2']
    def phrase(i):
        s = f'[gold]{FORMS[n1][i]}[/gold]'
        if n2:
            s += f' та [gold]{FORMS[n2][i]}[/gold]'
        return s
    if m["var"] == "IfUpgraded":
        return m.group(0)
    if m["var"] is None:  # literal 1
        return f"{m['num']} {phrase(0)}"
    if not n2:
        return f"{m['num']} [gold]{{{m['var']}:plural:{'|'.join(FORMS[n1])}}}[/gold]"
    return f"{m['num']} {{{m['var']}:plural:{phrase(0)}|{phrase(1)}|{phrase(2)}}}"


total = 0
for f in sorted(UA.glob('*.json')):
    data = json.loads(f.read_text(encoding='utf-8'))
    changed = 0
    for k, v in data.items():
        if isinstance(v, str):
            nv, n = PAT.subn(repl, v)
            if n:
                data[k] = nv
                changed += n
                print(f'{f.name}:{k}: {nv}')
    if changed:
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        total += changed
print('replacements:', total)


# Mass-like amounts (Strength, Block...): only the singular changes, 2+ keeps the
# established genitive: "1 Силу / 2 Сили / 5 Сили", "з 1 Силою".
MASS = {  # genitive: (accusative sg, instrumental sg)
    'Сили': ('Силу', 'Силою'),
    'Спритності': ('Спритність', 'Спритністю'),
    'Приреченості': ('Приреченість', 'Приреченістю'),
    'Отрути': ('Отруту', 'Отрутою'),
    'Блоку': ('Блок', 'Блоком'),
    'Фокусу': ('Фокус', 'Фокусом'),
}
MPAT = re.compile(
    r'(?P<pre>\S+) (?P<num>(?:\[blue\])?(?:\{(?P<var>\w+)[^{}]*\}|(?<![\d.,])1)(?:\[/blue\])?) '
    r'\[gold\](?P<n>' + '|'.join(MASS) + r')\[/gold\]')
SKIP_PRE = {'принаймні', 'кожні'}


def mrepl(m):
    pre, var, n = m['pre'], m['var'], m['n']
    if pre.lower() in SKIP_PRE or var == 'IfUpgraded':
        return m.group(0)
    sg = MASS[n][1 if pre.lower() == 'з' else 0]
    word = sg if var is None else f'{{{var}:plural:{sg}|{n}|{n}}}'
    return f"{pre} {m['num']} [gold]{word}[/gold]"


mtotal = 0
for f in sorted(UA.glob('*.json')):
    data = json.loads(f.read_text(encoding='utf-8'))
    changed = 0
    for k, v in data.items():
        if isinstance(v, str):
            nv = MPAT.sub(mrepl, v)
            if nv != v:
                data[k] = nv
                changed += 1
                print(f'{f.name}:{k}: {nv}')
    if changed:
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        mtotal += changed
print('mass strings changed:', mtotal)
