import pytest
from config_loader import load_config

def pytest_addoption(parser):
    """Добавляет параметр выбора конфигурационного окружения."""
    parser.addoption(
        "--test-env",
        action="store",
        choices=("dev", "prod"),
        default=None,
        help="Выбор окружения тестирования: dev или prod.",
    )

def pytest_configure(config):
    """Применяет настройки выбранного окружения к pytest."""
    environment = config.getoption("test_env")
    settings = load_config(environment)

    config.option.verbose = settings.diagnostics.verbosity
    config.option.showlocals = settings.diagnostics.show_locals
    config.option.tbstyle = settings.diagnostics.traceback
    config.option.maxfail = settings.execution.max_failures