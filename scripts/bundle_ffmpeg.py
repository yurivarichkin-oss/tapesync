"""Копіює ffmpeg/ffprobe з Homebrew разом з усіма не-системними бібліотеками
в одну папку й переписує шляхи (@loader_path), щоб вони працювали всередині .app
на Mac без Homebrew.

Використання: python bundle_ffmpeg.py <папка_призначення>
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

BREW = Path("/opt/homebrew")
SYSTEM = ("/System/", "/usr/lib/")


def deps(binary):
    """Залежності з otool -L (без самого себе для dylib)."""
    out = subprocess.run(["otool", "-L", str(binary)], capture_output=True, text=True, check=True).stdout
    lines = out.splitlines()[1:]
    return [re.match(r"\s*(\S+)", ln).group(1) for ln in lines if ln.strip()]


def rpaths(binary):
    out = subprocess.run(["otool", "-l", str(binary)], capture_output=True, text=True, check=True).stdout
    return re.findall(r"cmd LC_RPATH\n\s*cmdsize \d+\n\s*path (\S+)", out)


def resolve(ref, owner):
    """Справжній шлях до бібліотеки, на яку посилається owner."""
    owner_dir = Path(owner).resolve().parent
    if ref.startswith("@loader_path/") or ref.startswith("@executable_path/"):
        return (owner_dir / ref.split("/", 1)[1]).resolve()
    if ref.startswith("@rpath/"):
        name = ref.split("/", 1)[1]
        for rp in rpaths(owner):
            base = Path(rp.replace("@loader_path", str(owner_dir)).replace("@executable_path", str(owner_dir)))
            if (base / name).exists():
                return (base / name).resolve()
        for cand in (BREW / "lib" / name,):
            if cand.exists():
                return cand.resolve()
        raise FileNotFoundError(f"{ref} (з {owner})")
    return Path(ref).resolve()


def main(dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    queue = [BREW / "bin" / "ffmpeg", BREW / "bin" / "ffprobe"]
    copied = {}  # справжній шлях -> ім'я в dest
    mapping = {}  # ім'я в dest -> [(старе посилання, нове ім'я)]

    while queue:
        src = Path(queue.pop()).resolve()
        if src in copied:
            continue
        name = src.name
        shutil.copy2(src, dest / name)
        os.chmod(dest / name, 0o755)
        copied[src] = name
        mapping[name] = []
        for ref in deps(src):
            if ref.startswith(SYSTEM):
                continue
            real = resolve(ref, src)
            if real == src:
                continue  # власний install name
            mapping[name].append((ref, real.name))
            queue.append(real)

    for name, refs in mapping.items():
        f = dest / name
        subprocess.run(["codesign", "--remove-signature", str(f)], capture_output=True)
        if name.endswith(".dylib"):
            subprocess.run(["install_name_tool", "-id", f"@loader_path/{name}", str(f)],
                           check=True, capture_output=True)
        for old, new in refs:
            subprocess.run(["install_name_tool", "-change", old, f"@loader_path/{new}", str(f)],
                           check=True, capture_output=True)
        for rp in rpaths(f):
            subprocess.run(["install_name_tool", "-delete_rpath", rp, str(f)], capture_output=True)
        subprocess.run(["codesign", "--force", "-s", "-", str(f)], check=True, capture_output=True)

    # перевірка: жодних посилань на Homebrew не лишилось
    for name in mapping:
        bad = [r for r in deps(dest / name) if r.startswith(str(BREW))]
        if bad:
            sys.exit(f"{name} досі посилається на Homebrew: {bad}")
    print(f"ffmpeg: {len(copied)} файлів, {sum((dest / n).stat().st_size for n in mapping) / 1e6:.0f} МБ → {dest}")


if __name__ == "__main__":
    main(sys.argv[1])
