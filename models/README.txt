LOCAL MODELS
Create a subfolder per model, e.g. models/my-model/.
Place the complete compatible Qwen Image 2.1 Diffusers model there, including model_index.json and all component folders.
Run start.bat and select the model from the list. The bundled model remains available as option 0.
Not every Hugging Face model is compatible. Single .safetensors checkpoints, GGUF files and LoRA adapters are not full Diffusers pipelines. Put compatible LoRA adapters in loras/ instead.
See WINDOWS_16GB.md for installation and limitations.
