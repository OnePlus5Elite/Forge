from pathlib import Path
import gzip
import shutil
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT.parent / "Forge-unsigned.apk"
SKIP = {"build_apk.py"}


def decompress_rootfs(directory):
    result = []
    for name in ("rootfs-arm64-v8a.tar", "rootfs-x86_64.tar"):
        source = ROOT / "assets" / f"{name}.gz"
        if not source.exists():
            raise SystemExit(f"missing {source}")
        target = directory / name
        with gzip.open(source, "rb") as compressed, open(target, "wb") as raw:
            shutil.copyfileobj(compressed, raw)
        result.append((target, f"assets/{name}"))
    return result


def collect_files():
    files = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT).as_posix()
        if relative in SKIP or relative.startswith("assets/rootfs-") and relative.endswith(".tar.gz"):
            continue
        files.append((path, relative))
    return files


def main():
    with tempfile.TemporaryDirectory() as temporary:
        files = collect_files() + decompress_rootfs(Path(temporary))
        files.sort(key=lambda item: item[1])
        with zipfile.ZipFile(OUTPUT, "w", allowZip64=True) as apk:
            for name in ("AndroidManifest.xml", "resources.arsc"):
                apk.write(ROOT / name, name, compress_type=zipfile.ZIP_STORED)
            for path, relative in files:
                if relative in ("AndroidManifest.xml", "resources.arsc"):
                    continue
                apk.write(path, relative, compress_type=zipfile.ZIP_DEFLATED)
    print(f"{OUTPUT} {OUTPUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
