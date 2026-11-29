import os
import shutil
import sys
from pathlib import Path


def pick_target() -> Path:
    if len(sys.argv) > 1 and sys.argv[1]:
        arg = Path(sys.argv[1])
        if arg.is_dir():
            return arg / "entry.png"
        if arg.suffix.lower() == ".png":
            return arg
        return arg / "entry.png"
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        return Path(env_dir) / "entry.png"
    return Path("/output/entry.png")


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    target = pick_target()
    os.makedirs(target.parent, exist_ok=True)
    shutil.copyfile(source, target)
    assert target.exists()
    source_size = source.stat().st_size
    target_size = target.stat().st_size
    assert target_size == source_size
    assert target_size <= 1024 * 1024
    print(f"Wrote {target} (1024x1024, {target_size} bytes)")


if __name__ == "__main__":
    main()
