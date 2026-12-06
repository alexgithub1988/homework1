from log_analyzer.log_analyzer import DEFAULT_CONFIG


def test_default_config_values() -> None:
    assert DEFAULT_CONFIG["REPORT_SIZE"] == 1000
