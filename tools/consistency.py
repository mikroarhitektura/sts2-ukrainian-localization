"""Term unification after the final cross-check (idempotent)."""
import json, glob, os, re
NARRATIVE = {'events.json', 'ancients.json', 'epochs.json'}
RULES = [
    # (files or None = all non-narrative, regex, replacement)
    (['cards.json'], r'\[gold\]Накликати\[/gold\]', '[gold]Накликайте[/gold]'),
    (['cards.json'], r'\[gold\]Прикликати\[/gold\]', '[gold]Прикликайте[/gold]'),
    (['cards.json'], r'\[gold\]Кувати\[/gold\]', '[gold]Куйте[/gold]'),
    (None, r'неблокован', 'незаблокован'),
    (None, r'Неблокован', 'Незаблокован'),
    (None, r'\bВиберіть\b', 'Оберіть'),
    (None, r'\bвиберіть\b', 'оберіть'),
    (None, r'\bщохода\b', 'щоходу'),
    (['enchantments.json'], r'\bВСІХ\b', 'УСІХ'),
    (None, r'на своєму ході\b', 'на своєму ходу'),
    (['card_keywords.json'], r'\bвилучена\b', 'видалена'),
    (None, r'Місцях відпочинку', 'Місцях Відпочинку'),
    (None, r'Місці відпочинку', 'Місці Відпочинку'),
    (None, r'Місце відпочинку', 'Місце Відпочинку'),
    (None, r'\[gold\]Активуйте\[/gold\] пасивн', 'Задійте пасивн'),
    (None, r'\bАктивуйте пасивн', 'Задійте пасивн'),
    (None, r'\bактивуйте пасивн', 'задійте пасивн'),
]
n = 0
for f in sorted(glob.glob('work/ua/*.json')):
    b = os.path.basename(f)
    d = json.load(open(f, encoding='utf-8'))
    ch = False
    for k, v in d.items():
        nv = v
        for files, pat, rep in RULES:
            if (files is None and b not in NARRATIVE) or (files and b in files):
                nv = re.sub(pat, rep, nv)
        if nv != v:
            d[k] = nv; n += 1; ch = True
    if ch:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('consistency changed', n)
