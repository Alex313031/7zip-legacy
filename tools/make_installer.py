#!/usr/bin/env python3
# Copyright (c) 2026 Alex313031
"""Makes the 7-Zip installer for the GN build.

7zipInstall.exe installs the files of a 7z archive that follows its own last
byte. This gathers the files of a release, packs them, and writes
7zipInstall.exe with the archive after it. The top level GNUmakefile does the
same in its "installer" target.

  make_installer.py --stub 7zipInstall.exe --output 7zip-legacy-26.06-x86.exe \\
      --stage-dir gen/installer --docs DOC/dist \\
      --file 7z.exe --file 7zipUninstall.exe=Uninstall.exe ...

  make_installer.py --print-version C/7zVersion.h
"""

import argparse
import os
import re
import shutil
import subprocess
import sys


def find_archiver():
    for name in ("7zz", "7z", "7za", "7zr"):
        path = shutil.which(name)
        if path:
            return path
    return None


def print_version(header):
    with open(header, encoding="utf-8") as f:
        match = re.search(r'#define\s+MY_VERSION_NUMBERS\s+"([^"]+)"', f.read())
    if not match:
        sys.exit("no MY_VERSION_NUMBERS in " + header)
    print(match.group(1))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--print-version", metavar="7zVersion.h")
    parser.add_argument("--stub", help="7zipInstall.exe")
    parser.add_argument("--output", help="the installer to write")
    parser.add_argument("--stage-dir", help="where to gather the files; emptied first")
    parser.add_argument("--docs", help="DOC/dist: help, license, readme, translations")
    parser.add_argument("--file", action="append", default=[],
                        help="a built file, or built=name-in-the-installer")
    parser.add_argument("--sevenzip", help="the archiver; found on PATH if not given")
    args = parser.parse_args()

    if args.print_version:
        print_version(args.print_version)
        return 0

    for name in ("stub", "output", "stage_dir"):
        if not getattr(args, name):
            parser.error("--%s is required" % name.replace("_", "-"))

    archiver = args.sevenzip or find_archiver()
    if not archiver:
        sys.exit("the installer needs a 7-Zip to pack its files: "
                 "7zz, 7z, 7za or 7zr on PATH")

    stage = os.path.abspath(args.stage_dir)
    files = os.path.join(stage, "files")
    shutil.rmtree(stage, ignore_errors=True)
    # copytree makes the directory it copies to, and before Python 3.8 --
    # 3.7 is the newest there is for Windows XP -- refuses one that exists.
    if args.docs:
        shutil.copytree(args.docs, files)
    else:
        os.makedirs(files)
    for item in args.file:
        source, _, name = item.partition("=")
        shutil.copy2(source, os.path.join(files, name or os.path.basename(source)))

    # The installer's decoder has LZMA and BCJ2 only: no LZMA2, which is the
    # default, and no plain BCJ filter. LZMA with no filter is what every
    # 7-Zip can make.
    archive = os.path.join(stage, "installer.7z")
    subprocess.run(
        [archiver, "a", "-t7z", "-mx=9", "-m0=LZMA:d=25", "-mf=off", "-ms=on",
         "-mmt=1", "-bso0", "-bsp0", archive, "."],
        cwd=files, check=True)

    with open(args.output, "wb") as out:
        for part in (args.stub, archive):
            with open(part, "rb") as f:
                shutil.copyfileobj(f, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
