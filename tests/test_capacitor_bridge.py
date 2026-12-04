import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from web2apk.capacitor_bridge import scaffold_capacitor_android


def test_scaffold_capacitor_android(tmp_path):
    src = tmp_path / "site"
    src.mkdir()
    (src / "index.html").write_text("<h1>Hello</h1>")
    out = tmp_path / "cap_proj"
    res = scaffold_capacitor_android(src, "MyApp", "com.example.myapp", out)
    assert res["status"] == "success"
    cfg = json.loads((out / "capacitor.config.json").read_text())
    assert cfg["appId"] == "com.example.myapp"
    assert (out / "android" / "app" / "src" / "main" / "assets" / "public" / "index.html").exists()
