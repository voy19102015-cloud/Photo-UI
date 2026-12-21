# Windows: 16 GB VRAM / 32 GB RAM

## Installation
Install Git, Python 3.12 and a current NVIDIA driver. Extract the repository into a folder with enough free disk space. Run install.bat, then start.bat. During performance setup select INT8 for the bundled model; the new default is INT8, but existing user/settings.json and setup choices take precedence. Low memory profile is selected automatically for 16 GB VRAM. Leave the Windows page file enabled. Close other GPU-heavy programs. The video engine is optional and is not installed by install.bat.

## Output
Generated images and videos are saved in downloads/YYYY-MM-DD/. The gallery uses this folder. Old user/outputs files are not moved automatically.

## Third-party models
1. Download a complete compatible Qwen Image 2.1 Diffusers model from Hugging Face, respecting its license and access requirements. Use a trusted source; do not run untrusted scripts.
2. Create models/my-model/ and put model_index.json and all component folders directly inside it (not an extra nested folder).
3. Restart start.bat. Select the numbered model in the console, or 0 for the bundled model. Only directories with model_index.json appear. This is a discovery check, not a compatibility guarantee.
4. For a custom model use a standard non-Turbo preset first. Custom models use their own full-precision weights, not the bundled INT8 transformer or cached encoder. They may exceed 16 GB VRAM or 32 GB RAM; reduce image size and close other applications. Compatibility and memory usage depend on the checkpoint. Turbo adapters and bundled quantization are specific to the original model and may not work with custom weights.

Example layout:
models/my-model/model_index.json
models/my-model/transformer/
models/my-model/text_encoder/
models/my-model/vae/
models/my-model/scheduler/
(models may require additional component folders)

A single safetensors or GGUF file is not a complete Diffusers model. Compatible LoRA adapters go in loras/; video LoRAs go in loras/video/. Arbitrary Hugging Face architectures are not supported. Do not mix unrelated model components.

Manual selection: start.bat --model-dir "models\my-model"
Self-test: .venv\Scripts\python.exe -m fooocus_qwen --selftest --model-dir "models\my-model"
Optional video: .venv\Scripts\python.exe -m fooocus_qwen --setup-video

No Windows GPU benchmark has been performed. The launcher uses localhost, no pinned memory and no preload. Existing settings may override defaults. Model downloads and video weights require substantial disk space.
