#!/usr/bin/env python3
"""Build the marketplace from skill-source/.

Edit files only in skill-source/. Then run:

    python3 scripts/build.py

It writes:
  plugins/<name>/                 generated plugin folders (committed; the marketplace installs from here)
  .claude-plugin/marketplace.json generated from skill-source/marketplace.json and each plugin.json
  dist/<name>.skill               packaged skill files (git-ignored)

Source layout per skill, in skill-source/<name>/:
  plugin.json        plugin manifest: name, description, version, author, license
  plugin-README.md   README shown on the plugin page (copied to plugins/<name>/README.md)
  everything else    the skill itself (SKILL.md, references/, scripts/, assets/, examples/, README.md, ...)
"""
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "skill-source"
PLUGINS = ROOT / "plugins"
DIST = ROOT / "dist"
MARKETPLACE_OUT = ROOT / ".claude-plugin" / "marketplace.json"

TOP_LEVEL_ONLY = {"plugin.json", "plugin-README.md"}   # never shipped inside the skill
NEVER_SHIP = {".DS_Store", "__pycache__", "profile"}    # user data and junk, at any depth


def skill_files(src):
    """Yield (relative path, absolute path) for every file that belongs in the skill."""
    for path in sorted(src.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(src)
        if len(rel.parts) == 1 and rel.name in TOP_LEVEL_ONLY:
            continue
        if any(part in NEVER_SHIP for part in rel.parts) or path.suffix == ".pyc":
            continue
        yield rel, path


def build_plugin(src):
    meta = json.loads((src / "plugin.json").read_text(encoding="utf-8"))
    name = meta["name"]
    if name != src.name:
        raise SystemExit(f"{src}: plugin.json name '{name}' must match the folder name")

    out = PLUGINS / name
    shutil.rmtree(out / "skills", ignore_errors=True)
    for rel, path in skill_files(src):
        dest = out / "skills" / name / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)

    manifest = out / ".claude-plugin" / "plugin.json"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    readme = src / "plugin-README.md"
    if readme.exists():
        shutil.copy2(readme, out / "README.md")
    print(f"plugin  {name} -> plugins/{name}/")
    return meta


def build_marketplace(metas):
    header = json.loads((SRC / "marketplace.json").read_text(encoding="utf-8"))
    header["plugins"] = [
        {
            "name": m["name"],
            "source": f"./plugins/{m['name']}",
            "description": m["description"],
            "version": m["version"],
        }
        for m in metas
    ]
    MARKETPLACE_OUT.parent.mkdir(parents=True, exist_ok=True)
    MARKETPLACE_OUT.write_text(json.dumps(header, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("market  .claude-plugin/marketplace.json")


def pack_skill(src, name):
    DIST.mkdir(exist_ok=True)
    target = DIST / f"{name}.skill"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel, path in skill_files(src):
            zf.write(path, f"{name}/{rel.as_posix()}")
    print(f"pack    dist/{name}.skill")


def validate(paths):
    claude = shutil.which("claude")
    if not claude:
        print("skip    validation: 'claude' command not found")
        return True
    ok = True
    for path in paths:
        result = subprocess.run([claude, "plugin", "validate", "--strict", str(path)],
                                capture_output=True, text=True)
        status = "ok   " if result.returncode == 0 else "FAIL "
        print(f"{status}  validate {path.relative_to(ROOT) if path != ROOT else '.'}")
        if result.returncode != 0:
            ok = False
            print(result.stdout + result.stderr)
    return ok


def main():
    sources = sorted(p for p in SRC.iterdir() if p.is_dir())
    if not sources:
        raise SystemExit("no skills found in skill-source/")

    metas = [build_plugin(src) for src in sources]
    build_marketplace(metas)
    for src, meta in zip(sources, metas):
        pack_skill(src, meta["name"])

    if not validate([ROOT] + [PLUGINS / m["name"] for m in metas]):
        sys.exit(1)
    print("done")


if __name__ == "__main__":
    main()
