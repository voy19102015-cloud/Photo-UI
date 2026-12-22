from __future__ import annotations

import json

import pytest

from fooocus_qwen.engine import hf_models


def test_repo_id_validation():
    assert hf_models.validate_repo_id(" black-forest-labs/FLUX.1-schnell ") == "black-forest-labs/FLUX.1-schnell"
    for value in ("", "owner", "../model/name", "owner/model/extra", "https://huggingface.co/a/b"):
        with pytest.raises(hf_models.ModelManagerError):
            hf_models.validate_repo_id(value)


def test_inspect_supported_diffusers_model(tmp_path):
    root = tmp_path / "sdxl"
    root.mkdir()
    (root / "unet").mkdir()
    (root / "vae").mkdir()
    (root / "model_index.json").write_text(json.dumps({
        "_class_name": "StableDiffusionXLPipeline",
        "unet": ["diffusers", "UNet2DConditionModel"],
        "vae": ["diffusers", "AutoencoderKL"],
    }), encoding="utf-8")
    info = hf_models.inspect_model(root)
    assert info.family == "Stable Diffusion XL"
    assert info.pipeline == "StableDiffusionXLPipeline"



def test_inspect_rejects_img2img_pipeline(tmp_path):
    (tmp_path / "model_index.json").write_text(json.dumps({
        "_class_name": "FluxImg2ImgPipeline",
    }), encoding="utf-8")
    with pytest.raises(hf_models.ModelManagerError, match="Unsupported"):
        hf_models.inspect_model(tmp_path)


def test_inspect_rejects_unknown_pipeline(tmp_path):
    (tmp_path / "model_index.json").write_text(json.dumps({"_class_name": "CustomPipeline"}), encoding="utf-8")
    with pytest.raises(hf_models.ModelManagerError, match="Unsupported"):
        hf_models.inspect_model(tmp_path)


def test_inspect_rejects_incomplete_model(tmp_path):
    (tmp_path / "model_index.json").write_text(json.dumps({
        "_class_name": "FluxPipeline",
        "transformer": ["diffusers", "FluxTransformer2DModel"],
    }), encoding="utf-8")
    with pytest.raises(hf_models.ModelManagerError, match="missing"):
        hf_models.inspect_model(tmp_path)


def test_local_models_skips_invalid_folders(tmp_path):
    valid = tmp_path / "valid"
    valid.mkdir()
    (valid / "transformer").mkdir()
    (valid / "model_index.json").write_text(json.dumps({
        "_class_name": "FluxPipeline",
        "transformer": ["diffusers", "FluxTransformer2DModel"],
    }), encoding="utf-8")
    (tmp_path / "partial").mkdir()
    assert [item.path.name for item in hf_models.local_models(tmp_path)] == ["valid"]



def test_explicit_selection_persists_and_can_be_cleared(tmp_path):
    model = tmp_path / "model"
    model.mkdir()
    (model / "unet").mkdir()
    (model / "model_index.json").write_text(json.dumps({
        "_class_name": "StableDiffusionPipeline",
        "unet": ["diffusers", "UNet2DConditionModel"],
    }), encoding="utf-8")
    selection = tmp_path / "user" / "active.json"
    assert hf_models.selected_model(selection) is None
    hf_models.select_model(model, selection)
    assert hf_models.selected_model(selection).path == model.resolve()
    hf_models.select_model(None, selection)
    assert hf_models.selected_model(selection) is None


def test_selection_rejects_invalid_model_without_writing(tmp_path):
    selection = tmp_path / "active.json"
    with pytest.raises(hf_models.ModelManagerError):
        hf_models.select_model(tmp_path / "missing", selection)
    assert not selection.exists()
