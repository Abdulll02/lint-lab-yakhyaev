# Отчёт по лабораторной работе №7 «Статический анализ и линтеры»

**Студент:** Яхьяев Абдуллах, 2РПОиПИИ
**Репозиторий:** <https://github.com/Abdulll02/lint-lab-yakhyaev>
**CI:** <https://github.com/Abdulll02/lint-lab-yakhyaev/actions/workflows/lint.yml>
**Дата:** 18.12.2026

## 1. Цель работы

Научиться находить дефекты кода до его запуска с помощью линтеров и статических
анализаторов, классифицировать найденные проблемы, исправлять реальные дефекты,
обоснованно подавлять ложные срабатывания, настраивать правила и встраивать
проверки в CI.

Используемые инструменты: `ruff` (линтер + форматтер), `mypy` (статическая
типизация), `bandit` (анализ безопасности), `pytest` (регрессионные тесты),
`pre-commit` (локальные хуки), GitHub Actions (CI).

## 2. Структура репозитория

```text
lint-lab-yakhyaev/
├── .github/workflows/lint.yml   # CI: ruff, mypy, bandit, pytest, SARIF
├── .pre-commit-config.yaml      # локальные pre-commit-хуки
├── docs/                        # скриншоты CI (красный/зелёный пайплайн)
├── reports/                     # baseline/after-выводы, ruff.sarif
├── src/
│   ├── __init__.py
│   └── legacy_module.py         # исправленный legacy-модуль
├── tests/
│   ├── __init__.py
│   └── test_legacy_module.py    # 23 теста
├── pyproject.toml               # конфигурация ruff и mypy
├── requirements.txt             # pytest, ruff, mypy, bandit
├── requirements-dev.txt         # pre-commit
├── README.md                    # описание проекта и бейдж CI
└── REPORT.md                    # этот отчёт
```

## 3. Шаг 0. Подготовка

1. Создано виртуальное окружение `.venv`, установлены зависимости из
   `requirements.txt` (`pytest==8.3.3`, `ruff==0.6.9`, `mypy==1.11.2`,
   `bandit==1.7.10`).
2. В starter-проекте тестовый файл назывался `tests/test_legacy_module.py.py`,
   поэтому pytest не собирал тесты. Файл переименован в
   `tests/test_legacy_module.py` — после этого `pytest -q` честно проходит:
   `4 passed`.
3. Инициализирован git-репозиторий, создан публичный репозиторий
   `Abdulll02/lint-lab-yakhyaev`, настроен `origin`, выполнены коммиты и push.

## 4. Шаг 1. Baseline: «как есть» до исправлений

До изменения кода выполнены команды и сохранены полные логи в `reports/`:

| Инструмент | Команда | Результат baseline | Файл |
|---|---|---|---:|
| Ruff (линт) | `ruff check .` | **21 ошибка**: 18 в `src/legacy_module.py`, 1 в `src/__init__.py`, 1 в `tests/__init__.py`, 1 в `tests/test_legacy_module.py` (W292 — в четырёх файлах) | `reports/ruff-baseline.txt` |
| Ruff (формат) | `ruff format --check .` | **4 файла** требуют переформатирования | `reports/ruff-baseline.txt` |
| Mypy | `mypy src` | **0 ошибок** (`Success: no issues found in 2 source files`) — `strict = false`, аннотаций почти нет | `reports/mypy-baseline.txt` |
| Bandit | `bandit -r src -ll` | **2 проблемы**: `B307` Medium (`eval`), `B324` High (`md5`); ещё 2 Low (`B105` пароль, `B311` random) отфильтрованы порогом `-ll` | `reports/bandit-baseline.txt` |

**Сводка по категориям baseline (ruff, 21):**

- стиль и форматирование — `W292` (4), `I001` (1), `RET504` (2), `SIM103` (1),
  `SIM102` (1), `B007` (1), `F401` (2) — **12**;
- баги и потенциально опасная логика — `B006` (1), `E711` (1), `E722` (1),
  `F841` (1) — **4**;
- типы — `E721` (1) — **1**;
- безопасность — `S105` (1), `S307` (1), `S324` (1) — **3**;
- ложное срабатывание — `S311` (1) — **1**.

Преобладают стилевые замечания и проблемы безопасности; mypy на baseline
молчит, потому что функции не аннотированы и строгий режим выключен. Bandit
дополнительно подтверждает `eval` (`B307`) и `md5` (`B324`).

## 5. Шаг 2. Классификация проблем

