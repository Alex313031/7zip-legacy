#!/usr/bin/env python3
# Copyright (c) 2026 Alex313031
"""Assembles one of the files in Asm/x86 for the GN build.

They are in MASM syntax, which the compiler's own assembler does not read, so
this runs one that does: UASM, Asmc or JWasm, whichever --asm names. All it
adds is that the assembler is looked for on PATH, that it says nothing unless
something is wrong, and a plain message when there is no assembler.

  run_asm.py --asm uasm --cpu x64 --output obj/7zCrcOpt.o Asm/x86/7zCrcOpt.asm

Needs nothing but Python, 3.7 or later.
"""

import argparse
import os
import shutil
import subprocess
import sys

# What CPP/7zip/7zip_gcc.mak gives the assembler in a MinGW build. For x86,
# ABI_CDECL: without it the code is assembled for the fastcall convention of
# Microsoft's compiler, which is not what GCC and Clang call it with.
FLAGS = {
    "x86": ["-coff", "-DABI_CDECL"],
    "x64": ["-win64"],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--asm", required=True,
                        help="the assembler: a name on PATH, or a path")
    parser.add_argument("--cpu", required=True, choices=sorted(FLAGS))
    parser.add_argument("--output", required=True, help="the object file")
    parser.add_argument("source")
    args = parser.parse_args()

    assembler = shutil.which(args.asm)
    if not assembler:
        sys.exit("sevenzip_use_asm needs a MASM-syntax assembler (UASM or "
                 "Asmc), and there is no '%s'. Put it on PATH, or give its "
                 "path in sevenzip_asm in args.gn." % args.asm)

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    result = subprocess.run(
        [assembler, "-nologo"] + FLAGS[args.cpu] + ["-Fo" + args.output, args.source],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode != 0 or not os.path.isfile(args.output):
        sys.stdout.write(result.stdout.decode("utf-8", "replace"))
        return result.returncode or 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
