#!/usr/bin/env python3
# Copyright (c) 2026 Alex313031
"""Makes one of the zip packages for the GN build.

The zip with the files of a release, the extra package and the LZMA SDK: what
the top level GNUmakefile makes in its "zip", "extra" and "sdk" targets. A
package is put together from three kinds of things, and where two of them
give a file the same name the later one wins:

  --manifest LIST --root DIR   the files LIST names, one on a line, relative
                               to DIR, under the same names
  --tree DIR[=WHERE]           everything in DIR, at the top of the package
                               or in the directory WHERE of it
  --file FILE[=NAME]           one file, under its own name at the top, or
                               as NAME

  make_package.py --output 7zip-legacy-26.06-x86-extra.zip --depfile extra.d \\
      --tree DOC/extra --file 7za.exe --file 7-ZipFar.dll=Far/7-ZipFar.dll

--depfile writes what the package was made of, in the form Ninja reads, so
that it is made again when any of it changes.

Needs nothing but Python, 3.7 or later.
"""

import argparse
import os
import sys
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", required=True, help="the zip file to write")
    parser.add_argument("--depfile", help="a Ninja depfile to write")
    parser.add_argument("--manifest", help="a list of files, one on a line")
    parser.add_argument("--root", default=".", help="what the list is relative to")
    parser.add_argument("--tree", action="append", default=[],
                        help="a directory, or directory=where-in-the-package")
    parser.add_argument("--file", action="append", default=[],
                        help="a file, or file=name-in-the-package")
    args = parser.parse_args()

    # name in the package -> file it comes from
    members = {}

    if args.manifest:
        with open(args.manifest, encoding="utf-8") as f:
            for line in f:
                name = line.strip()
                if name:
                    members[name] = os.path.join(args.root, name)

    for item in args.tree:
        top, _, where = item.partition("=")
        if not os.path.isdir(top):
            sys.exit("no such directory: " + top)
        for directory, subdirs, files in os.walk(top):
            subdirs.sort()
            for name in sorted(files):
                source = os.path.join(directory, name)
                inside = os.path.relpath(source, top).replace(os.sep, "/")
                members[where + "/" + inside if where else inside] = source

    for item in args.file:
        source, _, name = item.partition("=")
        members[name or os.path.basename(source)] = source

    missing = [source for source in members.values() if not os.path.isfile(source)]
    if missing:
        sys.exit("no such file: " + ", ".join(missing))

    # Written beside the output and moved over it, so that a run that fails
    # does not leave half a package under the real name.
    partial = args.output + ".tmp"
    with zipfile.ZipFile(partial, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(members):
            z.write(members[name], name)
    os.replace(partial, args.output)

    if args.depfile:
        deps = sorted(set(members.values()))
        if args.manifest:
            deps.append(args.manifest)
        with open(args.depfile, "w", encoding="utf-8") as f:
            f.write(args.output.replace(" ", "\\ ") + ":")
            for dep in deps:
                f.write(" \\\n  " + dep.replace(os.sep, "/").replace(" ", "\\ "))
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