| № | Файл:строка | Инструмент | Правило | Описание | Категория | Решение |
|---:|---|---|---|---|---|---|
| 1 | `src/__init__.py:1` | ruff | `W292` | Нет перевода строки в конце файла | стиль | исправить |
| 2 | `src/legacy_module.py:6` | ruff | `I001` | Импорты не отсортированы | стиль | исправить |
| 3 | `src/legacy_module.py:7` | ruff | `F401` | Неиспользуемый импорт `sys` | стиль | исправить (удалить) |
| 4 | `src/legacy_module.py:11` | ruff | `F401` | Неиспользуемый импорт `Optional` | стиль | исправить (удалить) |
| 5 | `src/legacy_module.py:14` | ruff | `S105` | Возможный hardcoded-пароль `ADMIN_PASSWORD` | безопасность | исправить |
| 6 | `src/legacy_module.py:17` | ruff | `B006` | Мутабельный аргумент по умолчанию `items=[]` | баг | исправить |
| 7 | `src/legacy_module.py:19` | ruff | `E711` | Сравнение с `None` через `==` | баг | исправить |
| 8 | `src/legacy_module.py:25` | ruff | `RET504` | Лишнее присваивание `result` перед `return` | стиль | исправить |
| 9 | `src/legacy_module.py:32` | ruff | `RET504` | Лишнее присваивание `data` перед `return` | стиль | исправить |
| 10 | `src/legacy_module.py:33` | ruff | `E722` | «Голый» `except:` | баг | исправить |
| 11 | `src/legacy_module.py:39` | ruff | `SIM103` | `if password == ...: return True; return False` | стиль | исправить |
| 12 | `src/legacy_module.py:46` | ruff | `S307` | Использование небезопасного `eval()` | безопасность | исправить |
| 13 | `src/legacy_module.py:50` | ruff | `E721` | Сравнение типов через `type(data) == str` | типы | исправить |
| 14 | `src/legacy_module.py:52` | ruff | `S324` | Слабый хеш `hashlib.md5` | безопасность | исправить |
| 15 | `src/legacy_module.py:57` | ruff | `B007` | Переменная цикла `dirs` не используется | стиль | исправить |
| 16 | `src/legacy_module.py:65` | ruff | `S311` | `random.choice` в некриптографической функции | ложное срабатывание | подавить с обоснованием |
| 17 | `src/legacy_module.py:69` | ruff | `SIM102` | Вложенные `if`; проверка `is not None` после `len()` — мёртвый код | стиль | исправить |
| 18 | `src/legacy_module.py:80` | ruff | `F841` | Переменная `unused` присвоена и не используется | баг | исправить (удалить) |
| 19 | `src/legacy_module.py:81` | ruff | `W292` | Нет перевода строки в конце файла | стиль | исправить |
| 20 | `tests/__init__.py:1` | ruff | `W292` | Нет перевода строки в конце файла | стиль | исправить |
| 21 | `tests/test_legacy_module.py:24` | ruff | `W292` | Нет перевода строки в конце файла | стиль | исправить |
| 22 | `src/legacy_module.py:46` | bandit | `B307` | `eval()` — небезопасный вызов (Medium) | безопасность | исправить |
| 23 | `src/legacy_module.py:52` | bandit | `B324` | `md5` — слабый хеш (High) | безопасность | исправить |

Итого 23 строки (21 ruff + 2 bandit `-ll`). Строки 22–23 указывают на те же
дефекты, что и 12/14, но обнаружены независимо вторым инструментом — это
подтверждает серьёзность проблем безопасности.

## 6. Шаг 3. Исправления

### 6.1. Чек-лист

