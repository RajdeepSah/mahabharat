#!/usr/bin/env python3
"""Can this computer run the pipeline? Needs only Python 3.9+; takes about a minute.

Copy this one file to the HP and run:  python3 machine_check.py
It sends nothing anywhere. Results are printed and saved to machine-check.json beside you.
"""

import ctypes
import json
import os
import platform
import re
import shutil
import subprocess
import time

# Measured with this same script on the Acer Nitro (Ryzen 7 6800H), then used to scale the estimates.
REFERENCE = {"encode_fps": 37.9, "maths_seconds": 0.55, "render_seconds": 127}  # a 71 s film, nothing cached


def cpu_name():
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            found = re.search(r"model name\s*:\s*(.+)", f.read())
            if found:
                return found.group(1)
    except OSError:
        pass
    return platform.processor() or platform.machine()


def memory_gb():
    try:
        with open("/proc/meminfo", encoding="utf-8") as f:
            text = f.read()
        return tuple(round(int(re.search(rf"{k}:\s+(\d+)", text).group(1)) / 1048576, 1) for k in ("MemTotal", "MemAvailable"))
    except (OSError, AttributeError):
        pass
    if os.name == "nt":

        class Status(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (n, ctypes.c_ulonglong) for n in ("total", "free", "a", "b", "c", "d", "e")
            ]

        s = Status(length=ctypes.sizeof(Status))
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
        return round(s.total / 2**30, 1), round(s.free / 2**30, 1)
    return None, None


def maths_seconds():
    """A fixed amount of plain arithmetic: a rough measure of one core."""
    began, total = time.perf_counter(), 0
    for i in range(12_000_000):
        total += i * i % 7
    return round(time.perf_counter() - began, 2)


def encode_fps(limit=25):
    """The heaviest regular job: moving a still and compressing it as 1080x1920 video. Stops after `limit` seconds."""
    if not shutil.which("ffmpeg"):
        return None, "ffmpeg is not installed"
    picture = "gradients=s=1404x2496:d=1:r=1:n=4,noise=alls=12,loop=-1:1:0"
    move = "zoompan=z='1+0.0008*on':d=1:s=1080x1920:fps=24"
    cmd = ["ffmpeg", "-hide_banner", "-f", "lavfi", "-i", picture, "-vf", move, "-t", "30",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-f", "null", "-"]
    began = time.perf_counter()
    try:
        log = subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=limit).stderr
    except subprocess.TimeoutExpired as stopped:
        log = (stopped.stderr or b"").decode(errors="replace") if isinstance(stopped.stderr, bytes) else stopped.stderr or ""
    took = time.perf_counter() - began
    frames = [int(n) for n in re.findall(r"frame=\s*(\d+)", log)]
    return (round(frames[-1] / took, 1), "") if frames and frames[-1] else (None, log.strip().splitlines()[-1:] or "no frames")


def main():
    total, free = memory_gb()
    fps, note = encode_fps()
    result = {
        "system": f"{platform.system()} {platform.release()}", "cpu": cpu_name(), "cores": os.cpu_count(),
        "memory_gb": total, "memory_free_gb": free, "disk_free_gb": round(shutil.disk_usage(os.path.expanduser("~")).free / 1e9),
        "python": platform.python_version(), "maths_seconds": maths_seconds(), "encode_fps": fps, "note": note,
        "gpu": (subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], check=False, capture_output=True,
                               text=True).stdout.strip() if shutil.which("nvidia-smi") else "") or "none found",
    }  # fmt: skip
    for key, value in result.items():
        print(f"{key:>16}: {value}")
    print()
    if total and total < 7.5:
        print("- Memory: under 8 GB. Render with --workers 1.")
    elif total:
        print(f"- Memory: {total} GB is enough. Use --workers {1 if total < 12 else 2 if total < 20 else 4}.")
    if fps is None:
        print("- Video: install ffmpeg first (Ubuntu: sudo apt install ffmpeg; Windows: winget install ffmpeg).")
    elif REFERENCE["encode_fps"]:
        slower = REFERENCE["encode_fps"] / fps
        minutes = REFERENCE["render_seconds"] * slower / 60
        print(f"- Video: {slower:.1f}x the Nitro's time. A 70-second film from nothing should take roughly {max(minutes, 1):.0f} minutes.")
        print("  This is an estimate from compression speed alone. The real test is running `katha render` there.")
    print("- AI video cannot be made on this machine without a large graphics card; the pipeline does not need it to.")
    with open("machine-check.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)


if __name__ == "__main__":
    main()
