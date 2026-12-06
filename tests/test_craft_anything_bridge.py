import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from web2apk.craft_anything_bridge import craft_android_blueprint


def test_craft_android_blueprint(tmp_path):
    src = tmp_path / "web"
    src.mkdir()
    (src / "index.html").write_text("<h1>Hello</h1>", encoding="utf-8")
    out = tmp_path / "out"

    res = craft_android_blueprint(
        source_dir=src,
        app_name="MyApp",
        package_name="com.example.myapp",
        output_dir=out,
        web_url="https://example.com",
        framework="PWA",
        permissions=["android.permission.INTERNET"],
    )
    assert res["status"] == "success"
    bp = json.loads(Path(res["blueprint_path"]).read_text(encoding="utf-8"))
    assert bp["source_repo"] == "https://github.com/storytold/craft-anything"
    assert bp["target_type"] == "web-to-apk"
    assert bp["package_name"] == "com.example.myapp"
    assert bp["web_url"] == "https://example.com"
