"""Verify a project-specific SHA-256 inventory and optionally stage the listed files."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

def digest(f):
    sha = hashlib.sha256()
    with f.open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Current project asset directory")
    parser.add_argument("--manifest", type=Path, required=True, help="JSON map of relative filenames to SHA-256")
    parser.add_argument("--stage", type=Path, help="Create a new isolated work folder")
    args = parser.parse_args()
    skill = Path(__file__).resolve().parents[1]
    source = args.source.expanduser().resolve(strict=True)
    if not source.is_dir():
        parser.error("Expected a source directory")
    manifest = json.loads(args.manifest.expanduser().read_text(encoding="utf-8-sig"))
    if not isinstance(manifest, dict) or not manifest:
        parser.error("Expected a nonempty inventory")
    files = {}
    for rel, expected in manifest.items():
        name = Path(rel)
        if not name.parts or name.anchor or ".." in name.parts or name in files:
            parser.error(f"Invalid or duplicate relative path: {rel}")
        if not isinstance(expected, str) or len(expected) != 64:
            parser.error(f"Expected SHA-256: {rel}")
        path = (source / name).resolve()
        if not path.is_relative_to(source) or not path.is_file() or digest(path) != expected.lower():
            raise SystemExit(f"Missing or changed asset: {rel}")
        files[name] = (path, expected.lower())
    print(f"Verified {len(files)} assets in {source}")
    if args.stage is None:
        return
    dst = args.stage.expanduser().resolve()
    if dst.exists() or dst.is_relative_to(source) or dst.is_relative_to(skill):
        raise SystemExit("Choose a new folder outside the archive and the skill.")
    dst.mkdir(parents=True, exist_ok=False)
    for rel, (path, expected) in files.items():
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        if digest(target) != expected:
            raise SystemExit(f"Unexpected copy: {rel}")
    print(f"Working copy: {dst}. No rendering or generation was started.")

if __name__ == "__main__":
    main()
