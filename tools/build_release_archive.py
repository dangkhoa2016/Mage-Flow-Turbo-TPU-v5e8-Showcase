#!/usr/bin/env python3
import argparse
import gzip
import os
import tarfile
from pathlib import Path


def info_for(path: Path, arcname: str, epoch: int) -> tarfile.TarInfo:
    st = path.stat()
    ti = tarfile.TarInfo(arcname)
    ti.uid = ti.gid = 0
    ti.uname = ti.gname = ""
    ti.mtime = epoch
    if path.is_dir():
        ti.type = tarfile.DIRTYPE
        ti.mode = 0o755
        ti.size = 0
    elif path.is_file():
        ti.type = tarfile.REGTYPE
        ti.mode = 0o644
        ti.size = st.st_size
    else:
        raise ValueError(f"unsupported source entry: {path}")
    return ti


def build(source: Path, output: Path, root: str, epoch: int) -> None:
    source = source.resolve()
    if not root or root in {".", ".."} or "/" in root or "\\" in root:
        raise ValueError("root must be one plain directory name")
    required = [source / "MANIFEST.json", source / "assets"]
    if not all(p.exists() for p in required):
        raise FileNotFoundError("source must contain MANIFEST.json and assets/")
    for p in source.rglob("*"):
        if p.is_symlink():
            raise ValueError(f"symlink forbidden in release source: {p}")

    entries = [source / "MANIFEST.json", source / "assets"]
    entries.extend(sorted((source / "assets").rglob("*"), key=lambda p: p.relative_to(source).as_posix()))
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = output.with_suffix(output.suffix + ".tmp")
    try:
        with tmp.open("wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0) as gz:
                with tarfile.open(fileobj=gz, mode="w|", format=tarfile.GNU_FORMAT) as tf:
                    root_info = tarfile.TarInfo(root)
                    root_info.type = tarfile.DIRTYPE
                    root_info.mode = 0o755
                    root_info.uid = root_info.gid = 0
                    root_info.uname = root_info.gname = ""
                    root_info.mtime = epoch
                    tf.addfile(root_info)
                    for path in entries:
                        rel = path.relative_to(source).as_posix()
                        arcname = f"{root}/{rel}"
                        ti = info_for(path, arcname, epoch)
                        if path.is_file():
                            with path.open("rb") as fh:
                                tf.addfile(ti, fh)
                        else:
                            tf.addfile(ti)
        os.replace(tmp, output)
    finally:
        if tmp.exists():
            tmp.unlink()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--epoch", type=int, required=True)
    args = ap.parse_args()
    build(args.source, args.output, args.root, args.epoch)


if __name__ == "__main__":
    main()