| Пункт чек-листа | Что сделано |
|---|---|
| Убраны неиспользуемые импорты | Удалены `sys`, `Optional`; импорты отсортированы (`ast`, `hashlib`, `json`, `os`, `random`, `secrets`, `collections.abc`, `typing`) |
| Устранён `eval` | `get_user_input` использует `ast.literal_eval` — разбираются только литералы, код не исполняется |
| Убрано хранение пароля в коде | `ADMIN_PASSWORD` удалён; пароль читается из `os.environ["ADMIN_PASSWORD"]`, сравнение — через `secrets.compare_digest` (защита от timing-атак) |
| `except:` заменён на конкретное исключение | `parse_config`: `except (OSError, json.JSONDecodeError)`, добавлен `encoding="utf-8"` |
| `== None` заменено на `is None` | `calculate_discount`: `if price is None` |
| Убран мутабельный аргумент по умолчанию | `items=[]` удалён; неиспользуемый `items.append(price)` тоже удалён |
| `type(x) == T` заменено на `isinstance` | `compute_hash`: `isinstance(data, str)` |
| `md5` заменён на `sha256` | `hashlib.sha256(data).hexdigest()`; тест обновлён на новое ожидаемое значение |
| Добавлены type hints | Аннотированы все публичные функции и константы (`MIN_DISCOUNT`, `MAX_DISCOUNT`, `T = TypeVar("T")`) |
| Удалён «мёртвый» код и неиспользуемые переменные | Удалены `unused`, `items.append`, проверка `data is not None` после `len(data)`; `dirs` → `_dirs`; `long_function` разбита |
| Длинные строки разбиты | `ruff format .` + многострочная сигнатура `long_function` |
| `long_function` разбита/упрощена | Выделены `sum_five` и `format_total`; `long_function` только вызывает их и возвращает сумму |
| Все команды проходят | `ruff check .`, `ruff format --check .`, `mypy src`, `bandit -r src -ll`, `pytest -q` — успешно |

Дополнительно расширены тесты: вместо 4 базовых тестов стало **23** — добавлены
проверки `parse_config` (валидный/битый/отсутствующий/не-объектный JSON),
`authenticate` (успех/неверный пароль/нет переменной окружения),
`get_user_input` (литерал/попытка исполнить код), `list_files`, `pick_random`,
`process(None)`, `sum_five`, `long_function`.

> **Изменение поведения:** `compute_hash("abc")` теперь возвращает SHA-256
> `ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad` вместо
> MD5 `900150983cd24fb0d6963f7d28e17f72`. Это осознанное исправление
> безопасности; тест обновлён.

### 6.2. Diff «до/после» (ключевые места)

**1) Импорты, константы, пароль и аутентификация**

```diff
-import os
-import sys
-import json
-import hashlib
-import random
-from typing import Optional
-
-
-ADMIN_PASSWORD = "SuperSecret123"  # намеренная проблема безопасности
+import ast
+import hashlib
+import json
+import os
+import random
+import secrets
+from collections.abc import Iterable, Sequence
+from typing import Any, Final, TypeVar
+
+MIN_DISCOUNT: Final = 0.0
+MAX_DISCOUNT: Final = 100.0
```

```diff
-def authenticate(user, password):
-    # FIXME: так нельзя делать
-    if password == ADMIN_PASSWORD:
-        return True
-    return False
+def authenticate(user: str, password: str) -> bool:
+    """Проверяет пароль администратора из переменной окружения."""
+    expected = os.environ.get("ADMIN_PASSWORD", "")
+    if not expected or not user:
+        return False
+    return secrets.compare_digest(password, expected)
```

**2) `calculate_discount`: мутабельный default, `== None`, лишняя переменная**

```diff
-def calculate_discount(price, discount=0, items=[]):
-    """Считает цену со скидкой. TODO: переписать нормально."""
-    if price == None:
-        return 0
-    if discount < 0 or discount > 100:
-        raise ValueError("bad discount")
-    items.append(price)
-    result = price - (price * discount / 100)
-    return result
+def calculate_discount(price: float | None, discount: float = 0.0) -> float:
+    """Считает цену со скидкой.
+
+    ``None`` на входе трактуется как нулевая цена.
+    """
+    if price is None:
+        return 0.0
+    if discount < MIN_DISCOUNT or discount > MAX_DISCOUNT:
+        raise ValueError("bad discount")
+    return price - (price * discount / 100)
```

**3) `parse_config`: bare except и отсутствие encoding**

```diff
-def parse_config(path):
-    try:
-        with open(path) as f:
-            data = json.load(f)
-        return data
-    except:
-        return {}
+def parse_config(path: str | os.PathLike[str]) -> dict[str, Any]:
+    """Читает JSON-конфиг.
+
+    При ошибке чтения или разбора, а также если JSON не является объектом,
+    возвращает пустой словарь.
+    """
+    try:
+        with open(path, encoding="utf-8") as config_file:
+            data = json.load(config_file)
+    except (OSError, json.JSONDecodeError):
+        return {}
+    if not isinstance(data, dict):
+        return {}
+    return data
```

**4) `get_user_input`: `eval` → `ast.literal_eval`**

```diff
-def get_user_input(prompt):
-    value = input(prompt)
-    return eval(value)
+def get_user_input(prompt: str) -> object:
+    """Читает ввод пользователя и безопасно разбирает литерал."""
+    value = input(prompt)
+    result: object = ast.literal_eval(value)
+    return result
```

