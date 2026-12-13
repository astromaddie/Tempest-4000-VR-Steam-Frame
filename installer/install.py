#!/usr/bin/env python3
"""Prepare a separate VR executable beside the original Steam Windows game."""
import argparse
import hashlib
import os
from pathlib import Path
import runpy
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
STOCK = "591fa01282c4a62eaed8583dac845c369d9330e7e5052e95856b80c8eba2fb1a"
PATCHED = "0f42fc5b7b98770d2700bc90d7c5a66b5f1155ad69e8183263b843ee95aefe2e"
TOOL = "a9b0e264a6a25f56ab46925a219869372f53c505d92ec5551cd01269a5e77e9b"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--game", type=Path, required=True, help="the Steam Tempest 4000 folder")
    p.add_argument("--build", type=Path, required=True, help="folder with the Win32 bridge and game_patch.py")
    p.add_argument("--check", action="store_true", help="test the patch without writing files")
    args = p.parse_args()
    win = args.game / "Win10"
    game = bytearray((win / "Tempest4000.exe").read_bytes())
    if sha(game) != STOCK:
        sys.exit("The patch needs the Win10 executable from Steam build 3286015.")
    tool = args.build / "game_patch.py"
    if sha(tool.read_bytes()) != TOOL:
        sys.exit("Use game_patch.py from the pinned mod.")
    dll = (args.build / "t4k_openxr.dll").read_bytes()
    offset = int.from_bytes(dll[60:64], "little")
    if dll[:2] != b"MZ" or dll[offset:offset + 6] != b"PE\0\0\x4c\x01":
        sys.exit("Build t4k_openxr.dll for Win32.")
    runpy.run_path(str(tool))["patch"](game)
    if sha(game) != PATCHED:
        sys.exit("Unexpected patch result. Nothing installed.")
    if args.check:
        print("Verified Win10 game, patch result and Win32 bridge format")
        return
    launcher = Path.home() / "Games/Tempest4000VR/launch.sh"
    launcher.parent.mkdir(parents=True, exist_ok=True)
    files = [(win / "Tempest4000VR.exe", game), (win / "t4k_openxr.dll", dll),
             (launcher, (ROOT / "launch.sh").read_bytes())]
    for dest, content in files:
        if dest.is_symlink() or (dest.exists() and dest.read_bytes() != content):
            sys.exit(f"Back up {dest} before installing this version.")
    for dest, content in files:
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            out = Path(tmp) / dest.name
            out.write_bytes(content)
            out.chmod(0o755)
            os.replace(out, dest)
    print("Select Proton Experimental (ARM64) and use this Steam launch option")
    print(f'"{launcher}" %command%')


if __name__ == "__main__":
    main()
