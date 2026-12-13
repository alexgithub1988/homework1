"""Анализатор логов nginx."""

import argparse
import configparser
import gzip
import re
from collections.abc import Iterator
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


def find_latest_log(log_dir: Path) -> LogFile | None:
    """За один проход находит лог с самой поздней датой в имени."""
    latest: LogFile | None = None

    for path in log_dir.iterdir():
        log_date = parse_log_date(path.name)
        if log_date is None or not path.is_file():
            continue

        if latest is None or log_date > latest.log_date:
            latest = LogFile(path, log_date)

    return latest


def read_log_lines(log: LogFile) -> Iterator[str]:
    """Читает обычный или сжатый лог по одной строке."""
    if log.extension == ".gz":
        with gzip.open(log.path, "rt", encoding="utf-8") as compressed:
            yield from compressed
    else:
        with log.path.open(encoding="utf-8") as plain:
            yield from plain


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки анализатора."""
    parser = argparse.ArgumentParser(description="Анализатор логов nginx")
    parser.add_argument("--config", type=Path, help="Путь к файлу настроек INI")
    return parser.parse_args(argv)


def main() -> None:
    """Загружает настройки и находит самый свежий лог."""
    args = parse_args()
    try:
        config = load_config(args.config)
    except FileNotFoundError:
        raise SystemExit(f"Файл настроек не найден: {args.config}") from None

    log_dir = Path(str(config["LOG_DIR"]))
    try:
        latest = find_latest_log(log_dir)
    except OSError as error:
        raise SystemExit(f"Не удалось прочитать папку логов: {error}") from None

    if latest is None:
        print(f"В папке {log_dir} нет подходящих логов.")
        return

    print(f"Самый свежий лог: {latest.path}")


if __name__ == "__main__":
    main()