**5) `compute_hash`: `type() ==` и `md5` → `isinstance` и `sha256`**

```diff
-def compute_hash(data):
-    if type(data) == str:
-        data = data.encode()
-    return hashlib.md5(data).hexdigest()
+def compute_hash(data: str | bytes) -> str:
+    """Возвращает SHA-256 хеш строки или байтов в hex-виде."""
+    if isinstance(data, str):
+        data = data.encode("utf-8")
+    return hashlib.sha256(data).hexdigest()
```

**6) `list_files`, `pick_random`, `process`: аннотации, `_dirs`, точечное подавление**

```diff
-def list_files(directory):
+def list_files(directory: str | os.PathLike[str]) -> list[str]:
     result = []
-    for root, dirs, files in os.walk(directory):
+    for root, _dirs, files in os.walk(directory):
         for name in files:
             full = os.path.join(root, name)
             result.append(full)
     return result

-def pick_random(items):
-    return random.choice(items)
+def pick_random(items: Sequence[T]) -> T:
+    """Выбирает случайный элемент последовательности.
+
+    Используется для несекьюрных задач (например, выбор приза в викторине),
+    поэтому генератор ``random`` здесь уместен.
+    """
+    # S311/B311: ложное срабатывание — выбор элемента не для криптографии.
+    return random.choice(items)  # noqa: S311  # nosec B311

-def process(data):
-    if len(data) > 0:
-        if data is not None:
-            return [x for x in data if x]
-    return []
+def process(data: Iterable[T] | None) -> list[T]:
+    """Удаляет из последовательности пустые (ложные) элементы."""
+    if data is None:
+        return []
+    return [item for item in data if item]
```

**7) `long_function`: разбиение на маленькие функции, удаление мёртвого кода**

```diff
-def long_function(a, b, c, d, e):
-    total = a + b + c + d + e
-    message = "The total value is calculated as the sum of all five input parameters"
-    print(message)
-    print(f"The total is {total}")
-    unused = total * 2
-    return total
+def sum_five(a: float, b: float, c: float, d: float, e: float) -> float:
+    """Возвращает сумму пяти чисел."""
+    return a + b + c + d + e
+
+
+def format_total(total: float) -> str:
+    """Формирует строку с итоговой суммой."""
+    return f"Сумма пяти параметров: {total}"
+
+
+def long_function(
+    a: float,
+    b: float,
+    c: float,
+    d: float,
+    e: float,
+) -> float:
+    """Считает и печатает сумму пяти параметров."""
+    total = sum_five(a, b, c, d, e)
+    print(format_total(total))
+    return total
```

**8) Тест на `compute_hash`**

```diff
-def test_compute_hash_str():
-    assert compute_hash("abc") == "900150983cd24fb0d6963f7d28e17f72"
+def test_compute_hash_str() -> None:
+    expected = hashlib.sha256(b"abc").hexdigest()
+    assert compute_hash("abc") == expected
```

## 7. Шаг 4. Настройка правил

Итоговая конфигурация `pyproject.toml`:

```toml
[tool.ruff]
line-length = 88
target-version = "py310"

[tool.ruff.lint]
# Базовый набор семейств из starter-проекта.
# Шаг 4: дополнительно включены PL (pylint), PT (pytest-style) и N (pep8-naming).
select = ["E", "F", "W", "I", "B", "UP", "S", "SIM", "C4", "RET", "PL", "PT", "N"]
ignore = []

[tool.ruff.lint.per-file-ignores]
# assert в тестах — штатный механизм проверок pytest, правило S101 неприменимо.
"tests/*" = ["S101"]

[tool.mypy]
python_version = "3.10"
strict = false
warn_unused_ignores = true
warn_redundant_casts = true
ignore_missing_imports = true

# Шаг 4: строгий режим mypy только для пакета src/.
[[tool.mypy.overrides]]
module = ["src", "src.*"]
strict = true
```

**Почему выбраны дополнительные семейства:**

- `PL` (pylint) — ловит магические числа (`PLR2004`), слишком длинные функции и
  аргументы, подозрительные конструкции; хорошо дополняет базовый набор.
- `PT` (flake8-pytest-style) — единообразный стиль тестов: корректные
  `pytest.raises(..., match=...)`, параметризация, отсутствие лишних
  конструкций в тестах.
- `N` (pep8-naming) — контроль именования функций, классов, переменных и
  аргументов; полезно для публичного API модуля.
