#!/usr/bin/env python3
"""
Generate Android launcher icon PNGs from assets/icon-only.png.
"""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "assets" / "icon-only.png"
RES = ROOT / "android" / "app" / "src" / "main" / "res"
VENDOR = ROOT / ".github" / "scripts" / "_python_packages"


def load_pillow():
    try:
        from PIL import Image, ImageOps
        return Image, ImageOps
    except ImportError:
        print("Pillow is missing; installing it into the script's local package folder...")
        VENDOR.mkdir(parents=True, exist_ok=True)
        subprocess.check_call([
            sys.executable, "-m", "pip", "install",
            "--disable-pip-version-check",
            "--target", str(VENDOR),
            "Pillow",
        ])
        sys.path.insert(0, str(VENDOR))
        try:
            from PIL import Image, ImageOps
            return Image, ImageOps
        except ImportError as exc:
            raise SystemExit(
                "ERROR: Pillow installation completed, but this Python process "
                "still cannot import PIL. Check the Python setup in the workflow."
            ) from exc


def main():
    if not SOURCE.is_file():
        raise SystemExit(
            f"ERROR: Icon source not found: {SOURCE}\n"
            "Make sure assets/icon-only.png is committed to the repository."
        )

    if not RES.is_dir():
        raise SystemExit(
            f"ERROR: Android resources folder not found: {RES}\n"
            "Make sure the workflow creates/syncs the Android project before this step."
        )

    Image, ImageOps = load_pillow()

    sizes = {
        "mdpi": 48,
        "hdpi": 72,
        "xhdpi": 96,
        "xxhdpi": 144,
        "xxxhdpi": 192,
    }

    with Image.open(SOURCE) as original:
        image = original.convert("RGBA")
        for density, size in sizes.items():
            folder = RES / f"mipmap-{density}"
            folder.mkdir(parents=True, exist_ok=True)
            resized = ImageOps.fit(
                image,
                (size, size),
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.5),
            )
            resized.save(folder / "ic_launcher.png", format="PNG")
            resized.save(folder / "ic_launcher_round.png", format="PNG")
            print(f"Created launcher icons: {folder}")

    print("Android launcher icons generated successfully.")


if __name__ == "__main__":
    main()
