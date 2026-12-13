"""Тесты загрузки настроек анализатора логов."""

from pathlib import Path

import pytest

from log_analyzer.log_analyzer import DEFAULT_CONFIG, load_config, parse_args


def test_default_config_values() -> None:
    """Проверяет, что по умолчанию в отчёт попадает до 1000 URL."""
    assert DEFAULT_CONFIG["REPORT_SIZE"] == 1000


def test_load_config_without_path() -> None:
    """Проверяет, что без пути к файлу load_config возвращает настройки по умолчанию."""
    config = load_config()
    assert config == DEFAULT_CONFIG


def test_load_config_with_file(tmp_path: Path) -> None:
    """Проверяет, что значения из файла заменяют только указанные настройки."""
    config_path = tmp_path / "config.ini"
    config_path.write_text(
        "[settings]\nREPORT_SIZE = 500\nLOG_DIR = custom\n",
        encoding="utf-8",
    )

    config = load_config(config_path)

    assert config["REPORT_SIZE"] == 500
    assert config["LOG_DIR"] == "custom"
    assert config["REPORT_DIR"] == DEFAULT_CONFIG["REPORT_DIR"]
    assert config["TEMPLATE"] == DEFAULT_CONFIG["TEMPLATE"]


def test_load_config_missing_file(tmp_path: Path) -> None:
    """Проверяет, что при отсутствии указанного файла возникает FileNotFoundError."""
    config_path = tmp_path / "missing.ini"

    with pytest.raises(FileNotFoundError):
        load_config(config_path)


def test_parse_args_without_config() -> None:
    """Проверяет, что без --config путь к файлу равен None."""
    assert parse_args([]).config is None


def test_parse_args_with_config() -> None:
    """Проверяет, что --config преобразует строку пути в объект Path."""
    args = parse_args(["--config", "settings.ini"])
    assert args.config == Path("settings.ini")