- `RUF` сознательно не включён: правила `RUF001`–`RUF003` массово срабатывают
  на кириллицу в русскоязычных docstring/комментариях и создают шум.

**Per-file-ignores:** для `tests/*` отключён `S101` (assert), так как assert —
штатный механизм pytest, а не проблема безопасности; обоснование записано
комментарием прямо в `pyproject.toml`.

**Mypy strict только для `src/`:** глобально `strict = false`, а для модулей
`src` и `src.*` через `[[tool.mypy.overrides]]` включён `strict = true`. Это
заставило аннотировать все функции и переменные, устранить возврат `Any`
(например, `result: object = ast.literal_eval(value)`) и проверить сужение
типов (`isinstance`), не отключая строгий режим.

**Результат после включения новых правил:** `ruff check .` — `All checks
passed!`; новых неисправленных замечаний нет. Правила `PLR2004` сработали
только на двух числовых литералах в тестах — они подавлены точечно (см. шаг 5).

## 8. Шаг 5. Работа с ложными срабатываниями

| № | Предупреждение | Где | Почему ложное/неприменимое | Что будет, если не подавить | Как подавлено |
|---:|---|---|---|---|---|
| 1 | ruff `S311` — `random.choice` не подходит для криптографии | `src/legacy_module.py:89` | `pick_random` выбирает случайный элемент для некриптографических задач; криптостойкость не требуется | `ruff check .` завершится ошибкой, CI станет красным; соблазн отключить `S311` глобально и пропустить реальные проблемы в криптокоде | `# noqa: S311` на строке + комментарий-обоснование над ней |
| 2 | bandit `B311` — тот же `random.choice` | `src/legacy_module.py:89` | То же: предупреждение ориентировано на генерацию ключей/паролей/токенов, здесь этого нет | Полный прогон `bandit -r src` (без `-ll`) покажет Low-предупреждение; при ужесточении политики CI пайплайн упадёт | `# nosec B311` на той же строке + обоснование; в отчёте bandit видно «skipped … 1» |
| 3 | ruff `S101` — использование `assert` | `tests/test_legacy_module.py` (все тесты) | `assert` — основной механизм проверок в pytest, а не отладочный код в продакшене | 22 предупреждения в тестах, CI красный | `per-file-ignores` для `tests/*` с комментарием в `pyproject.toml` |
| 4 | ruff `PLR2004` — магическое число `15` | `tests/test_legacy_module.py:130, 135` | В тестах явные ожидаемые значения — это тестовые данные; вынесение в константу ухудшает читаемость теста | 2 предупреждения `PLR2004`, CI красный | `# noqa: PLR2004` на строках + комментарий над `assert` |

Все подавления точечные: не отключают правило целиком и сопровождаются
объяснением, почему предупреждение неприменимо. Плохой пример
`# noqa: S307 — мешает` в работе не использовался: `eval` удалён, а не скрыт.

## 9. Шаг 6. CI

Workflow `.github/workflows/lint.yml` запускается на `push` и `pull_request`:

1. `ruff check .` и `ruff format --check .`;
2. `mypy src`;
3. `bandit -r src -ll`;
4. `pytest -q`;
5. формирование `reports/ruff.sarif` и выгрузка артефакта `sarif-report`.

Бейдж добавлен в `README.md`:

```markdown
![Lint & Static Analysis](https://github.com/Abdulll02/lint-lab-yakhyaev/actions/workflows/lint.yml/badge.svg)
```

**Демонстрация «зелёный → красный → зелёный»:**

