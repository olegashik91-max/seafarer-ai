#!/usr/bin/env python3
"""Generate a versioned allowlist of public, local offline assets."""
from pathlib import Path
import hashlib
import json
import re

site = Path("_site")
manifest = json.loads((site / "exam-bank/manifest.json").read_text(encoding="utf-8"))
packs = [p["file"] for p in manifest["packs"]]
assert all(re.fullmatch(r"[a-z0-9-]{1,60}\.json", p) for p in packs)
files = ["index.html", "exam-bank/manifest.json", *["exam-bank/" + p for p in packs],
         "pdf/pdfmake.min.js", "pdf/vfs_fonts.js"]
assert len(files) == len(set(files))
template = Path("sw.js").read_text(encoding="utf-8")
digest = hashlib.sha256(template.encode())
for name in files:
    data = (site / name).read_bytes()
    assert data, name
    digest.update(name.encode() + b"\0" + hashlib.sha256(data).digest())
assert template.count("__BUILD_VERSION__") == 1 and template.count("__OFFLINE_FILES__") == 1
output = template.replace("__BUILD_VERSION__", digest.hexdigest()[:24]).replace("__OFFLINE_FILES__", json.dumps(files))
(site / "sw.js").write_text(output, encoding="utf-8")
print("Offline public assets:", len(files), "version:", digest.hexdigest()[:24])
