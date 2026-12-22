"""Проверки разбора аргументов и путей приложения."""

from fooocus_qwen import config


def test_defaults_listen_on_all_interfaces():
    # Оболочка должна быть доступна из локальной сети без дополнительных ключей.
    cfg = config.parse_args([])
    assert cfg.host == "0.0.0.0"
    assert cfg.port == 7865
    assert cfg.lang == "ru", "интерфейс по умолчанию — русский"
    assert cfg.pin_memory is True
    assert cfg.preset == "MiddleQuality"


def test_arguments_override_defaults():
    cfg = config.parse_args(["--host", "127.0.0.1", "--port", "8000", "--lang", "en", "--no-pin-memory"])
    assert cfg.host == "127.0.0.1"
    assert cfg.port == 8000
    assert cfg.lang == "en"
    assert cfg.pin_memory is False


def test_model_dir_points_at_downloaded_weights():
    assert config.MODEL_DIR == config.PROJECT_ROOT / "Qwen-Image-2.1"
    assert (config.MODEL_DIR / "model_index.json").is_file()


def test_external_models_and_user_outputs_are_separate():
    assert config.HF_MODELS_DIR == config.PROJECT_ROOT / "models" / "huggingface"
    assert config.OUTPUT_DIR == config.USER_DIR / "outputs"
    assert config.HF_MODELS_DIR != config.OUTPUT_DIR
    assert config.HF_SELECTION_FILE == config.USER_DIR / "huggingface_model.json"


def test_user_directories_are_created_on_demand():
    config.ensure_directories()
    for path in (config.OUTPUT_DIR, config.PROMPT_DIR, config.LOG_DIR, config.HF_MODELS_DIR):
        assert path.is_dir()


def test_preset_name_is_validated():
    import pytest

    with pytest.raises(SystemExit):
        config.parse_args(["--preset", "Ultra"])
