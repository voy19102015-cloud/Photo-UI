"""Browser-managed Hugging Face model catalogue.

No model is downloaded or loaded at import/startup. Downloads happen only
when the UI's explicit download action calls download_model. A model being
present on disk does not imply that the generation engine can run it.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

MODEL_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,95}/[A-Za-z0-9][A-Za-z0-9._-]{0,95}$")

SUPPORTED_PIPELINES: dict[str, tuple[str, ...]] = {
    "Qwen-Image": ("QwenImagePipeline", "QwenImage21Pipeline"),
    "FLUX.1": ("FluxPipeline", "FluxFillPipeline", "FluxImg2ImgPipeline"),
    "Stable Diffusion XL": ("StableDiffusionXLPipeline", "StableDiffusionXLImg2ImgPipeline"),
    "Stable Diffusion 1.x/2.x": ("StableDiffusionPipeline", "StableDiffusionImg2ImgPipeline", "StableDiffusionInpaintPipeline"),
    "Stable Diffusion 3/3.5": ("StableDiffusion3Pipeline", "StableDiffusion3Img2ImgPipeline"),
    "PixArt": ("PixArtAlphaPipeline", "PixArtSigmaPipeline"),
    "Kandinsky": ("KandinskyV22Pipeline", "KandinskyV22Img2ImgPipeline"),
}
_PIPELINE_TO_FAMILY = {p: family for family, pipelines in SUPPORTED_PIPELINES.items() for p in pipelines}


class ModelManagerError(ValueError):
    """Invalid, incomplete, or unsupported model."""


@dataclass(frozen=True)
class ModelInfo:
    path: Path
    pipeline: str
    family: str


def validate_repo_id(repo_id: str) -> str:
    value = (repo_id or "").strip()
    if not MODEL_ID_RE.fullmatch(value):
        raise ModelManagerError("Use a Hugging Face repository ID in owner/model format.")
    return value


def inspect_model(path: Path) -> ModelInfo:
    root = Path(path).expanduser().resolve()
    index = root / "model_index.json"
    if not root.is_dir() or not index.is_file():
        raise ModelManagerError(f"No Diffusers model_index.json found in {root}")
    try:
        data = json.loads(index.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ModelManagerError(f"Cannot read model_index.json: {error}") from error
    pipeline = data.get("_class_name")
    family = _PIPELINE_TO_FAMILY.get(pipeline)
    if not family:
        supported = ", ".join(sorted(_PIPELINE_TO_FAMILY))
        raise ModelManagerError(f"Unsupported Diffusers pipeline {pipeline!r}. Supported classes: {supported}")
    components = [\n        name for name, value in data.items()\n        if not name.startswith("_") and isinstance(value, list)\n        and len(value) == 2 and value[0] is not None and value[1] is not None\n    ]
    missing = [name for name in components if not (root / name).exists()]
    if missing:
        raise ModelManagerError(f"Incomplete model folder; missing component(s): {', '.join(missing[:5])}")
    return ModelInfo(root, pipeline, family)


def local_models(root: Path) -> list[ModelInfo]:
    found: list[ModelInfo] = []
    root = Path(root).expanduser()
    if not root.is_dir():
        return found
    for child in sorted(root.iterdir(), key=lambda item: item.name.casefold()):
        if child.is_dir():
            try:
                found.append(inspect_model(child))
            except ModelManagerError:
                continue
    return found


def download_model(repo_id: str, root: Path, token: str | None = None) -> Path:
    """Explicit, blocking download; called only by a user-triggered UI event."""
    repo_id = validate_repo_id(repo_id)
    destination_root = Path(root).expanduser().resolve()
    destination_root.mkdir(parents=True, exist_ok=True)
    destination = (destination_root / repo_id.replace("/", "--")).resolve()
    if destination_root not in destination.parents:
        raise ModelManagerError("Invalid model destination.")
    if (destination / "model_index.json").is_file():
        inspect_model(destination)
        return destination
    from huggingface_hub import snapshot_download
    snapshot_download(repo_id=repo_id, local_dir=str(destination), token=token or None,
                      ignore_patterns=[".git*"], max_workers=4)
    inspect_model(destination)
    return destination


def selected_model(selection_file: Path) -> ModelInfo | None:
    """Return the explicitly selected local model, or None for native Qwen."""
    selection_file = Path(selection_file)
    try:
        raw = json.loads(selection_file.read_text(encoding="utf-8"))
        path = raw.get("path") if isinstance(raw, dict) else None
    except FileNotFoundError:
        return None
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ModelManagerError(f"Cannot read active model selection: {error}") from error
    if not path:
        return None
    return inspect_model(Path(path))


def select_model(path: Path | None, selection_file: Path) -> None:
    """Persist an explicit local model choice; None restores native Qwen."""
    selection_file = Path(selection_file)
    if path is None:
        selection_file.unlink(missing_ok=True)
        return
    info = inspect_model(Path(path))
    selection_file.parent.mkdir(parents=True, exist_ok=True)
    temporary = selection_file.with_suffix(".tmp")
    temporary.write_text(json.dumps({"path": str(info.path)}, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(selection_file)
