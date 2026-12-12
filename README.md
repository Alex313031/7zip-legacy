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
| `7zip-legacy_x86_installer.exe` | The installer |
| `7zip-legacy_x86.zip` | The files the installer installs, to unpack by hand |
| `7zip-legacy_x86_extra.zip` | 7-Zip Extra: the standalone `7za.exe`, the libraries `7za.dll` and `7zxa.dll`, and the plugin for Far Manager |
| `7zip-legacy_x86_lzma_sdk.zip` | The LZMA SDK: its source code, `7zr.exe`, `lzma.exe`, `7zdec.exe` and the SFX modules for installers |
| `7zip-legacy_x86_portable.exe` | 7-Zip File Manager as one file, with every format built in. Needs no installation and nothing beside it, so it can be run from a USB drive |

Those are the 32-bit ones. The 64-bit ones have `x64` in the name where these
have `x86`.

The installer installs what a 7-Zip release does: `7z.exe`, `7z.dll`,
`7zFM.exe`, `7zG.exe`, the shell extension `7-zip.dll`, the two SFX modules,
the help and the translations.

The first four are what [7-zip.org](https://7-zip.org/download.html) has for
download, packaged differently. The portable one is a program upstream's
makefiles build and upstream does not publish. It is in English only, and
its Help command does nothing, unless the `Lang` folder and `7-zip.chm` from
the zip are put beside it. Nothing is a 7z archive, which takes a 7-Zip to unpack.
Each architecture has packages of its own, where upstream's Extra and SDK
have every architecture in one. There is no `.msi`, and `7zr.exe` is in the
SDK and not a download by itself.

## What is different from upstream

- **Windows NT 4.0 on x86.** The minimum Windows version in `C/Precomp.h` is
  lowered to NT 4.0, and the functions that NT 4.0 does not have are looked up
  at run time or replaced. Upstream's code already allowed for some of this;
  the File Manager, the GUI, the shell extension, the installer and the
  uninstaller needed more.
- **A whole release builds with MinGW.** Upstream's GNU makefiles cover the
  console programs and `7z.dll`. This fork adds the ones for the File Manager,
  the GUI, the shell extension, the SFX modules, the installer, the
  uninstaller, the smaller DLLs and the Far Manager plugin: everything
  upstream's nmake makefiles build. A `GNUmakefile` at the top builds and
  packages all of it, also as a cross build from Linux.
- **A GN and Ninja build**, through
  [gn-legacy](https://github.com/Alex313031/gn-legacy), for every program
  upstream's nmake makefiles build.
- **Every download from either build**: the installer, which is
  `7zipInstall.exe` with the files of a release packed behind it as
  upstream's is, and the three zip files.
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
    make release         # the installer, and the three zip files beside it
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
`7z`, `7za` or `7zr`). With `make` the zip files need `zip` or a 7-Zip that
writes them; the GN build makes all four packages as part of `all`. The GN build also needs Python, 3.7 or later.

Both builds use the C versions of the CRC, AES, SHA and LZMA code unless
told to use the assembly ones (`make ASM=1`, or `sevenzip_use_asm = true` for
GN), which needs UASM or Asmc on the machine doing the build. The builds on
the releases page are made with the assembly code.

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
