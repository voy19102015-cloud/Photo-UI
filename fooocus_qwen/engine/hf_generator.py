"""Conservative text-to-image adapter for local Diffusers pipelines.

This adapter intentionally supports text-to-image only. Qwen's reference
conditioning, editing, masks, LoRA handling and memory-residency optimisations
remain in its native engine and are not silently emulated here.
"""
from __future__ import annotations

import inspect
import random
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from PIL import Image

from ..imaging import aspect
from .generator import GeneratedImage, GenerationRequest


class HuggingFaceGenerator:
    def __init__(self, pipe, model_path: Path, family: str):
        self._pipe = pipe
        self.model_path = Path(model_path)
        self.family = family
        self._lock = threading.Lock()
        self._interrupted = False

    @classmethod
    def from_pretrained(cls, model_path: Path, family: str) -> "HuggingFaceGenerator":
        import torch
        from diffusers import DiffusionPipeline

        if not torch.cuda.is_available():
            raise RuntimeError("CUDA is required for local Hugging Face image generation.")
        use_bf16 = family in ("FLUX.1", "Stable Diffusion 3/3.5", "Qwen-Image") and torch.cuda.is_bf16_supported()
        dtype = torch.bfloat16 if use_bf16 else torch.float16
        pipe = DiffusionPipeline.from_pretrained(str(model_path), torch_dtype=dtype, local_files_only=True)
        pipe.to("cuda")
        if hasattr(pipe, "set_progress_bar_config"):
            pipe.set_progress_bar_config(disable=True)
        return cls(pipe, model_path, family)

    @property
    def pipe(self):
        return self._pipe

    @contextmanager
    def exclusive(self) -> Iterator[None]:
        with self._lock:
            yield

    def interrupt(self) -> None:
        self._interrupted = True
        if hasattr(self._pipe, "_interrupt"):
            self._pipe._interrupt = True

    def recover(self) -> None:
        # Diffusers owns device placement for this adapter; there is no
        # separate residency manager to restore after a failed inference.
        return None

    def generate(self, request: GenerationRequest, progress=None) -> list[GeneratedImage]:
        if request.references or request.source is not None or request.mask is not None:
            raise ValueError(
                f"{self.family} adapter currently supports text-to-image only; "
                "image references and editing remain available with the native Qwen model."
            )
        if request.loras:
            raise ValueError("Qwen LoRA files cannot be applied to this model family.")
        if request.styles:
            raise ValueError("Fooocus/Qwen styles are not applied to external Diffusers models.")
        if request.aspect == aspect.FOLLOW_REFERENCE:
            raise ValueError("Choose a fixed aspect ratio for text-to-image generation.")
        width, height = aspect.dimensions(request.aspect, request.preset.output_resolution)
        if not width or not height:
            raise ValueError("Could not resolve output dimensions.")
        if self._interrupted:
            self._interrupted = False

        import torch

        seed = request.seed if request.seed >= 0 else random.randrange(2**31)
        generators = [
            torch.Generator(device="cuda").manual_seed((seed + index) % (2**31))
            for index in range(request.image_number)
        ]
        call = {
            "prompt": request.prompt,
            "width": width,
            "height": height,
            "num_inference_steps": request.preset.num_inference_steps,
            "generator": generators if request.image_number > 1 else generators[0],
            "num_images_per_prompt": request.image_number,
        }
        accepted = inspect.signature(self._pipe.__call__).parameters
        accepts_kwargs = any(item.kind is inspect.Parameter.VAR_KEYWORD for item in accepted.values())
        if request.image_number > 1 and "num_images_per_prompt" not in accepted and not accepts_kwargs:
            raise ValueError("This Diffusers pipeline does not support generating multiple images in one request.")
        required_controls = ("width", "height", "num_inference_steps", "generator")
        missing_controls = [name for name in required_controls if name not in accepted and not accepts_kwargs]
        if missing_controls:
            raise ValueError(
                f"This pipeline does not expose required generation parameter(s): {', '.join(missing_controls)}"
            )
        call = {name: value for name, value in call.items() if name in accepted or accepts_kwargs}
        if "negative_prompt" in accepted or accepts_kwargs:
            call["negative_prompt"] = request.negative_prompt
        guidance = request.true_cfg_scale
        if guidance <= 1.0:
            if self.family == "FLUX.1":
                guidance = 3.5
            elif self.family.startswith("Stable Diffusion XL"):
                guidance = 7.0
            elif self.family.startswith("Stable Diffusion 1"):
                guidance = 7.5
            elif self.family.startswith("Stable Diffusion 3"):
                guidance = 4.5
            elif self.family in ("PixArt", "Kandinsky"):
                guidance = 4.5
        if "guidance_scale" in accepted or accepts_kwargs:
            call["guidance_scale"] = guidance
        elif "true_cfg_scale" in accepted:
            call["true_cfg_scale"] = guidance

        def on_step_end(pipe, step_index, timestep, callback_kwargs):
            if self._interrupted:
                pipe._interrupt = True
            if progress is not None:
                progress(0, step_index + 1, request.preset.num_inference_steps)
            return callback_kwargs

        if "callback_on_step_end" in accepted or accepts_kwargs:
            call["callback_on_step_end"] = on_step_end
        with self._lock:
            self._interrupted = False
            if hasattr(self._pipe, "_interrupt"):
                self._pipe._interrupt = False
            output = self._pipe(**call)
            if hasattr(self._pipe, "_interrupt"):
                self._pipe._interrupt = False
        images = list(output.images)
        results = []
        for index, image in enumerate(images):
            current_seed = (seed + index) % (2**31)
            results.append(GeneratedImage(
                image=image.convert("RGB") if isinstance(image, Image.Image) else image,
                seed=current_seed,
                parameters={
                    "prompt": request.prompt,
                    "negative_prompt": request.negative_prompt,
                    "seed": current_seed,
                    "width": width,
                    "height": height,
                    "steps": request.preset.num_inference_steps,
                    "model_family": self.family,
                    "model_path": str(self.model_path),
                    "pipeline": type(self._pipe).__name__,
                },
            ))
        self._interrupted = False
        return results
