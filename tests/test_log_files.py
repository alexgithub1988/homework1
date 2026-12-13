"""Тесты распознавания файлов логов nginx."""

import gzip
import os
from datetime import date
from pathlib import Path

import pytest

from log_analyzer.log_analyzer import (
    LogFile,
    find_latest_log,
    parse_log_date,
    read_log_lines,
)


@pytest.mark.parametrize("suffix", ["", ".gz"])
def test_parse_log_date(suffix: str) -> None:
    """Извлекает дату из имени обычного или сжатого лога."""
    assert parse_log_date(f"nginx-access-ui.log-20170630{suffix}") == date(2017, 6, 30)


@pytest.mark.parametrize(
    "filename",
    [
        "nginx-access-ui.log-20170630.bz2",
        "nginx-access-api.log-20170630",
        "nginx-access-ui.log-20170230",
    ],
)
def test_skip_invalid_log_name(filename: str) -> None:
    """Пропускает неподходящие имена и несуществующие даты."""
    assert parse_log_date(filename) is None


@pytest.mark.parametrize("suffix", ["", ".gz"])
def test_log_file_extension(suffix: str) -> None:
    """Проверяет расширение обычного и сжатого лога."""
    path = Path(f"nginx-access-ui.log-20170630{suffix}")
    log = LogFile(path, date(2017, 6, 30))
    assert log.extension == suffix


@pytest.mark.parametrize("suffix", ["", ".gz"])
def test_find_latest_log(tmp_path: Path, suffix: str) -> None:
    """Проверяет выбор по дате в имени независимо от времени изменения файла."""
    newest = tmp_path / f"nginx-access-ui.log-20170630{suffix}"
    newest.touch()
    os.utime(newest, (1, 1))
    (tmp_path / "nginx-access-ui.log-20170629").touch()
    (tmp_path / "nginx-access-ui.log-20170701.bz2").touch()
    (tmp_path / "nginx-access-ui.log-20170702").mkdir()

    assert find_latest_log(tmp_path) == LogFile(newest, date(2017, 6, 30))


def test_find_latest_log_empty_directory(tmp_path: Path) -> None:
    """Проверяет, что для пустой папки поиск возвращает None."""
    assert find_latest_log(tmp_path) is None


@pytest.mark.parametrize("suffix", ["", ".gz"])
def test_read_log_lines(tmp_path: Path, suffix: str) -> None:
    """Проверяет порядок строк и чтение последней строки без переноса."""
    path = tmp_path / f"nginx-access-ui.log-20170630{suffix}"
    data = "первая строка\nвторая строка".encode("utf-8")
    path.write_bytes(gzip.compress(data) if suffix else data)
    log = LogFile(path, date(2017, 6, 30))

    assert list(read_log_lines(log)) == ["первая строка\n", "вторая строка"]
