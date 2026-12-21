# Windows: 16 GB RAM

Run install.bat once, then start.bat. Requires Git, Python 3.12 (or 3.13), an NVIDIA GPU and compatible drivers. The installer uses the existing CUDA 12.8 dependency index. Model downloads require substantial disk space. Choose a suitable precision in the performance setup. Video engine is optional and is not installed by this script; use .venv\Scripts\python.exe -m fooocus_qwen --setup-video if desired.

The launcher uses Russian UI, localhost, no pinned memory and no preload. These settings reduce startup memory pressure but do not guarantee generation fits in 16 GB RAM. First generation may take longer. Close other memory-heavy applications and leave the Windows page file enabled. Override options by passing arguments to start.bat.

Put compatible LoRA files in loras. For another folder use start.bat --lora-dir "D:\\Models\\loras". Arbitrary Hugging Face model architectures are not supported by this launcher.

These scripts have not been tested on a Windows GPU machine.

## Local models

The launcher accepts an alternate compatible Diffusers model directory:

    start.bat --model-dir "models\my-model"
    .venv\Scripts\python.exe -m fooocus_qwen --selftest --model-dir "models\my-model"

The directory must contain model_index.json and the Qwen Image 2.1 component folders.
This is not a generic Hugging Face model loader. The existing quantization and
Turbo adapters are specific to Qwen Image 2.1. Use compatible weights only.
The standard installer downloads the original model, not your custom model.
The self-test also checks optional pose weights and may report them missing.
Do not assume 16 GB system RAM is sufficient for all presets. The existing
low-memory profile is selected automatically for GPUs below 20 GiB; choose INT8
in the performance setup for a 16 GB GPU, or a smaller GGUF if needed.
No GPU performance or memory measurements have been performed for this branch.
