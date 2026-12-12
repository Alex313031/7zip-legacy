# 7-Zip Legacy

[7-Zip](https://7-zip.org) 26.06 for older versions of Windows, back to
Windows NT 4.0.

This is a fork of [ip7z/7zip](https://github.com/ip7z/7zip), on the branch
`alex`. It is not made by Igor Pavlov, the author of 7-Zip. Bugs in it go in
[this repository's issues](https://github.com/Alex313031/7zip-legacy/issues),
not to him.

## Supported systems

| Build | Runs on |
|-------|---------|
| 32-bit (x86) | Windows NT 4.0, 2000, XP and everything later, up to Windows 11 |
| 64-bit (x64) | Windows XP x64 Edition / Server 2003 x64 and everything later, up to Windows 11 |

Upstream's own x86 builds need Windows 2000. The x86 build of this fork has
been run on Windows NT 4.0.

On Windows NT 4.0:

- The toolbar and the address bar of 7-Zip File Manager need version 4.70 or
  later of `comctl32.dll`, which comes with Internet Explorer 3 or later.
- The help needs HTML Help (`hh.exe`), which comes with Internet Explorer 4 or
  later. Without it the Help command does nothing.

## Download

Builds are on the [releases page](https://github.com/Alex313031/7zip-legacy/releases).
For now there is one, the `ci-build` prerelease, which is replaced each time
the build is run:

| File | What it is |
|------|------------|
| `7zip-legacy_x86_installer.exe` | The installer, 32-bit |
| `7zip-legacy_x64_installer.exe` | The installer, 64-bit |
| `7zip-legacy_x86.zip` | Every program of the build, with the help and the translations, 32-bit |
| `7zip-legacy_x64.zip` | The same, 64-bit |

The installer installs what a 7-Zip release does: `7z.exe`, `7z.dll`,
`7zFM.exe`, `7zG.exe`, the shell extension `7-zip.dll`, the two SFX modules,
the help and the translations. The zip also has the programs that are not
part of a release, such as the standalone `7za.exe`, `7zz.exe` and `7zr.exe`.

## What is different from upstream

- **Windows NT 4.0 on x86.** The minimum Windows version in `C/Precomp.h` is
  lowered to NT 4.0, and the functions that NT 4.0 does not have are looked up
  at run time or replaced. Upstream's code already allowed for some of this;
  the File Manager, the GUI, the shell extension, the installer and the
  uninstaller needed more.
- **A whole release builds with MinGW.** Upstream's GNU makefiles cover the
  console programs and `7z.dll`. This fork adds the ones for the File Manager,
  the GUI, the shell extension, the SFX modules, the installer and the
  uninstaller, and a `GNUmakefile` at the top that builds all of it, also as a
  cross build from Linux.
- **A GN and Ninja build**, through
  [gn-legacy](https://github.com/Alex313031/gn-legacy), for every program
  upstream's nmake makefiles build.
- **An installer from either build**: `7zipInstall.exe` with the files of a
  release packed behind it, which is how upstream's is made.
- **A build on GitHub Actions** for x86 and x64, which also checks that the
  x86 programs still import nothing that NT 4.0 lacks.

The archiver itself is not changed: formats, codecs and command line are
upstream's.

## Building

With the MinGW tools on `PATH`, from the top of the tree:

    make                 # everything, for x86
    make ARCH=x64        # for x64
    make dist            # the files of a release, in out/<arch>/dist/
    make installer       # out/<arch>/7zip-legacy-<version>-<arch>.exe
    make help            # the programs and the options

For Windows NT 4.0 the x86 toolchain has to be one whose runtime starts
there. The builds here use the i586 one from
[mingw-build](https://github.com/Alex313031/mingw-build).

With GN and Ninja, inside a gn-legacy checkout, with `"7zip-legacy:7zip_all"`
added to `public_deps` in its `src/BUILD.gn`:

    git clone https://github.com/Alex313031/7zip-legacy src/7zip-legacy
    ./gn args out/7zip            # target_os = "win", target_cpu = "x86", ...
    ./ninja -C out/7zip all

Making the installer needs a 7-Zip on the machine doing the build (`7zz`,
`7z`, `7za` or `7zr`). The GN build also needs Python, 3.7 or later.

Upstream's nmake makefiles for MSVC are still there.

[DOC/REPO_GUIDE.md](DOC/REPO_GUIDE.md) has the rest: what each directory
holds, which directory builds which program, every build option, and how the
NT 4.0 support is done.

## License

7-Zip is free software under the GNU LGPL, except for a few files under BSD
licenses and the RAR decoder, which also carries the unRAR license
restriction. See [DOC/License.txt](DOC/License.txt).

7-Zip Copyright (C) 1999-2026 Igor Pavlov.
The changes of this fork Copyright (C) 2026 Alex313031.
