from pathlib import Path
import shutil
import re

root = Path(__file__).resolve().parents[2]
src = root / "android-icon-resources"
dst = root / "android" / "app" / "src" / "main" / "res"
manifest = root / "android" / "app" / "src" / "main" / "AndroidManifest.xml"

required = [
    src / "mipmap-mdpi" / "ic_launcher.png",
    src / "mipmap-hdpi" / "ic_launcher.png",
    src / "mipmap-xhdpi" / "ic_launcher.png",
    src / "mipmap-xxhdpi" / "ic_launcher.png",
    src / "mipmap-xxxhdpi" / "ic_launcher.png",
    src / "mipmap-anydpi-v26" / "ic_launcher.xml",
    src / "mipmap-anydpi-v26" / "ic_launcher_round.xml",
]
missing = [str(p.relative_to(root)) for p in required if not p.is_file()]
if missing:
    raise SystemExit("Missing launcher icon resources: " + ", ".join(missing))

# Copy all launcher density folders and adaptive-icon XML files into the
# generated Android project AFTER Capacitor sync has completed.
for folder in src.iterdir():
    if folder.is_dir():
        target = dst / folder.name
        target.mkdir(parents=True, exist_ok=True)
        for item in folder.iterdir():
            if item.is_file():
                shutil.copy2(item, target / item.name)

if not manifest.is_file():
    raise SystemExit("AndroidManifest.xml was not generated")
text = manifest.read_text(encoding="utf-8")

def set_android_attr(xml, name, value):
    pattern = rf'android:{name}\s*=\s*"[^"]*"'
    replacement = f'android:{name}="{value}"'
    if re.search(pattern, xml):
        return re.sub(pattern, replacement, xml, count=1)
    return xml.replace("<application", f'<application {replacement}', 1)

text = set_android_attr(text, "icon", "@mipmap/ic_launcher")
text = set_android_attr(text, "roundIcon", "@mipmap/ic_launcher_round")
manifest.write_text(text, encoding="utf-8")
print("Verified and installed Mohamed Obada launcher icons (standard + round + adaptive).")
