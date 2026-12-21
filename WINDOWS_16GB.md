# Windows: 16 GB RAM

Run install.bat once, then start.bat. Requires Git, Python 3.12 (or 3.13), an NVIDIA GPU and compatible drivers. The installer uses the existing CUDA 12.8 dependency index. Model downloads require substantial disk space. Choose a suitable precision in the performance setup. Video engine is optional and is not installed by this script; use .venv\Scripts\python.exe -m fooocus_qwen --setup-video if desired.

The launcher uses Russian UI, localhost, no pinned memory and no preload. These settings reduce startup memory pressure but do not guarantee generation fits in 16 GB RAM. First generation may take longer. Close other memory-heavy applications and leave the Windows page file enabled. Override options by passing arguments to start.bat.

Put compatible LoRA files in loras. For another folder use start.bat --lora-dir "D:\\Models\\loras". Arbitrary Hugging Face model architectures are not supported by this launcher.

These scripts have not been tested on a Windows GPU machine.
