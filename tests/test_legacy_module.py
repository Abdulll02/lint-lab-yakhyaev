"""Тесты для исправленного модуля legacy_module."""

import hashlib
import json
from pathlib import Path

import pytest

from src.legacy_module import (
    authenticate,
    calculate_discount,
    compute_hash,
    get_user_input,
    list_files,
    long_function,
    parse_config,
    pick_random,
    process,
    sum_five,
)


def test_calculate_discount_basic() -> None:
    assert calculate_discount(100, 10) == pytest.approx(90.0)


def test_calculate_discount_none_price() -> None:
    assert calculate_discount(None) == 0


@pytest.mark.parametrize("discount", [-1, 101])
def test_calculate_discount_invalid_discount(discount: int) -> None:
    with pytest.raises(ValueError, match="bad discount"):
        calculate_discount(100, discount)


def test_compute_hash_str() -> None:
    expected = hashlib.sha256(b"abc").hexdigest()
    assert compute_hash("abc") == expected


def test_compute_hash_bytes() -> None:
    expected = hashlib.sha256(b"abc").hexdigest()
    assert compute_hash(b"abc") == expected


def test_compute_hash_known_value() -> None:
    assert (
        compute_hash("abc")
        == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )


def test_process_empty() -> None:
    assert process([]) == []


def test_process_filters_falsy() -> None:
    assert process([1, 0, 2, "", None]) == [1, 2]


def test_process_none() -> None:
    assert process(None) == []


def test_parse_config_reads_json(tmp_path: Path) -> None:
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"a": 1}), encoding="utf-8")
    assert parse_config(config) == {"a": 1}


def test_parse_config_missing_file(tmp_path: Path) -> None:
    assert parse_config(tmp_path / "missing.json") == {}


def test_parse_config_invalid_json(tmp_path: Path) -> None:
    config = tmp_path / "broken.json"
    config.write_text("{not json", encoding="utf-8")
    assert parse_config(config) == {}


def test_parse_config_non_object_json(tmp_path: Path) -> None:
    config = tmp_path / "list.json"
    config.write_text("[1, 2, 3]", encoding="utf-8")
    assert parse_config(config) == {}


def test_authenticate_success(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ADMIN_PASSWORD", "correct-password")
    assert authenticate("admin", "correct-password") is True


def test_authenticate_wrong_password(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ADMIN_PASSWORD", "correct-password")
    assert authenticate("admin", "wrong-password") is False


def test_authenticate_without_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    assert authenticate("admin", "correct-password") is False


def test_get_user_input_parses_literal(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", lambda _prompt: "[1, 2, 3]")
    assert get_user_input("Введите данные: ") == [1, 2, 3]


def test_get_user_input_rejects_code(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", lambda _prompt: "__import__('os').getcwd()")
    with pytest.raises(ValueError, match="malformed node or string"):
        get_user_input("Введите данные: ")


def test_list_files(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "b.txt").write_text("b", encoding="utf-8")
    result = list_files(tmp_path)
    assert sorted(Path(item).name for item in result) == ["a.txt", "b.txt"]


def test_pick_random_returns_item_from_sequence() -> None:
    items = ["a", "b", "c"]
    assert pick_random(items) in items


def test_sum_five() -> None:
    # PLR2004: 15 — ожидаемый результат теста, магическое число здесь уместно.
    assert sum_five(1, 2, 3, 4, 5) == 15  # noqa: PLR2004


def test_long_function_prints_total(capsys: pytest.CaptureFixture[str]) -> None:
    # PLR2004: 15 — ожидаемый результат теста, магическое число здесь уместно.
    assert long_function(1, 2, 3, 4, 5) == 15  # noqa: PLR2004
    captured = capsys.readouterr()
    assert "15" in captured.out
