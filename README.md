# Українізатор Slay the Spire 2

Неофіційна повна українська текстова локалізація Slay the Spire 2 у вигляді мода.

- **Steam Workshop:** https://steamcommunity.com/sharedfiles/filedetails/?id=3748756284
- Версія мода: **1.2.4**, гра: **0.111.1**
- Переклад зроблено за допомогою ШІ й звірено з поточним англійським текстом рядок за рядком.

## Встановлення
1. Підпишіться на мод у Steam Workshop (або покладіть файли з релізу в `Slay the Spire 2\mods\UkrainianLocalization\`).
2. У грі оберіть мову **English** (мод підміняє англійську).

## Як влаштовано
- Гра підвантажує `res://UkrainianLocalization/localization/eng/*.json` з pck мода поверх англійських таблиць; відсутній ключ показується англійською.
- Через це гра форматує текст з культурою `en`. DLL мода (`mod/src/MainFile.cs`) вмикає українське правило множини для плюралів із трьома формами: `{Cards:plural:картку|картки|карток}` (1 / 2–4 / 5+).
- Англійські шрифти гри не мають кирилиці, тож Godot малював її системним шрифтом (на Steam Deck це давало просадки FPS). DLL вбудовує шрифт **Arvo** (Anton Koovit, SIL OFL 1.1, файли без змін — `mod/fonts/`) і реєструє його для англійської так само, як гра підставляє Fira Sans для російської й польської.
- Деталі, стиль і правила перекладу — `CLAUDE.md`, терміни — `glossary.md`.

## Структура
| Шлях | Що це |
|---|---|
| `work/ua/*.json` | **сам переклад** (ключі як у `localization/eng` гри) |
| `glossary.md` | глосарій термінів |
| `mod/src` | DLL мода (C#, .NET 9) |
| `mod/fonts` | шрифт Arvo 2.001 і його ліцензія (OFL) |
| `mod/manifest.json` | маніфест мода |
| `tools/` | Python-інструменти: читання/збірка pck, перевірка, збірка релізу |

## Збірка
Потрібні Python 3, .NET SDK і встановлена гра (шлях — у `mod/src/UkrainianLocalization.csproj` і `tools/*.py`).
```
python tools/pck.py extract "<гра>\SlayTheSpire2.pck" work/game localization/   # англійський оригінал для перевірки
python tools/check.py                                                            # механічна перевірка
python tools/build.py                                                            # release/: pck + dll + json
```
`tools/build.py` бере не-текстові файли (картинку мода) з `work/base_mod.pck`.

## Свій переклад на цій основі
Можна — за ліцензією CC BY 4.0: вкажіть автора (**mikroarhitektura**) і посилання на цей репозиторій або мод. Див. `LICENSE.md`.

## Помилки
Пишіть у Issues або в коментарях у Workshop: де саме (назва карти, реліквії, події) і що не так.
