"""Модуль с 'унаследованным' кодом.

Версия после статического анализа и исправлений (лабораторная работа 7).
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import random
import secrets
import sys
from collections.abc import Iterable, Sequence
from typing import Any, Final, TypeVar

MIN_DISCOUNT: Final = 0.0
MAX_DISCOUNT: Final = 100.0

T = TypeVar("T")


def calculate_discount(price: float | None, discount: float = 0.0) -> float:
    """Считает цену со скидкой.

    ``None`` на входе трактуется как нулевая цена.
    """
    if price is None:
        return 0.0
    if discount < MIN_DISCOUNT or discount > MAX_DISCOUNT:
        raise ValueError("bad discount")
    return price - (price * discount / 100)


def parse_config(path: str | os.PathLike[str]) -> dict[str, Any]:
    """Читает JSON-конфиг.

    При ошибке чтения или разбора, а также если JSON не является объектом,
    возвращает пустой словарь.
    """
    try:
        with open(path, encoding="utf-8") as config_file:
            data = json.load(config_file)
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    return data


def authenticate(user: str, password: str) -> bool:
    """Проверяет пароль администратора из переменной окружения."""
    expected = os.environ.get("ADMIN_PASSWORD", "")
    if not expected or not user:
        return False
    return secrets.compare_digest(password, expected)


def get_user_input(prompt: str) -> object:
    """Читает ввод пользователя и безопасно разбирает литерал."""
    value = input(prompt)
    result: object = ast.literal_eval(value)
    return result


def compute_hash(data: str | bytes) -> str:
    """Возвращает SHA-256 хеш строки или байтов в hex-виде."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def list_files(directory: str | os.PathLike[str]) -> list[str]:
    """Возвращает список полных путей ко всем файлам в каталоге."""
    result: list[str] = []
    for root, _dirs, files in os.walk(directory):
        for name in files:
            result.append(os.path.join(root, name))
    return result


def pick_random(items: Sequence[T]) -> T:
    """Выбирает случайный элемент последовательности.

    Используется для несекьюрных задач (например, выбор приза в викторине),
    поэтому генератор ``random`` здесь уместен.
    """
    # S311/B311: ложное срабатывание — выбор элемента не для криптографии.
    return random.choice(items)  # noqa: S311  # nosec B311


def process(data: Iterable[T] | None) -> list[T]:
    """Удаляет из последовательности пустые (ложные) элементы."""
    if data is None:
        return []
    return [item for item in data if item]


def sum_five(a: float, b: float, c: float, d: float, e: float) -> float:
    """Возвращает сумму пяти чисел."""
    return a + b + c + d + e


def format_total(total: float) -> str:
    """Формирует строку с итоговой суммой."""
    return f"Сумма пяти параметров: {total}"


def long_function(
    a: float,
    b: float,
    c: float,
    d: float,
    e: float,
) -> float:
    """Считает и печатает сумму пяти параметров."""
    total = sum_five(a, b, c, d, e)
    print(format_total(total))
    return total
