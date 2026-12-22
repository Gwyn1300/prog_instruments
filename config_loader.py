from pathlib import Path
from omegaconf import DictConfig, OmegaConf


CONFIG_DIR = Path(__file__).resolve().parent / "config"


def load_config(environment: str | None = None) -> DictConfig:
    """Загружает базовые настройки и объединяет их с настройками окружения.

    Args:
        environment: Название окружения: dev или prod.
            Если значение не указано, используется окружение из config.yaml.

    Returns:
        Объединённая конфигурация OmegaConf.

    Raises:
        ValueError: Если указано неизвестное окружение.
    """
    main_config = OmegaConf.load(CONFIG_DIR / "config.yaml")
    defaults = main_config.defaults

    selected_environment = (
        environment or defaults.environments
    )

    if selected_environment not in ("dev", "prod"):
        raise ValueError(
            f"Неизвестное окружение: {selected_environment}"
        )

    parser_tests_config = OmegaConf.load(
        CONFIG_DIR
        / "parser_tests"
        / f"{defaults.parser_tests}.yaml"
    )

    diagnostics_config = OmegaConf.load(
        CONFIG_DIR
        / "diagnostics"
        / f"{defaults.diagnostics}.yaml"
    )

    environment_config = OmegaConf.load(
        CONFIG_DIR
        / "environments"
        / f"{selected_environment}.yaml"
    )

    return OmegaConf.merge(
        parser_tests_config,
        diagnostics_config,
        environment_config,
    )