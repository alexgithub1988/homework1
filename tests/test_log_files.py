"""Тесты распознавания файлов логов nginx."""

from datetime import date
from pathlib import Path

import pytest

from log_analyzer.log_analyzer import LogFile, parse_log_date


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
