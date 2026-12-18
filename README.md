# Lint Lab: статический анализ и линтеры

![Lint & Static Analysis](https://github.com/Abdulll02/lint-lab-yakhyaev/actions/workflows/lint.yml/badge.svg)
[![Report](https://img.shields.io/badge/отчёт-REPORT.md-blue)](REPORT.md)

Лабораторная работа №7 по дисциплине «Инструменты и методы программной инженерии».

**Студент:** Яхьяев Абдуллах, 2РПОиПИИ

## Что внутри

- `src/legacy_module.py` — legacy-модуль, прошедший статический анализ и исправления.
- `tests/` — тесты pytest, закрепляющие поведение модуля.
- `pyproject.toml` — конфигурация `ruff` (включая PL, PT, N) и `mypy` (strict для `src/`).
- `.github/workflows/lint.yml` — CI: ruff, mypy, bandit, pytest и выгрузка SARIF.
- `.pre-commit-config.yaml` — локальные pre-commit-хуки.
- `reports/` — baseline- и after-выводы инструментов, SARIF-отчёт.
- `REPORT.md` — полный отчёт по лабораторной работе.

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

ruff check .
ruff format --check .
mypy src
bandit -r src -ll
pytest -q
```

## Результаты

| Инструмент | Baseline | After |
|---|---:|---:|
| `ruff check .` | 21 ошибка | 0 |
| `ruff format --check .` | 4 файла к переформатированию | 0 |
| `mypy src` | 0 (без strict) | 0 (strict для `src/`) |
| `bandit -r src -ll` | 2 (B307 Medium, B324 High) | 0 |
| `pytest -q` | 4 passed | 23 passed |

## Отчёт

Подробный отчёт с таблицей классификации проблем (23 строки), diff «до/после»,
обоснованием подавлений и скриншотами CI — в файле [REPORT.md](REPORT.md).

## CI

[Actions → Lint & Static Analysis](https://github.com/Abdulll02/lint-lab-yakhyaev/actions/workflows/lint.yml)
