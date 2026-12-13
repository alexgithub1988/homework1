"""Анализатор логов nginx."""

import argparse
import configparser
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

LOG_NAME_PATTERN = re.compile(r"nginx-access-ui\.log-([0-9]{8})(?:\.gz)?")

DEFAULT_CONFIG: dict[str, int | str] = {
    "REPORT_SIZE": 1000,
    "LOG_DIR": "logs",
    "REPORT_DIR": "reports",
    "TEMPLATE": "templates/report.html",
}


@dataclass(frozen=True)
class LogFile:
    """Хранит путь к логу и дату из его имени."""

    path: Path
    log_date: date

    @property
    def extension(self) -> str:
        """Возвращает .gz для сжатого лога и пустую строку для обычного."""
        return ".gz" if self.path.suffix == ".gz" else ""


def load_config(path: Path | None = None) -> dict[str, int | str]:
    """Загружает настройки по умолчанию и обновляет их значениями из файла."""
    config = dict(DEFAULT_CONFIG)
    if path is None:
        return config

    parser = configparser.ConfigParser()
    with path.open(encoding="utf-8") as config_file:
        parser.read_file(config_file)

        for key, value in parser.items("settings"):
            key = key.upper()
            if key == "REPORT_SIZE":
                config[key] = int(value)
            else:
                config[key] = value

        return config


def parse_log_date(filename: str) -> date | None:
    """Извлекает дату из имени лога или возвращает None для неподходящего имени."""
    match = LOG_NAME_PATTERN.fullmatch(filename)
    if match is None:
        return None

    try:
        return date.fromisoformat(match.group(1))
    except ValueError:
        return None


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки анализатора."""
    parser = argparse.ArgumentParser(description="Анализатор логов nginx")
    parser.add_argument("--config", type=Path, help="Путь к файлу настроек INI")
    return parser.parse_args(argv)


def main() -> None:
    """Загружает настройки при запуске анализатора."""
    args = parse_args()
    try:
        load_config(args.config)
    except FileNotFoundError:
        raise SystemExit(f"Файл настроек не найден: {args.config}") from None


if __name__ == "__main__":
    main()
