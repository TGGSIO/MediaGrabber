"""Fabrique les deux fichiers de l'extension, un pour Chrome, Edge et Brave, un pour Firefox. Python seul suffit."""
import json
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "extension"); OUT = os.path.join(HERE, "installer_output")


def manifest(browser):
    with open(os.path.join(SRC, "manifest.json"), encoding="utf-8") as f: m = json.load(f)
    if browser == "Firefox":
        del m["key"], m["minimum_chrome_version"]
        m["background"] = {"scripts": [m["background"]["service_worker"]]}
        m["browser_specific_settings"] = {"gecko": {"id": "mediagrabber@tggsio.github.io", "strict_min_version": "140.0",
                                                    "data_collection_permissions": {"required": ["none"]}}}
    return json.dumps(m, indent=2, ensure_ascii=False)


def build():
    os.makedirs(OUT, exist_ok=True); made = []
    for browser in ("Chrome", "Firefox"):
        path = os.path.join(OUT, f"MediaGrabber_Extension_{browser}.zip"); made.append(path)
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("manifest.json", manifest(browser))
            for folder, _, files in os.walk(SRC):
                for name in sorted(files):
                    full = os.path.join(folder, name); rel = os.path.relpath(full, SRC).replace(os.sep, "/")
                    if rel != "manifest.json": z.write(full, rel)
    return made


if __name__ == "__main__":
    for p in build(): print(os.path.basename(p), f"{os.path.getsize(p) / 1024:.0f} Ko")
