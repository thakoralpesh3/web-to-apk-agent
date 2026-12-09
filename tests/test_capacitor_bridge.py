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


def test_reverse_engineer_everything_bridge(tmp_path):
    from web2apk.reverse_engineer_everything_bridge import analyze_artifact

    src = tmp_path / "index.html"
    src.write_text("<script>function hello(){ fetch('https://api.example.com/v1'); }</script>")
    res = analyze_artifact(target_path=src, web_url="https://example.com", output_dir=tmp_path / "out")
    assert res["status"] == "success"
    assert "hello" in res["discovered_functions"]
    assert (tmp_path / "out" / "reverse_engineer_report.json").exists()
