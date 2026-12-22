"""Install the bundled 3ecare-video skill for the current user. Python 3.9+."""
import argparse
from pathlib import Path
import shutil

NAME = "3ecare-video"
FILES = ("SKILL.md", "agents/openai.yaml", "references/production.md",
         "references/timing-audio.md", "references/setup.md", "scripts/studio.py", "scripts/baseline.py", "scripts/check_delivery.py",
         "references/brushing.md", "scripts/brush_response.py")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Inspect only. No writes.")
    args = parser.parse_args()
    src = Path(__file__).resolve().parent / NAME
    home = Path.home()
    dst = home / ".agents" / "skills" / NAME
    print("Shared Codex and Gemini CLI location:", dst)
    for rel in FILES:
        if not (src / rel).is_file() or not (src / rel).resolve().is_relative_to(src.resolve()):
            raise SystemExit(f"Missing or invalid source: {rel}")
    for program in ("blender", "ffmpeg", "ffprobe"):
        print(program, shutil.which(program) or "not found on PATH (optional for planning)")
    for base in (home / ".codex", home / ".gemini"):
        alt = base / "skills" / NAME
        if alt.exists() and alt.resolve() != dst.resolve():
            print("Notice: another copy exists. Check for duplicate skills:", alt)
    if dst.exists() or dst.is_symlink():
        if all((dst / rel).is_file() and (dst / rel).read_bytes() == (src / rel).read_bytes()
               for rel in FILES):
            print("Already installed. Nothing changed.")
            return
        raise SystemExit("An existing copy differs. Review it manually. Nothing overwritten.")
    if args.check:
        print("Ready to install. No files written.")
        return
    dst.mkdir(parents=True, exist_ok=False)
    for rel in FILES:
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / rel, target)
        if target.read_bytes() != (src / rel).read_bytes():
            raise SystemExit(f"Verification failed: {rel}")
    print("Installed and verified. Restart Codex or Gemini CLI.")


if __name__ == "__main__":
    main()
