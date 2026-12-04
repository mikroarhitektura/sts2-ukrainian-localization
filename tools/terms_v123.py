"""v1.2.3 (idempotent): Debt -> «Борг», Minion (Regent cards/relic) -> «Посіпака», Minion power (enemies) -> «Слуга», Minion Dive Bomb -> «Посіпака-камікадзе».
Kin Follower stays «Прислужник Роду» (different English word)."""
import json, sys, pathlib
sys.stdout.reconfigure(encoding='utf-8')
ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = ROOT / 'work' / 'ua'

# (file, key): [(old, new), ...]
EDITS = {
    ('cards', 'DEBT.title'): [('Боргова Яма', 'Борг')],
    ('cards', 'MINION_STRIKE.title'): [('Удар Прислужника', 'Удар Посіпаки')],
    ('cards', 'MINION_SACRIFICE.title'): [('Жертва Прислужника', 'Жертва Посіпаки')],
    ('cards', 'MINION_DIVE_BOMB.title'): [('Бомбардувальник Прислужника', 'Посіпака-камікадзе')],
    ('cards', 'BEGONE.description'): [('Удар Прислужника', 'Удар Посіпаки')],
    ('cards', 'GUARDS.description'): [('Жертву Прислужника', 'Жертву Посіпаки')],
    ('cards', 'CHARGE.description'): [('Бомбардувальники Прислужника', 'Посіпак-камікадзе'),
                                      ('Бомбардувальник Прислужника', 'Посіпаку-камікадзе')],
    ('relics', 'VITRUVIAN_MINION.title'): [('Вітрувіанський Прислужник', 'Вітрувіанський Посіпака')],
    ('relics', 'VITRUVIAN_MINION.description'): [('«Прислужник»', '«Посіпака»')],
    ('relics', 'BOOK_REPAIR_KNIFE.description'): [('не-Прислужник', 'не-Слуга'), ('не-Посіпака', 'не-Слуга')],
    ('powers', 'MINION_POWER.title'): [('Прислужник', 'Слуга'), ('Посіпака', 'Слуга')],
    ('powers', 'MINION_POWER.description'): [('Прислужники', 'Слуги'), ('Посіпаки', 'Слуги')],
    ('powers', 'MINION_POWER.smartDescription'): [('Прислужники', 'Слуги'), ('Посіпаки', 'Слуги')],
    ('static_hover_tips', 'FATAL.description'): [('прислужником', 'слугою'), ('посіпакою', 'слугою')],
    ('characters', 'REGENT.description'): [('його прислужники', 'його посіпаки')],
    ('ancients', 'NONUPEIPE.talk.REGENT.0-1.ancient'): [('твої прислужники', 'твої посіпаки')],
    ('epochs', 'REGENT5_EPOCH.description'): [('Прислужників швидко понизили з «Друга» до «Прислужника»',
                                               'Посіпак швидко понизили з «Друга» до «Посіпаки»')],
    ('monsters', 'MOCK_ATTACK_AND_SUMMON_MINION_MONSTER.moves.ATTACK_AND_SUMMON_MINION.title'):
        [('Виклик Прислужника', 'Виклик Слуги'), ('Виклик Посіпаки', 'Виклик Слуги')],
}
NAMES = {'DEBT.title': 'Борг', 'MINION_STRIKE.title': 'Удар Посіпаки', 'MINION_SACRIFICE.title': 'Жертва Посіпаки',
         'MINION_DIVE_BOMB.title': 'Посіпака-камікадзе', 'VITRUVIAN_MINION.title': 'Вітрувіанський Посіпака',
         'MINION_POWER.title': 'Слуга'}

total = 0
for fname in sorted({f for f, _ in EDITS}):
    p = UA / f'{fname}.json'
    data = json.loads(p.read_text(encoding='utf-8')); n = 0
    for (f, k), pairs in EDITS.items():
        if f != fname:
            continue
        v = data[k]
        for old, new in pairs:
            v = v.replace(old, new)
        if v != data[k]:
            data[k] = v; n += 1
    if n:
        p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'); total += n
print('strings changed:', total)

tsv = ROOT / 'work' / 'names.tsv'
lines = tsv.read_text(encoding='utf-8').split('\n'); m = 0
for i, line in enumerate(lines):
    c = line.split('\t')
    if len(c) == 4 and c[1] in NAMES and c[3] != NAMES[c[1]]:
        c[3] = NAMES[c[1]]; lines[i] = '\t'.join(c); m += 1
tsv.write_text('\n'.join(lines), encoding='utf-8')
print('names.tsv rows changed:', m)
