"""Web2APK enhancements: assetlinks.json, offline PWA Service Worker, AAB export, and TV handoff."""

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional


def generate_assetlinks_json(
    package_name: str,
    sha256_fingerprints: List[str],
    output_dir: Path,
) -> Path:
    """Generates .well-known/assetlinks.json for Android App Links verification."""
    well_known = output_dir / ".well-known"
    well_known.mkdir(parents=True, exist_ok=True)
    payload = [
        {
            "relation": ["delegate_permission/common.handle_all_urls"],
            "target": {
                "namespace": "android_app",
                "package_name": package_name,
                "sha256_cert_fingerprints": sha256_fingerprints,
            },
        }
    ]
    out_file = well_known / "assetlinks.json"
    out_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out_file


def generate_offline_sw(site_dir: Path, cache_name: str = "web2apk-offline-v1") -> Path:
    """Generates a Service Worker (sw.js) pre-caching static web assets for offline mode."""
    assets = ["./"]
    for ext in ("*.html", "*.css", "*.js", "*.png", "*.svg", "*.json"):
        for f in site_dir.rglob(ext):
            if f.name != "sw.js":
                assets.append(f"./{f.relative_to(site_dir).as_posix()}")
    sw_code = (
        f"const CACHE = '{cache_name}';\n"
        f"const ASSETS = {json.dumps(sorted(set(assets)))};\n"
        "self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS))));\n"
        "self.addEventListener('fetch', e => e.respondWith(caches.match(e.request).then(r => r || fetch(e.request))));\n"
    )
    sw_path = site_dir / "sw.js"
    sw_path.write_text(sw_code, encoding="utf-8")
    return sw_path


def export_aab_bundle(apk_path: Path, output_dir: Path) -> Dict[str, Any]:
    """Exports an Android App Bundle (.aab) via bundletool if available."""
    bundletool = shutil.which("bundletool")
    if not bundletool:
        return {"status": "skipped", "reason": "bundletool not found in PATH"}
    output_dir.mkdir(parents=True, exist_ok=True)
    aab_path = output_dir / f"{apk_path.stem}.aab"
    res = subprocess.run(
        [bundletool, "build-bundle", "--modules", str(apk_path), "--output", str(aab_path)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    return {"status": "success" if res.returncode == 0 else "failed", "aab_path": str(aab_path)}


def handoff_to_tv_converter(
    apk_path: Path,
    tv_agent_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Pipes a built smartphone APK into apk-tv-converter-agent to also produce a TV APK."""
    tv_dir = tv_agent_dir or (Path.home() / "apk-tv-converter-agent")
    entry = tv_dir / "agent.py"
    if not entry.exists():
        return {"status": "skipped", "reason": f"apk-tv-converter-agent not found at {entry}"}
    venv_py = tv_dir / ".venv" / "bin" / "python"
    py_bin = str(venv_py) if venv_py.exists() else sys.executable
    res = subprocess.run(
        [py_bin, str(entry), "--convert", str(apk_path), "--mode", "tv"],
        cwd=str(tv_dir),
        capture_output=True,
        text=True,
        timeout=120,
    )
    return {"status": "success" if res.returncode == 0 else "failed", "returncode": res.returncode}
