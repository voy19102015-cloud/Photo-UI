"""Choose a complete local Diffusers checkpoint before starting the UI."""
from pathlib import Path
import subprocess
import sys

from . import config


def main():
    args = sys.argv[1:]
    if "--model-dir" not in args and not any(a.startswith("--model-dir=") for a in args):
        root = config.MODELS_DIR
        root.mkdir(parents=True, exist_ok=True)
        models = sorted(p for p in root.iterdir()
                        if p.is_dir() and (p / "model_index.json").is_file())
        if models:
            print("Local models (compatible Qwen Image 2.1 Diffusers only):")
            print("0. Bundled model")
            for i, p in enumerate(models, 1):
                print(f"{i}. {p.name}")
            while True:
                try:
                    choice = input("Select model [0]: ").strip() or "0"
                except EOFError:
                    choice = "0"
                if choice.isdigit() and 0 <= int(choice) <= len(models):
                    break
                print("Invalid selection.")
            if int(choice):
                args = ["--model-dir", str(models[int(choice)-1]), *args]
    return subprocess.call([sys.executable, "-m", "fooocus_qwen", *args])


if __name__ == "__main__":
    sys.exit(main())
}
