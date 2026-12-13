#!/usr/bin/env python3
"""Run a native suite and retain source hashes alongside the measurements."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def dependency_revisions(executable):
    """Report the dependency tree selected by the same CMake configuration."""
    directory = ROOT.parent / "gfx-research-base" / "thirdparty"
    for folder in (executable.parent, executable.parent.parent):
        cache = folder / "CMakeCache.txt"
        if cache.is_file():
            for line in cache.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.startswith("GFX_RESEARCH_BASE_THIRD_PARTY_DIR:PATH="):
                    directory = Path(line.partition("=")[2])
                    break
            break
    if not directory.is_dir():
        directory = ROOT / "thirdparty"
    if not directory.is_dir():
        return {}
    revisions = {}
    for entry in sorted(directory.iterdir()):
        if not entry.is_dir():
            continue
        marker = entry / ".gfx-revision"
        if marker.is_file():
            revisions[entry.name] = marker.read_text(encoding="ascii").split()[0]
        elif (entry / ".git").exists() and shutil.which("git"):
            revision = subprocess.run(["git", "-C", str(entry), "rev-parse", "HEAD"],
                                      capture_output=True, text=True, check=False)
            if revision.returncode == 0:
                revisions[entry.name] = revision.stdout.strip()
    return revisions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=["manual", "smoke", "quick", "full", "stress"], default="quick")
    parser.add_argument("--exe", type=Path, default=ROOT / "cmake-build-release" / ("gfx-research-shadows.exe" if sys.platform == "win32" else "gfx-research-shadows"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--analytic", action="store_true")
    args, extra = parser.parse_known_args()
    output = args.output or ROOT / "results" / args.profile
    flag = {"manual": "--benchmark", "smoke": "--smoke", "quick": "--publication-quick", "full": "--publication-suite", "stress": "--stress-benchmark"}[args.profile]
    command = [str(args.exe.resolve()), flag, f"--output={output.resolve()}"]
    if args.headless:
        command.append("--headless")
    if args.analytic:
        command.append("--map-backend=analytic")
    command += extra
    source_hashes = {}
    for directory in ("src", "include", "shaders", "tools", "tests", "upstream", "assets"):
        for path in sorted((ROOT / directory).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                source_hashes[str(path.relative_to(ROOT)).replace("\\", "/")] = hashlib.sha256(path.read_bytes()).hexdigest()
    source_hashes["CMakeLists.txt"] = hashlib.sha256((ROOT / "CMakeLists.txt").read_bytes()).hexdigest()
    executable_hash = hashlib.sha256(args.exe.resolve().read_bytes()).hexdigest()
    version = subprocess.run([str(args.exe.resolve()), "--version"], capture_output=True, text=True, check=True).stdout.strip()
    dependencies = dependency_revisions(args.exe.resolve())
    metadata = {"command": command, "platform": platform.platform(), "python": sys.version,
                "executable_sha256": executable_hash, "executable_version": version, "dependencies": dependencies,
                "sha256": source_hashes, "completed": False}
    output.mkdir(parents=True, exist_ok=True)
    path = output / "source_manifest.json"
    path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    result = subprocess.run(command, cwd=ROOT, check=False)
    metadata["completed"] = result.returncode == 0
    metadata["exit_code"] = result.returncode
    path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    if result.returncode:
        return result.returncode
    return subprocess.run([sys.executable, str(ROOT / "tools/analyze_results.py"), str(output)], check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