| Этап | Коммит | Run | Статус |
|---|---|---|---|
| Первый зелёный пайплайн | `3a662b3` | [50348733962](https://github.com/Abdulll02/lint-lab-yakhyaev/actions/runs/50348733962) | success |
| Намеренная поломка: добавлен неиспользуемый `import sys` | `a258127` | [50348918646](https://github.com/Abdulll02/lint-lab-yakhyaev/actions/runs/50348918646) | **failure** — шаг `Ruff (lint + format check)` упал на `F401` |
| Исправление: `import sys` удалён | `fbc2cb0` | [50349175189](https://github.com/Abdulll02/lint-lab-yakhyaev/actions/runs/50349175189) | success — все шаги зелёные |

**Красный пайплайн:**

![Красный CI: шаг Ruff упал](docs/ci-red.jpg)

![Красный CI: аннотации](docs/ci-red-annotations.jpg)

**Зелёный пайплайн:**

![Зелёный CI](docs/ci-green.jpg)

![Зелёный CI: все шаги успешны](docs/ci-green-steps.jpg)

## 10. Baseline и after: сводка

| Инструмент | Baseline | After |
|---|---|---|
| `ruff check .` | 21 ошибка | `All checks passed!` |
| `ruff format --check .` | 4 файла к переформатированию | `4 files already formatted` |
| `mypy src` | `Success: no issues found in 2 source files` (strict off) | `Success: no issues found in 2 source files` (strict on для `src/`) |
| `bandit -r src -ll` | 2 issues (B307 Medium, B324 High) | `No issues identified` (1 подавление `# nosec B311`) |
| `pytest -q` | 4 passed | 23 passed |

Полные логи:

- baseline: `reports/ruff-baseline.txt`, `reports/mypy-baseline.txt`,
  `reports/bandit-baseline.txt`;
- after: `reports/ruff-after.txt`, `reports/mypy-after.txt`,
  `reports/bandit-after.txt`, `reports/pytest-after.txt`, `reports/ruff.sarif`.

## 11. Дополнительно (бонусные пункты)

- **Pre-commit:** добавлен `.pre-commit-config.yaml` (trailing-whitespace,
  end-of-file-fixer, check-yaml, ruff, ruff-format, mypy, bandit). Хук
  установлен командой `pre-commit install`; `pre-commit run --all-files`
  проходит — все хуки `Passed`.
- **Ruff format:** применён `ruff format .`; `ruff format --check .` проходит.
- **SARIF:** `ruff check . --output-format sarif` сохранён в
  `reports/ruff.sarif`; CI-шаг `Upload SARIF report` выгружает артефакт
  `sarif-report` (виден в зелёном и красном run).

## 12. Ответы на контрольные вопросы (кратко)

1. **Линтер vs статический анализатор.** Линтер проверяет стиль, импорты,
   простые ошибки и потенциально опасные конструкции; статический анализатор
   глубже анализирует типы, потоки данных, безопасность и сложность. На
   практике граница размыта (ruff умеет правила безопасности, mypy/bandit —
   больше, чем стиль).
2. **Почему `eval` — проблема безопасности.** Он исполняет произвольный код,
   переданный строкой (RCE, чтение файлов, сеть). Замена на `ast.literal_eval`
   безопасно разбирает только литералы.
3. **Что такое `# noqa`.** Точечное подавление конкретного правила на строке;
   уместно, когда срабатывание — доказанное ложное или неприменимое, с
   письменным обоснованием рядом. Глобальное отключение правил — плохая
   практика.
4. **Почему `mypy --strict` может «сломать» сборку.** Он требует аннотаций,
   запрещает неявный `Any`, возврат `Any`, неполные типы и т. п. Это не повод
   отключать strict: правильнее исправить типы (как сделано в `src/`), а
   ослабления применять только к тестам/сторонним модулям.
5. **Что статический анализ не находит.** Семантические ошибки бизнес-логики
   (неверная формула скидки), неверные ожидаемые значения, ошибки в
   алгоритмах, проблемы производительности, несоответствие ТЗ. Это ловят
   тесты и ревью.
6. **Зачем baseline.** Это снимок «до» для объективного сравнения, оценки
   прогресса и защиты от случайных/непреднамеренных изменений; без него
   нельзя доказать, что исправления реально снизили число проблем.
7. **Чем опасны мутабельные аргументы по умолчанию.** Список/словарь создаётся
   один раз при определении функции и разделяется между вызовами; изменения
   накапливаются и протекают в следующие вызовы. Нужно использовать `None` и
   создавать объект внутри функции.
8. **Почему `except:` — плохо.** Он перехватывает всё, включая `KeyboardInterrupt`
   и `SystemExit`, скрывает реальные причины ошибок и затрудняет отладку.
   Нужно перехватывать конкретные исключения.

## 13. Выводы

В ходе работы освоен полный цикл статического анализа: снятие baseline,
классификация 23 замечаний, исправление реальных дефектов, расширение правил
ruff (`PL`, `PT`, `N`), включение `mypy --strict` для `src/`, точечная работа
с ложными срабатываниями и автоматизация в CI.

- **Что ловят линтеры/анализаторы:** неиспользуемые импорты и переменные,
  `eval`, `md5`, hardcoded-пароль, bare `except`, `== None`, `type() ==`,
  мутабельные default-аргументы, длинные строки, мёртвый код, магические
  числа (`PLR2004`), стиль pytest (`PT`), именование (`N`), отсутствие
  аннотаций (`mypy --strict`).
- **Что ловится только тестами:** правильность бизнес-логики (формула скидки,
  корректность SHA-256, обработка битого/не-объектного JSON, поведение
  `authenticate` без переменной окружения, отказ `literal_eval` исполнять
  код). Линтеры не знают, каким должен быть результат.
- **Где были ложные срабатывания:** `S311`/`B311` для `random.choice` в
  некриптографической функции, `S101` для `assert` в тестах, `PLR2004` для
  ожидаемых чисел в тестах. Все они подавлены точечно и с обоснованием.
- **Главный практический вывод:** статический анализ — дешёвая «гигиена кода»,
  но он не заменяет тесты и ревью; максимальный эффект даёт связка
  «линтер + типы + безопасность + тесты + CI».

## Приложение А. Полные выводы baseline

### A.1. `ruff check .` и `ruff format --check .`

```text
src\__init__.py:1:50: W292 [*] No newline at end of file
  |
1 | """Пакет с исходным кодом лабораторной работы."""
  |                                                   W292
  |
  = help: Add trailing newline

src\legacy_module.py:6:1: I001 [*] Import block is un-sorted or un-formatted
   |
 4 |   """
 5 |
 6 | / import os
 7 | | import sys
 8 | | import json
 9 | | import hashlib
10 | | import random
11 | | from typing import Optional
12 | |
13 | |
14 | | ADMIN_PASSWORD = "SuperSecret123"  # намеренная проблема безопасности
   | |_^ I001
   |
   = help: Organize imports

src\legacy_module.py:7:8: F401 [*] `sys` imported but unused
  |
6 | import os
7 | import sys
  |        ^^^ F401
8 | import json
9 | import hashlib
  |
  = help: Remove unused import: `sys`

src\legacy_module.py:11:20: F401 [*] `typing.Optional` imported but unused
   |
 9 | import hashlib
10 | import random
11 | from typing import Optional
   |                    ^^^^^^^^ F401
   |
   = help: Remove unused import: `typing.Optional`

src\legacy_module.py:14:18: S105 Possible hardcoded password assigned to: "ADMIN_PASSWORD"
   |
14 | ADMIN_PASSWORD = "SuperSecret123"  # намеренная проблема безопасности
   |                  ^^^^^^^^^^^^^^^^ S105
   |

src\legacy_module.py:17:49: B006 Do not use mutable data structures for argument defaults
   |
17 | def calculate_discount(price, discount=0, items=[]):
   |                                                 ^^ B006
18 |     """Считает цену со скидкой. TODO: переписать нормально."""
19 |     if price == None:
   |
   = help: Replace with `None`; initialize within function

src\legacy_module.py:19:17: E711 Comparison to `None` should be `cond is None`
   |
17 | def calculate_discount(price, discount=0, items=[]):
18 |     """Считает цену со скидкой. TODO: переписать нормально."""
19 |     if price == None:
   |                 ^^^^ E711
20 |         return 0
21 |     if discount < 0 or discount > 100:
   |
   = help: Replace with `cond is None`

src\legacy_module.py:25:12: RET504 Unnecessary assignment to `result` before `return` statement
   |
23 |     items.append(price)
24 |     result = price - (price * discount / 100)
25 |     return result
   |            ^^^^^^ RET504
   |
   = help: Remove unnecessary assignment

src\legacy_module.py:32:16: RET504 Unnecessary assignment to `data` before `return` statement
   |
30 |         with open(path) as f:
31 |             data = json.load(f)
32 |         return data
   |                ^^^^ RET504
33 |     except:
34 |         return {}
   |
   = help: Remove unnecessary assignment

src\legacy_module.py:33:5: E722 Do not use bare `except`
   |
31 |             data = json.load(f)
32 |         return data
33 |     except:
   |     ^^^^^^ E722
34 |         return {}
   |

src\legacy_module.py:39:5: SIM103 Return the condition `password == ADMIN_PASSWORD` directly
   |
37 |   def authenticate(user, password):
38 |       # FIXME: так нельзя делать
39 |       if password == ADMIN_PASSWORD:
   |  _____^
40 | |         return True
41 | |     return False
   | |________________^ SIM103
   |
   = help: Replace with `return password == ADMIN_PASSWORD`

src\legacy_module.py:46:12: S307 Use of possibly insecure function; consider using `ast.literal_eval`
   |
44 | def get_user_input(prompt):
45 |     value = input(prompt)
46 |     return eval(value)
   |            ^^^^^^^^^^^ S307
   |

src\legacy_module.py:50:8: E721 Use `is` and `is not` for type comparisons, or `isinstance()` for isinstance checks
   |
49 | def compute_hash(data):
50 |     if type(data) == str:
   |        ^^^^^^^^^^^^^^^^^ E721
51 |         data = data.encode()
52 |     return hashlib.md5(data).hexdigest()
   |

src\legacy_module.py:52:12: S324 Probable use of insecure hash functions in `hashlib`: `md5`
   |
50 |     if type(data) == str:
51 |         data = data.encode()
52 |     return hashlib.md5(data).hexdigest()
   |            ^^^^^^^^^^^ S324
   |

src\legacy_module.py:57:15: B007 Loop control variable `dirs` not used within loop body
   |
55 | def list_files(directory):
56 |     result = []
57 |     for root, dirs, files in os.walk(directory):
   |               ^^^^ B007
58 |         for name in files:
59 |             full = os.path.join(root, name)
   |
   = help: Rename unused `dirs` to `_dirs`

src\legacy_module.py:65:12: S311 Standard pseudo-random generators are not suitable for cryptographic purposes
   |
64 | def pick_random(items):
65 |     return random.choice(items)
   |            ^^^^^^^^^^^^^^^^^^^^ S311
   |

src\legacy_module.py:69:5: SIM102 Use a single `if` statement instead of nested `if` statements
   |
68 |   def process(data):
69 |       if len(data) > 0:
   |  _____^
70 | |         if data is not None:
   | |____________________________^ SIM102
71 |               return [x for x in data if x]
72 |       return []
   |
   = help: Combine `if` statements using `and`

src\legacy_module.py:80:5: F841 Local variable `unused` is assigned to but never used
   |
78 |     print(message)
79 |     print(f"The total is {total}")
80 |     unused = total * 2
   |     ^^^^^^ F841
81 |     return total
   |
   = help: Remove assignment to unused variable `unused`

src\legacy_module.py:81:17: W292 [*] No newline at end of file
   |
79 |     print(f"The total is {total}")
80 |     unused = total * 2
81 |     return total
   |                  W292
   |
   = help: Add trailing newline

tests\__init__.py:1:23: W292 [*] No newline at end of file
  |
1 | """Пакет с тестами."""
  |                        W292
  |
  = help: Add trailing newline

tests\test_legacy_module.py:24:29: W292 [*] No newline at end of file
   |
23 | def test_process_empty():
24 |     assert process([]) == []
   |                              W292
   |
   = help: Add trailing newline

Found 21 errors.
[*] 7 fixable with the `--fix` option (8 hidden fixes can be enabled with the `--unsafe-fixes` option).
Would reformat: src\__init__.py
Would reformat: src\legacy_module.py
Would reformat: tests\__init__.py
Would reformat: tests\test_legacy_module.py
4 files would be reformatted
```

### A.2. `mypy src`

```text
Success: no issues found in 2 source files
```

### A.3. `bandit -r src -ll`

```text
Run started:2026-12-18 17:16:49.255761

Test results:
>> Issue: [B307:blacklist] Use of possibly insecure function - consider using safer ast.literal_eval.
   Severity: Medium   Confidence: High
   CWE: CWE-78 (https://cwe.mitre.org/data/definitions/78.html)
   More Info: https://bandit.readthedocs.io/en/1.7.10/blacklists/blacklist_calls.html#b307-eval
   Location: src\legacy_module.py:46:11
45	    value = input(prompt)
46	    return eval(value)
47

--------------------------------------------------
>> Issue: [B324:hashlib] Use of weak MD5 hash for security. Consider usedforsecurity=False
   Severity: High   Confidence: High
   CWE: CWE-327 (https://cwe.mitre.org/data/definitions/327.html)
   More Info: https://bandit.readthedocs.io/en/1.7.10/plugins/b324_hashlib.html
   Location: src\legacy_module.py:52:11
51	        data = data.encode()
52	    return hashlib.md5(data).hexdigest()
53

--------------------------------------------------

Code scanned:
	Total lines of code: 59
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 2
		Medium: 1
		High: 1
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 1
		High: 3
Files skipped (0):
```

## Приложение Б. Полные выводы after

### Б.1. `ruff check .` и `ruff format --check .`

```text
All checks passed!
4 files already formatted
```

### Б.2. `mypy src`

```text
Success: no issues found in 2 source files
```

### Б.3. `bandit -r src -ll`

```text
Run started:2026-12-18 17:18:28.699496

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 89
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 1

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
```

### Б.4. `pytest -q`

```text
.......................                                                  [100%]
23 passed in 0.04s
```
