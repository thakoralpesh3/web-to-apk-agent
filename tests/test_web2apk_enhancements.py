import json
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from web2apk.extras import (
    generate_assetlinks_json,
    generate_offline_sw,
    export_aab_bundle,
    handoff_to_tv_converter,
)


def test_generate_assetlinks_json(tmp_path):
    out = generate_assetlinks_json("com.example.app", ["AA:BB:CC"], tmp_path)
    assert out.exists()
    data = json.loads(out.read_text())
    assert data[0]["target"]["package_name"] == "com.example.app"


def test_generate_offline_sw(tmp_path):
    (tmp_path / "index.html").write_text("<h1>Hi</h1>")
    sw = generate_offline_sw(tmp_path)
    assert sw.exists()
    assert "./index.html" in sw.read_text()


def test_export_aab_bundle_mock(tmp_path):
    apk = tmp_path / "app.apk"
    apk.write_bytes(b"APK")
    with patch("web2apk.extras.shutil.which", return_value="/usr/bin/bundletool"), \
         patch("web2apk.extras.subprocess.run", return_value=MagicMock(returncode=0)):
        res = export_aab_bundle(apk, tmp_path / "out")
    assert res["status"] == "success"


def test_handoff_to_tv_converter(tmp_path):
    tv_dir = tmp_path / "apk-tv-converter-agent"
    tv_dir.mkdir()
    (tv_dir / "agent.py").write_text("print('ok')")
    apk = tmp_path / "app.apk"
    apk.write_bytes(b"APK")
    with patch("web2apk.extras.subprocess.run", return_value=MagicMock(returncode=0)) as m:
        res = handoff_to_tv_converter(apk, tv_agent_dir=tv_dir)
    assert res["status"] == "success"
    assert "--mode" in m.call_args.args[0]
