from fooocus_qwen import config


def test_external_models_have_a_dedicated_folder():
    assert config.HF_MODELS_DIR == config.PROJECT_ROOT / "models" / "huggingface"
    assert config.HF_MODELS_DIR != config.MODEL_DIR
    assert config.HF_MODELS_DIR != config.OUTPUT_DIR


def test_generated_outputs_are_separate_from_model_weights():
    assert config.OUTPUT_DIR == config.USER_DIR / "outputs"
    assert config.HF_SELECTION_FILE == config.USER_DIR / "huggingface_model.json"


def test_interface_defaults_to_russian():
    assert config.parse_args([]).lang == "ru"
