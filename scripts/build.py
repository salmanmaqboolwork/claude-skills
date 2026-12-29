#!/usr/bin/env python3
"""Check every plugin and package its skill as dist/<name>.skill.

Edit files only in plugins/<name>/. This script does not copy or change them.

Each plugin folder holds:
  .claude-plugin/plugin.json   manifest (name must match the folder name)
  README.md                    plugin page
  skills/<name>/               the skill: SKILL.md, references/, scripts/, assets/, examples/

The marketplace file .claude-plugin/marketplace.json (repo root) is edited by hand.
It must list every plugin in plugins/.

Run:  python3 scripts/build.py
"""
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS = ROOT / "plugins"
DIST = ROOT / "dist"
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"

NEVER_SHIP = {".DS_Store", "__pycache__", "profile"}  # user data and junk, at any depth


def skill_files(skill_dir):
    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(skill_dir)
        if any(part in NEVER_SHIP for part in rel.parts) or path.suffix == ".pyc":
            continue
        yield rel, path


def check_plugin(plugin_dir):
    manifest = json.loads((plugin_dir / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    name = manifest["name"]
    if name != plugin_dir.name:
        raise SystemExit(f"{plugin_dir}: plugin.json name '{name}' must match the folder name")
    skill_dir = plugin_dir / "skills" / name
    if not (skill_dir / "SKILL.md").exists():
        raise SystemExit(f"{skill_dir}: missing SKILL.md")
    return name, skill_dir


def pack_skill(name, skill_dir):
    DIST.mkdir(exist_ok=True)
    target = DIST / f"{name}.skill"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel, path in skill_files(skill_dir):
            zf.write(path, f"{name}/{rel.as_posix()}")
    print(f"pack      dist/{name}.skill")


def check_marketplace(names):
    listed = {p["name"] for p in json.loads(MARKETPLACE.read_text(encoding="utf-8"))["plugins"]}
    missing = set(names) - listed
    extra = listed - set(names)
    if missing or extra:
        raise SystemExit(f"marketplace.json: missing {sorted(missing)}, unknown {sorted(extra)}")
    print("ok        marketplace lists every plugin")


def validate(paths):
    claude = shutil.which("claude")
    if not claude:
        print("skip      validation: 'claude' command not found")
        return True
    ok = True
    for path in paths:
        result = subprocess.run([claude, "plugin", "validate", "--strict", str(path)],
                                capture_output=True, text=True)
        label = "." if path == ROOT else str(path.relative_to(ROOT))
        print(f"{'ok' if result.returncode == 0 else 'FAIL':9} validate {label}")
        if result.returncode != 0:
            ok = False
            print(result.stdout + result.stderr)
    return ok


def main():
    plugin_dirs = sorted(p for p in PLUGINS.iterdir() if (p / ".claude-plugin" / "plugin.json").exists())
    if not plugin_dirs:
        raise SystemExit("no plugins found in plugins/")

    names = []
    for plugin_dir in plugin_dirs:
        name, skill_dir = check_plugin(plugin_dir)
        names.append(name)
        pack_skill(name, skill_dir)

    check_marketplace(names)
    if not validate([ROOT] + plugin_dirs):
        sys.exit(1)
    print("done")


if __name__ == "__main__":
    main()
