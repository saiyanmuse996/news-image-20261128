#!/usr/bin/env python3
import os
import shutil
import sys
from pathlib import Path

MAX_BYTES = 1024 * 1024


def resolve_target() -> Path:
    if len(sys.argv) > 1 and sys.argv[1].strip():
        raw = Path(sys.argv[1].strip())
        if raw.is_dir() or raw.suffix == "":
            return raw / "entry.png"
        return raw
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        base = Path(env_dir)
        if base.suffix.lower() == ".png":
            return base
        return base / "entry.png"
    return Path("/output/entry.png")


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    assert source.is_file(), f"Missing source image: {source}"
    src_size = source.stat().st_size
    assert 0 < src_size <= MAX_BYTES, f"Invalid source size: {src_size}"

    target = resolve_target()
    os.makedirs(target.parent, exist_ok=True)
    shutil.copyfile(source, target)

    assert target.is_file(), f"Target was not created: {target}"
    dst_size = target.stat().st_size
    assert dst_size == src_size, f"Size mismatch: {dst_size} != {src_size}"
    assert dst_size <= MAX_BYTES, f"Target exceeds 1 MiB: {dst_size}"
    print(f"Copied {source.name} -> {target} ({dst_size} bytes)")


if __name__ == "__main__":
    main()
