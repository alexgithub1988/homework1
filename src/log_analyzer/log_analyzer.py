"""Анализатор логов nginx."""

DEFAULT_CONFIG: dict[str, int | str] = {
    "REPORT_SIZE": 1000,
    "LOG_DIR": "logs",
    "REPORT_DIR": "reports",
    "TEMPLATE": "templates/report.html",
}
