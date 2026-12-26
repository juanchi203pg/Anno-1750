"""Build an installable ZIP with pack.mcmeta at the root."""
from pathlib import Path
import argparse
from zipfile import ZipFile, ZIP_DEFLATED

def build(source: Path, output: Path):
    if not (source / "pack.mcmeta").is_file() or not (source / "data").is_dir():
        raise ValueError("source must be a datapack directory")
    if output.resolve().is_relative_to(source.resolve()):
        raise ValueError("output must be outside the datapack directory")
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "x", ZIP_DEFLATED) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file() and (path.name == "pack.mcmeta" or
                                   path.relative_to(source).parts[0] == "data"):
                archive.write(path, path.relative_to(source).as_posix())
    with ZipFile(output) as archive:
        if archive.testzip() or "pack.mcmeta" not in archive.namelist():
            raise ValueError("invalid ZIP")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[1] / "datapacks/anno_sparse_ruins")
    args = parser.parse_args()
    build(args.source, args.output)
    print(args.output)
