# Photo UI

**English (US)** · [Русский](README.ru.md)

Photo UI is a local image-generation and image-editing studio that runs in your web browser. It combines the familiar, straightforward workflow of Fooocus with the Qwen-Image-2.1 model.

You can create images from text, edit existing pictures, use reference images, expand a canvas, and keep your results in a gallery. The interface is designed to stay simple: the main workspace is easy to use, while advanced controls are available when you need them.

> **Images only:** video generation is not part of the current Photo UI interface.

![Photo UI image examples](docs/images/showcase.webp)

## What you can do

- **Create images from text.** Describe the image, choose a quality preset and aspect ratio, and generate.
- **Improve a prompt with AI Boost.** An optional language model can expand a short idea into a more detailed image prompt.
- **Translate prompts for the image model.** Turn on **Model translation** to translate the effective prompt into English before generation. Your original text stays in the prompt field.
- **Use reference images.** Add images to guide the result. Reference tags such as `<image1>` can be used in your prompt.
- **Edit pictures.** Use a mask or other editing tools to describe what should change.
- **Expand the canvas.** Extend an image beyond its original edges.
- **Use LoRA files.** Add compatible LoRA files and adjust their weights.
- **Keep and reuse your work.** Generated images are saved with their generation settings.

The main model is Qwen-Image-2.1. You can also download supported third-party Hugging Face / Diffusers models from the model manager. Those additional models currently support text-to-image generation only; they do not provide the full editing and reference-image workflow.

## Screenshots

The images below show the application interface and example workflows.

![Generate workspace](docs/images/generate.webp)

![Edit with a mask](docs/images/edit-mask.webp)

![Gallery](docs/images/gallery.webp)

## What you need

- **Windows 10/11** or a compatible Linux system.
- **An NVIDIA graphics card with CUDA support.** Image generation is designed for GPU use; CPU-only generation is not recommended.
- **Python 3.12 or 3.13** and enough free disk space for the model files.
- A stable internet connection for the initial setup and model downloads.

Model files are large. The main model can require around 33 GB of disk space, depending on the selected precision and components. Make sure you have room before installing.

## Install on Windows

1. Download or clone this repository.
2. Open the project folder.
3. Double-click **`install.bat`** and wait for setup to finish.
4. When installation is complete, double-click **`run.bat`**.
5. Your browser will open the Photo UI page.

The installer creates a local Python environment, installs the required packages, and downloads the model files needed for the selected setup. You do not need to use PowerShell manually.

## Install on Linux

From the project folder, open a terminal and run:

```bash
./install.sh
./run.sh
```

The scripts create the environment and start the browser interface.

## First launch

1. Wait for the model to load.
2. Enter a description in the prompt field.
3. Choose a quality preset and image shape.
4. Select **Generate**.
5. Your result appears in the workspace and is saved to the gallery.

You can switch the interface between Russian and English at any time.

## AI Boost and Model translation

These are two separate options:

- **AI Boost** rewrites and expands your prompt. It uses the language model endpoint configured in Settings.
- **Model translation** translates the prompt into English before it is sent to the image model. It does not replace the text shown in your prompt field.

Both options are optional and use the configured language-model service. If you do not configure one, you can still use the normal image-generation workflow without them.

## Your own models and LoRAs

### The built-in model

When you run `install.bat`, Photo UI downloads the built-in Qwen-Image-2.1 model into `Qwen-Image-2.1/`. It is the default model; you do not need to find it or add it through the Hugging Face manager. The installer also asks you to choose a performance profile and optionally configure an external language-model server. If you skip the language server, image generation still works, but AI Boost and Model translation will not.

### Add a model from Hugging Face

1. Open [Hugging Face Models](https://huggingface.co/models) and choose a model that provides a Diffusers text-to-image pipeline.
2. Check that its repository contains `model_index.json` and uses a supported pipeline class.
3. Copy the repository ID in `owner/name` format—not the page URL or a single file name.
4. In Photo UI, open **Settings** and expand the Hugging Face model manager.
5. Paste the ID, optionally enter an HF token for a gated model, and select **Download model**.
6. After the download, refresh the list, select the model, and select **Activate**.
7. To switch back, select **Switch back to Qwen**.

External models are stored separately in `models/huggingface/`. A download starts only after you select the download button. For gated models, request access on Hugging Face first and review the model's license.

Supported pipeline classes include Qwen Image, FLUX.1, Stable Diffusion 1.x/2.x, SDXL, SD3/3.5, PixArt, and Kandinsky V2.2. Compatibility is determined by the actual `_class_name` in `model_index.json`, not just the model's display name.

**External-model limitations:** the current adapter supports text-to-image only. Reference images, editing/masks, Fooocus styles, and LoRAs are not supported by this adapter. CUDA is required, and the model must fit the available GPU/system memory for its pipeline. Not every Hugging Face model is compatible, and a successful download does not guarantee that inference will work.

### Your own LoRAs

For native Qwen-Image-2.1, place `.safetensors` LoRA files in the project-level `loras/` folder. On the **Generate** and **Edit** tabs, open **Advanced → LoRA**. There are five slots; enable a file and set its weight from −2 to 2. Use the refresh button to rescan the folder. You can point to another folder with the `--lora-dir path` launch option.

Supported formats include Diffusers/PEFT, DiffSynth, ComfyUI, ai-toolkit, and Kohya. LoRAs must be made specifically for **Qwen-Image 2.1**; LoRAs for Qwen-Image 1, 2512, Edit, SDXL, and FLUX are not interchangeable. DoRA, LoKr, and LoHa are not supported. The external Diffusers adapter does not apply LoRAs; switch back to native Qwen to use them.

## Additional Hugging Face models

The model manager lets you download compatible third-party models when you choose to. Downloads do not start automatically.

A repository must contain a supported Diffusers text-to-image pipeline. This is not a universal loader for every Hugging Face repository or single-file checkpoint. Additional models currently support text-to-image generation only.

## Where your files are stored

- Main Qwen model: `Qwen-Image-2.1/`
- Additional downloaded models: `models/huggingface/`
- Generated images: `user/outputs/`
- Saved prompts: `user/prompts/`
- Logs: `logs/`

Your generated images and downloaded models stay in the project folders on your computer.

## Troubleshooting

- **The browser page does not open:** check the console window started by `run.bat`. It displays startup errors.
- **CUDA or GPU is not detected:** update your NVIDIA driver and make sure the installed PyTorch build supports your CUDA setup.
- **There is not enough disk space:** model downloads are large; free up space and run the installer again if a download was interrupted.
- **AI Boost or Model translation does not work:** check the language-model server address and connection in Settings. These options require a compatible, running language-model service.

For a bug report, include your operating system, GPU model, the error from the console, and the steps that caused it. Do not post access tokens or private prompts.

## Credits

Photo UI is based on [Fooocus-Qwen-Image-2.1](https://github.com/ogoun/fooocus-qwen-image-2.1). Thank you to the original project and its author for the foundation and inspiration. ❤️

## Project and development

Photo UI is an open-source project. The application is built with Python, Gradio, PyTorch, and Hugging Face Diffusers.

- [Source code](https://github.com/voy19102015-cloud/test-)
- [Report a bug](https://github.com/voy19102015-cloud/test-/issues)
- [Usage guide](docs/USAGE.md)
- [API guide](docs/API.md)

See [LICENSE](LICENSE) for license details.
