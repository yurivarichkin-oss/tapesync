"""Інтеграція з macOS: флешки й плеєри (diskutil), форматування, рідне вікно вибору папки."""
import plistlib
import re
import subprocess

from .translit import translit

# Формати, які розуміють магнітоли й плеєри. FAT32 — найсумісніший, exFAT — для файлів > 4 ГБ.
FORMATS = {"FAT32": "FAT32", "exFAT": "ExFAT"}
DEVICE_FS = ("msdos", "exfat")  # FilesystemType, що підходять магнітолам і плеєрам


def _diskutil(*args, timeout=30):
    r = subprocess.run(["diskutil", *args], capture_output=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode(errors="replace").strip() or r.stdout.decode(errors="replace").strip())
    return r.stdout


def _info(dev):
    return plistlib.loads(_diskutil("info", "-plist", dev))


def _is_external_whole_disk(info):
    """Лише цілий зовнішній фізичний диск — ніколи системний чи внутрішній."""
    return (info.get("WholeDisk") is True
            and info.get("Internal") is False
            and info.get("VirtualOrPhysical") == "Physical"
            and not info.get("OSInternalMedia"))


def list_drives():
    """Зовнішні фізичні диски з розділами.

    [{disk, name, size, volumes: [{id, name, fs, fs_name, mount}], usable}]
    usable — є змонтований розділ у форматі, придатному для магнітоли чи плеєра.
    """
    try:
        data = plistlib.loads(_diskutil("list", "-plist", "external", "physical"))
    except (OSError, RuntimeError, subprocess.TimeoutExpired):
        return []
    drives = []
    for d in data.get("AllDisksAndPartitions", []):
        disk = d.get("DeviceIdentifier", "")
        try:
            info = _info(disk)
        except (OSError, RuntimeError, subprocess.TimeoutExpired):
            continue
        if not _is_external_whole_disk(info):
            continue
        parts = d.get("Partitions") or ([d] if d.get("MountPoint") or d.get("VolumeName") else [])
        volumes = []
        for p in parts:
            if p.get("Content") == "EFI":
                continue  # службовий розділ
            try:
                pi = _info(p["DeviceIdentifier"])
            except (OSError, RuntimeError, subprocess.TimeoutExpired, KeyError):
                continue
            volumes.append({
                "id": p["DeviceIdentifier"],
                "name": pi.get("VolumeName") or "",
                "fs": pi.get("FilesystemType") or "",
                "fs_name": pi.get("FilesystemUserVisibleName") or p.get("Content") or "невідомо",
                "mount": pi.get("MountPoint") or "",
            })
        name = (info.get("IORegistryEntryName") or info.get("MediaName") or disk).removesuffix(" Media")
        drives.append({
            "disk": disk,
            "name": name,
            "size": info.get("Size") or d.get("Size") or 0,
            "volumes": volumes,
            "usable": any(v["mount"] and v["fs"] in DEVICE_FS for v in volumes),
        })
    return drives


def clean_label(label):
    """Мітка тому: латиниця/цифри/_, до 11 символів, великими (обмеження FAT32)."""
    return re.sub(r"[^A-Z0-9_]", "", translit(label or "").replace(" ", "_").upper())[:11] or "MUSIC"


def format_drive(disk, fs, label):
    """Стирає ВЕСЬ диск і створює один розділ (MBR — його читають усі магнітоли й плеєри).

    Повертає точку монтування нового тому. Кидає ValueError/RuntimeError.
    """
    if fs not in FORMATS:
        raise ValueError("Невідомий формат")
    if not re.fullmatch(r"disk\d+", disk or ""):
        raise ValueError("Некоректний диск")
    if disk not in {d["disk"] for d in list_drives()}:
        raise ValueError("Диск не знайдено серед зовнішніх флешок")
    if not _is_external_whole_disk(_info(disk)):  # повторна перевірка безпосередньо перед стиранням
        raise ValueError("Це не зовнішній фізичний диск — форматування заборонено")
    label = clean_label(label)
    _diskutil("eraseDisk", FORMATS[fs], label, "MBRFormat", f"/dev/{disk}", timeout=600)
    for d in list_drives():
        if d["disk"] == disk:
            for v in d["volumes"]:
                if v["mount"]:
                    return v["mount"]
    return f"/Volumes/{label}"


def choose_folder():
    """Відкриває вікно вибору папки Finder. Повертає шлях або None, якщо скасовано."""
    script = 'POSIX path of (choose folder with prompt "Обери папку для музики")'
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        return None
    return r.stdout.strip().rstrip("/") or "/"
