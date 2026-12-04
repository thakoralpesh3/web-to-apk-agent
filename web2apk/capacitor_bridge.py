"""Capacitor Android integration for Web2APK using local /home/alpesh/capacitor templates."""

import json
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional


DEFAULT_CAPACITOR_REPO = Path.home() / "capacitor"


def scaffold_capacitor_android(
    source_dir: Optional[Path],
    app_name: str,
    package_name: str,
    output_dir: Path,
    web_url: Optional[str] = None,
    capacitor_repo: Optional[Path] = None,
) -> Dict[str, Any]:
    """Scaffolds a Capacitor Android project from capacitor/android-template."""
    cap_repo = capacitor_repo or DEFAULT_CAPACITOR_REPO
    template_dir = cap_repo / "android-template"
    if not template_dir.exists():
        return {"status": "error", "error": f"Capacitor android-template not found at {template_dir}"}

    output_dir.mkdir(parents=True, exist_ok=True)
    config: Dict[str, Any] = {
        "appId": package_name,
        "appName": app_name,
        "webDir": "www",
    }
    if web_url:
        config["server"] = {"url": web_url, "cleartext": web_url.startswith("http://")}
    (output_dir / "capacitor.config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    pkg_json = {
        "name": package_name.replace(".", "-").lower(),
        "version": "1.0.0",
        "private": True,
        "dependencies": {"@capacitor/core": "^7.0.0", "@capacitor/android": "^7.0.0"},
    }
    (output_dir / "package.json").write_text(json.dumps(pkg_json, indent=2), encoding="utf-8")

    www_dir = output_dir / "www"
    if source_dir and source_dir.exists():
        shutil.copytree(source_dir, www_dir, dirs_exist_ok=True)
    else:
        www_dir.mkdir(parents=True, exist_ok=True)
        if web_url:
            (www_dir / "index.html").write_text(
                f"<!doctype html><html><head><meta http-equiv='refresh' content='0;url={web_url}'></head></html>",
                encoding="utf-8",
            )

    android_dir = output_dir / "android"
    shutil.copytree(template_dir, android_dir, dirs_exist_ok=True)

    public_assets = android_dir / "app" / "src" / "main" / "assets" / "public"
    public_assets.mkdir(parents=True, exist_ok=True)
    if www_dir.exists():
        shutil.copytree(www_dir, public_assets, dirs_exist_ok=True)

    synced = False
    npx = shutil.which("npx")
    if npx:
        res = subprocess.run([npx, "cap", "sync", "android"], cwd=str(output_dir), capture_output=True, text=True)
        synced = res.returncode == 0

    return {
        "status": "success",
        "project_dir": str(output_dir),
        "android_dir": str(android_dir),
        "cap_synced": synced,
    }
