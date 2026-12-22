from __future__ import annotations

import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
TORCH_INDEX = "https://download.pytorch.org/whl/cu128"


def run(command: list[str], *, cwd: Path = ROOT) -> None:
    print("\n>", subprocess.list2cmdline(command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def base_python() -> list[str]:
    # Use the interpreter selected by install.bat (3.12 first, 3.13 fallback).
    if sys.version_info >= (3, 12):
        return [sys.executable]
    launcher = shutil.which("py")
    if launcher:
        for version in ("3.12", "3.13"):
            result = subprocess.run([launcher, f"-{version}", "-c", "import sys"], capture_output=True)
            if result.returncode == 0:
                return [launcher, f"-{version}"]
    for candidate in ("python3.12", "python3.13", "python"):
        executable = shutil.which(candidate)
        if executable:
            result = subprocess.run([executable, "-c", "import sys; raise SystemExit(sys.version_info < (3, 12))"])
            if result.returncode == 0:
                return [executable]
    raise RuntimeError("Python 3.12 or 3.13 is required. Install Python and enable the py launcher.")


def main() -> int:
    if os.name != "nt":
        raise RuntimeError("This installer is for Windows. Use install.sh on Linux.")
    if "--recreate" in sys.argv and VENV.exists():
        print("Removing the previous .venv...")
        shutil.rmtree(VENV)
    if not (VENV / "Scripts" / "python.exe").is_file():
        run([*base_python(), "-m", "venv", str(VENV)])
    python = str(VENV / "Scripts" / "python.exe")
    run([python, "-m", "pip", "install", "--upgrade", "pip", "setuptools", "wheel"])
    run([python, "-m", "pip", "install", "torch", "torchvision", "--index-url", TORCH_INDEX])
    run([python, "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")])
    version = subprocess.check_output([python, "-c", "import torch; print(torch.__version__)"], text=True).strip()
    if "cu" not in version:
        run([python, "-m", "pip", "install", "--force-reinstall", "torch", "torchvision", "--index-url", TORCH_INDEX])
    run([python, "-m", "fooocus_qwen", "--setup-performance"])
    run([python, "-m", "fooocus_qwen", "--fetch-model"])
    run([python, "-m", "fooocus_qwen", "--setup-llm"])
    run([python, "-m", "fooocus_qwen", "--setup-video"])
    run([python, "-m", "fooocus_qwen", "--selftest"])
    print("\nInstallation complete. Start the browser UI with run.bat")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as error:
        print(f"\nInstallation step failed with exit code {error.returncode}.", file=sys.stderr)
        raise SystemExit(error.returncode or 1)
    except Exception as error:
        print(f"\nInstallation failed: {error}", file=sys.stderr)
        raise SystemExit(1)
