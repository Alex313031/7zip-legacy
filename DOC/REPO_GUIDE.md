# A guide to the 7-Zip source tree

What is in this repository, which directory builds which program, where the
build files are and how to use them. Written against 7-Zip 26.06.

Upstream's own notes are in [readme.txt](readme.txt). This document
covers the same ground in more detail and adds what matters for legacy Windows.

## The short version

- The code is in three layers: `C/` (compression and hashing, plain C),
  `CPP/` (everything else, C++), and `Asm/` (optional faster versions of a few
  C files).
- Nothing is built from the top of the tree. **Each program has its own
  directory, and you build from inside that directory.**
- The directories that produce a program are under `CPP/7zip/Bundles/`,
  `CPP/7zip/UI/` and `C/Util/`. Everything else is source that those
  directories pick files from.
- There are three build systems side by side: `makefile` (nmake, MSVC),
  `makefile.gcc` (GNU make, GCC or Clang, including MinGW) and `.dsp`/`.dsw`
  (Visual C++ 6 projects). Upstream's `makefile.gcc` files cover the console
  programs and `7z.dll` only; this fork adds the rest, so GNU make builds a
  whole release, and the installer, as nmake does.

## Top level

| Directory | What it holds |
|-----------|---------------|
| `C/` | The compression, hashing and crypto code in C: LZMA, LZMA2, XZ, PPMd, BCJ filters, CRC, SHA, AES, plus a small C-only 7z decoder. This is also what the LZMA SDK is made from. |
| `CPP/` | The archiver itself in C++: archive formats, codec wrappers, the console program, the file manager, the GUI and the shell extension. |
| `Asm/` | Assembly versions of some `C/` files (CRC, AES, SHA-1, SHA-256, LZMA decoder, match finder, sort). Optional: every one has a C fallback. `x86/` is MASM syntax and serves both x86 and x64, `arm64/` is GNU syntax, `arm/` is for Windows on ARM. |
| `DOC/` | Text documentation: `readme.txt` (build notes), `7zFormat.txt` (the .7z format), `Methods.txt` (codec IDs), `lzma.txt` (LZMA SDK notes), `src-history.txt` (changelog), the licenses, and `7zip.wxs` / `7zip.hhp` (the WiX installer script and help project). |

## C/

Flat directory of `.c` and `.h` files, one algorithm per pair. Files worth
knowing by name:

- `Precomp.h` - included first by every C file. **This is where the minimum
  Windows version is chosen** (`Z7_WIN32_WINNT_MIN`, see the last section).
- `7zWindows.h` - the one place `<windows.h>` is included from, with fixes for
  old SDKs (`Z7_OLD_WIN_SDK`).
- `Compiler.h` - compiler detection and warning control.
- `CpuArch.c/.h` - CPU feature detection, endianness and unaligned access.
- `Threads.c/.h`, `Alloc.c/.h` - threads, events and memory, wrapping Win32
  (or pthreads elsewhere).
- `7zTypes.h` - the basic types (`UInt32`, `SRes`, `ISzAlloc`) used everywhere.

`C/Util/` holds the programs written in C only:

| Directory | Builds | What it is |
|-----------|--------|------------|
| `7z/` | `7zDec.exe` | Minimal 7z extractor in C. A good first target on a new platform. |
| `Lzma/` | `LZMAc.exe` | LZMA file compressor. |
| `LzmaLib/` | `LZMA.dll` | LZMA as a DLL with a simple API. |
| `SfxSetup/` | `7zS2.sfx` | Small C self-extractor stub for installers. |
| `7zipInstall/` | `7zipInstall.exe` | **The 7-Zip installer** (the .exe setup). |
| `7zipUninstall/` | `7zipUninstall.exe` | Its uninstaller. |

The `.mak` files in `C/` are the GNU make rules for these (`7zip_gcc_c.mak`),
with the same `var_*` and `warn_*` settings files as in `CPP/7zip/`.

## CPP/

| Directory | What it holds |
|-----------|---------------|
| `CPP/Common/` | Portable C++ helpers with no Windows UI in them: strings (`MyString`), vectors (`MyVector`), COM smart pointers (`MyCom.h`), command line parsing, UTF conversion, wildcards. `MyWindows.h` and `MyWindows.cpp` supply Windows types on non-Windows systems. |
| `CPP/Windows/` | Thin C++ wrappers over Win32: files (`FileIO`, `FileFind`, `FileDir`, `FileName`), registry, shell, DLL loading, threads, system information. `Control/` wraps dialogs and common controls for the GUI programs. **Most legacy Windows fixes land here.** |
| `CPP/7zip/` | 7-Zip proper. See below. |
| `CPP/Build.mak` | The shared nmake rules: compiler and linker flags for every MSVC build. |

### CPP/7zip/

| Directory | What it holds |
|-----------|---------------|
| `Archive/` | One handler per archive format. Big formats have a directory (`7z/`, `Zip/`, `Rar/`, `Tar/`, `Cab/`, `Iso/`, `Wim/`, `Udf/`, `Nsis/`, `Chm/`), the rest are single files (`GzHandler.cpp`, `XzHandler.cpp`, `VhdHandler.cpp` and about fifty more). `Common/` is shared helpers, `Icons/` the file-type icons. |
| `Compress/` | C++ codec classes: Deflate, BZip2, PPMd, Zstd, the RAR decoders, and wrappers that expose the `C/` code (LZMA, LZMA2, XZ, BCJ) as codecs. |
| `Crypto/` | AES, ZipCrypto, WinZip AES, RAR and 7z key derivation. |
| `Common/` | Stream classes, buffers, codec creation (`CreateCoder`), progress, method properties. |
| `UI/` | The programs' user interfaces. See below. |
| `Bundles/` | Build directories for standalone programs. See below. |
| `*.h` at this level | The COM-style interfaces everything talks through: `IStream.h`, `ICoder.h`, `IProgress.h`, `IPassword.h`, `PropID.h`. `Guid.txt` lists the interface IDs. `MyVersion.h` and `MyVersionInfo.rc` carry the version. |

#### How the pieces fit: codecs, 7z.dll and "bundles"

7-Zip is modular. Formats and codecs register themselves at startup (the
`*Register.cpp` files), and a program supports whatever was linked into it.
That gives two ways to ship:

1. **Split:** a small front end plus `7z.dll`, which holds every format and
   codec. This is what the normal install does: `7z.exe`, `7zFM.exe` and
   `7zG.exe` all load `7z.dll`. These front ends are built with
   `Z7_EXTERNAL_CODECS`.
2. **Bundled:** one file with the formats linked in, needing no DLL. That is
   what `Bundles/` is for.

#### CPP/7zip/UI/ - the front ends

| Directory | Builds | What it is |
|-----------|--------|------------|
| `Console/` | `7z.exe` | The command line program. Needs `7z.dll`. |
| `FileManager/` | `7zFM.exe` | The file manager. Needs `7z.dll`. Most of the `.rc` dialog files are here. |
| `GUI/` | `7zG.exe` | The compress, extract and benchmark dialogs, started by the shell extension and by `7zFM`. Needs `7z.dll`. |
| `Explorer/` | `7-zip.dll` | The Explorer shell extension (context menu, drag and drop). |
| `Far/` | `7-ZipFar.dll` | Plugin for Far Manager. |
| `Client7z/` | `7zcl.exe` | Sample showing how to use the DLL from your own program. |
| `Common/` | - | The archiver logic shared by all front ends: opening archives, extract, update, benchmark, command line. No program of its own. |
| `Agent/` | - | Glue that presents an archive as a folder, used by the file manager, Explorer and Far code. No program of its own. |

#### CPP/7zip/Bundles/ - standalone builds

These directories contain almost no source. Each is a makefile that lists
which files from the rest of the tree go into one program, plus defines that
cut features.

| Directory | Builds | What it is |
|-----------|--------|------------|
| `Alone/` | `7za.exe` | Console, standalone, common formats only (7z, xz, zip, gzip, bzip2, tar, cab). |
| `Alone2/` | `7zz.exe` | Console, standalone, all formats. |
| `Alone7z/` | `7zr.exe` | Console, standalone, 7z only, reduced. |
| `Fm/` | `7zFM.exe` | File manager, standalone, all formats linked in. |
| `Format7zF/` | `7z.dll` | **The main DLL**: all formats and codecs. `Arc.mak` and `Arc_gcc.mak` here are the master lists of format and codec files, shared with `Alone2` and `Fm`. |
| `Format7z/` | `7za.dll` | DLL with 7z support only. |
| `Format7zR/` | `7zra.dll` | Same, reduced (no encryption). |
| `Format7zExtract/` | `7zxa.dll` | 7z, extraction only. |
| `Format7zExtractR/` | `7zxr.dll` | 7z, extraction only, reduced. |
| `LzmaCon/` | `lzma.exe` | LZMA file compressor. |
| `SFXCon/` | `7zCon.sfx` | Console self-extractor stub. |
| `SFXWin/` | `7z.sfx` | Windows GUI self-extractor stub. |
| `SFXSetup/` | `7zS.sfx` | Self-extractor stub for installers (runs a program after extracting). |

A `.sfx` file is an ordinary executable. A self-extracting archive is that
file with a .7z archive appended.

#### What a normal 7-Zip install is made of

| Installed file | Built from |
|----------------|-----------|
| `7z.exe` | `CPP/7zip/UI/Console` |
| `7z.dll` | `CPP/7zip/Bundles/Format7zF` |
| `7zFM.exe` | `CPP/7zip/UI/FileManager` |
| `7zG.exe` | `CPP/7zip/UI/GUI` |
| `7-zip.dll` | `CPP/7zip/UI/Explorer` |
| `7z.sfx`, `7zCon.sfx` | `CPP/7zip/Bundles/SFXWin`, `SFXCon` |
| The setup .exe | `C/Util/7zipInstall`, with `7zipUninstall` |

## The build files

### Which file belongs to which build system

| File | Tool | Notes |
|------|------|-------|
| `makefile` | `nmake` (MSVC, or clang-cl) | Present in every program directory. The official builds are made this way. |
| `makefile.gcc` | GNU `make` (GCC, Clang, MinGW) | Upstream's for the console programs and `7z.dll`; this fork's for the GUI programs and the installer. See below. |
| `GNUmakefile` | GNU `make` | At the root only. This fork's: runs the `makefile.gcc` files. |
| `BUILD.gn`, `7zip.gni` | GN and Ninja, through [gn-legacy](https://github.com/Alex313031/gn-legacy) | This fork's. One `BUILD.gn` per program, see below. |
| `*.dsp`, `*.dsw` | Visual C++ 6 | Project and workspace files. Upstream uses them for development and debugging only. |
| `*.def` | linker | Export lists for the DLLs. |
| `resource.rc`, `*.rc` | resource compiler | Version info, icons, dialogs, string tables. |
| `*.manifest` | linker / `mt` | Application manifests. |

There is no CMake, Meson or `.vcxproj`/`.sln` anywhere.

### How an nmake makefile is put together

A program's `makefile` sets `PROG`, optional `CFLAGS` defines, and lists of
object files grouped by where the source lives (`COMMON_OBJS` for
`CPP/Common`, `WIN_OBJS` for `CPP/Windows`, `7ZIP_COMMON_OBJS`, `AR_OBJS`,
`COMPRESS_OBJS`, `C_OBJS` and so on). It then includes:

- small fragments that pick the assembly or the C version of one algorithm:
  `Crc.mak`, `Crc64.mak`, `Aes.mak`, `Sha1.mak`, `Sha256.mak`, `Sort.mak`,
  `LzmaDec.mak`, `LzFindOpt.mak`;
- `CPP/7zip/7zip.mak`, which joins the lists into `OBJS` and has the compile
  rule for each source directory;
- `CPP/Build.mak` (pulled in by `7zip.mak`), which has the compiler and linker
  flags. `Asm.mak` has the assembler rules.

The file list is the object list: to add a source file to a program you add
its `.obj` to the right group.

`CPP/7zip/makefile`, `Bundles/makefile` and `UI/makefile` only recurse into
the subdirectories (through `SubBuild.mak`) so that one `nmake` in `CPP/7zip`
builds everything. The programs in `C/Util` are not part of that and are built
one by one.

Variables you can pass to nmake:

| Variable | Effect |
|----------|--------|
| `PLATFORM=x86` / `x64` / `arm64` / `arm` / `ia64` | Target, and also the name of the output directory. |
| `OLD_COMPILER=1` | For Visual C++ 6 era compilers. |
| `MY_DYNAMIC_LINK=1` | Link the C runtime as a DLL (`-MD`). Default is static (`-MT`). |
| `SUB_SYS_VER=1` | Adds `/SUBSYSTEM:...,5.02` to the link. Without it the linker's default applies. |
| `USE_NO_ASM=1` | Use the C code in place of every assembly file. `USE_C_AES`, `USE_C_CRC`, `USE_C_SHA` and similar do it per algorithm. |
| `CC=clang-cl` | Build with clang-cl. |

Output goes into a directory named after `PLATFORM` (or `o` if it is not set)
inside the program's own directory, for example
`CPP/7zip/Bundles/Alone/x86/7za.exe`.

### How the GNU makefiles are put together

Same idea, different files:

| File in `CPP/7zip/` | Role |
|---------------------|------|
| `makefile.gcc` (in each program directory) | The object lists for that program. Ends by including `7zip_gcc.mak`. |
| `7zip_gcc.mak` | All compile and link rules. One explicit rule per source file. |
| `var_gcc.mak`, `var_gcc_x86.mak`, `var_gcc_x64.mak`, `var_clang_*.mak`, `var_mac_*.mak` | Settings for one compiler and CPU: `CC`, `CXX`, `MY_ARCH`, `USE_ASM`, and the output directory `O`. |
| `warn_gcc.mak`, `warn_clang.mak` | The warning flags. Builds use `-Werror`. |
| `cmpl_gcc.mak`, `cmpl_gcc_x86.mak`, `cmpl_clang_x64.mak`, ... | Three-line entry points: include a `var_` file, a `warn_` file, then the local `makefile.gcc`. **These are what you pass to `make -f`.** |
| `LzmaDec_gcc.mak` | Assembly or C choice for the LZMA decoder. |

Output goes into `b/` inside the program's directory: `b/g` for plain GCC,
`b/g_x86`, `b/g_x64`, `b/c_x64` for Clang, and so on.

Variables you can pass to make:

| Variable | Effect |
|----------|--------|
| `IS_MINGW=1` | Build for Windows. Set automatically when make runs on Windows; **must be given by hand when cross-compiling from Linux.** |
| `CC=`, `CXX=`, `RC=` | The compiler, C++ compiler and `windres` to use. |
| `USE_ASM=` (empty) | Do not use the assembly files. The `_x86` and `_x64` entry points turn assembly on, and it needs the `asmc` assembler (or `MY_ASM=` pointing at UASM, or `USE_JWASM=1`). |
| `O=` | Output directory. |
| `MY_ARCH=` | Architecture flags, for example `-m32`. Also a handy place for extra defines. |
| `DISABLE_RAR=1`, `DISABLE_RAR_COMPRESS=1` | Leave out RAR support, or just the RAR decoders (license reasons). |
| `ST_MODE=1` | Single-threaded build. |

**Which are whose:** upstream has a `makefile.gcc` only in `Bundles/Alone`,
`Alone2`, `Alone7z`, `Format7zF`, `LzmaCon`, `SFXCon`, `UI/Console`,
`UI/Client7z`, `C/Util/7z` and `C/Util/Lzma`. Everything with a window it
builds with nmake or the `.dsp` projects only, although `7zip_gcc.mak` has
compile rules for most of those sources. This fork adds the other fifteen:

| Directory | Builds |
|-----------|--------|
| `UI/FileManager` | `7zFM.exe` |
| `UI/GUI` | `7zG.exe` |
| `UI/Explorer` | `7-zip.dll`, the shell extension |
| `Bundles/SFXWin` | `7z.sfx` |
| `Bundles/SFXSetup` | `7zS.sfx` |
| `Bundles/Format7z` | `7za.dll` |
| `Bundles/Format7zExtract` | `7zxa.dll` |
| `UI/Far` | `7-ZipFar.dll`, the plugin for Far Manager |
| `C/Util/SfxSetup` | `7zS2.sfx`, and `7zS2con.sfx` with `SFX_CON=1` |
| `Bundles/Format7zR` | `7zra.dll` |
| `Bundles/Format7zExtractR` | `7zxr.dll` |
| `Bundles/Fm` | `7zFM.exe` with every format in it; `7zFM_standalone.exe` in `out/` |
| `C/Util/LzmaLib` | `LZMA.dll` |
| `C/Util/7zipInstall` | `7zipInstall.exe` |
| `C/Util/7zipUninstall` | `7zipUninstall.exe` |

Each is a list of objects, taken from the nmake `makefile` beside it and the
`BUILD.gn`, plus a rule for the few files the shared makefile has none for.
They want changing when upstream's lists do. They are for MinGW: these
programs are Windows only.

That is every directory upstream's nmake makefiles build. The last four are
in nothing upstream offers for download. `CPP/7zip/Archive/7z` has an old
makefile for a 7z-only `7z.dll` that upstream's own top level makefiles pass
over, and so does everything here.

The source has no unit tests. What comes nearest is the benchmark, `7z b`,
which also checks what the codecs put out.

## Building

### With MSVC, on Windows

From a Visual Studio command prompt for the target you want (for x86,
`vcvarsamd64_x86.bat` or `vcvars32.bat`):

    cd CPP\7zip
    nmake

That builds every program under `UI` and `Bundles`. For one program, run
`nmake` in its directory:

    cd CPP\7zip\Bundles\Alone
    nmake

The assembly files need `ml.exe` (x86) or `ml64.exe` (x64), which come with
Visual Studio. Add `USE_NO_ASM=1` to do without.

### With MinGW, from the top of the tree

`GNUmakefile` at the root (not upstream's; added by this fork) runs upstream's
`makefile.gcc` files for you and collects the results:

    make                 # everything, for x86
    make 7za             # one program
    make ARCH=x64        # for x64
    make dist            # the files of a release, in out/<arch>/dist/
    make installer       # the installer, out/<arch>/7zip-legacy-<version>-<arch>.exe
    make zip             # the same files zipped, out/<arch>/7zip-legacy-<version>-<arch>.zip
    make extra           # 7-Zip Extra, out/<arch>/7zip-legacy-<version>-<arch>-extra.zip
    make sdk             # the LZMA SDK, out/<arch>/7zip-legacy-<version>-<arch>-lzma-sdk.zip
    make release         # those four
    make clean           # remove out/
    make help            # the programs and the options

Programs land in `out/<arch>/`, object files in `out/<arch>/obj/<program>/`.
Nothing is written into the source directories. It expects the MinGW tools on
`PATH` under their target names (`i686-w64-mingw32-gcc`,
`x86_64-w64-mingw32-windres`). On Windows a tool that is not there under that
name is taken under its plain one (`gcc`, `windres`), so both kinds of MinGW
distribution work. `CROSS_COMPILE=` overrides the prefix, and `make help` shows
which tools were picked. It covers every
program that has a `makefile.gcc`: upstream's ten, and the fifteen this fork
added.

`make dist` gathers what a release installs, the set `DOC/dist/descript.ion`
names: `7z.exe`, `7z.dll`, `7zFM.exe`, `7zG.exe`, `7-zip.dll`, `7z.sfx`,
`7zCon.sfx`, `Uninstall.exe` (which is `7zipUninstall.exe`) and the contents
of `DOC/dist`. `make installer` packs that and appends it to
`7zipInstall.exe`, which is how upstream's installer is made: the program
looks for a 7z archive after its own last byte. Two things to know:

- The packing needs a 7-Zip on the machine doing the build: `7zz`, `7z`, `7za`
  or `7zr` on `PATH`, or `SEVENZIP=<path>`. The installer's decoder has LZMA
  and BCJ2 only, so the archive is made as plain LZMA; an archive made with
  the defaults (LZMA2) installs nothing.
- An x64 release also has `7-zip32.dll`, the x86 build of the shell
  extension. `make ARCH=x64 dist` builds it, so it needs the x86 compiler
  too. With `CROSS_COMPILE` given, give `X86_CROSS_COMPILE` as well, or
  `NO_SHELL32=1` to leave the DLL out.

The other three packages are zip files, made with `zip`, or with a 7-Zip
that writes zip files when there is no `zip` (`ZIP=<path>` to choose). Each
is for one architecture:

- `make zip`: `out/<arch>/dist`, zipped. The installer without the installer.
- `make extra`: upstream's 7-Zip Extra. `7za.exe`, `7za.dll`, `7zxa.dll`, the
  Far Manager plugin in `Far/` (named `7-ZipFar64.dll` for x64, as upstream
  does), and the help, license and history. `DOC/extra` has what is only in
  this package: its `readme.txt`, and the text files that go beside the
  plugin, which are in upstream's package and not in its source.
- `make sdk`: upstream's LZMA SDK. The source is the files
  `DOC/lzma-sdk/files.txt` names, taken from this tree, so with this fork's
  changes; the list is upstream's, plus this fork's `makefile.gcc` files for
  those programs. `DOC/lzma-sdk/pkg` is laid over it: what upstream's SDK has
  and its 7-Zip source does not (`CS/`, `Java/`, `LzmaSpec`, four documents,
  the installer example), kept as it came, and this fork's `readme.txt`.
  `bin/` gets `7zr.exe`, `lzma.exe`, `7zdec.exe`, `7zS2.sfx`, `7zS2con.sfx`
  and `7zSD.sfx`, which is `7zS.sfx` under the name upstream gives the build
  that uses `msvcrt.dll`.

When upstream's version changes, the version in `DOC/extra/readme.txt` and
`DOC/lzma-sdk/pkg/readme.txt` wants changing, and the files under
`DOC/extra/Far` and `DOC/lzma-sdk/pkg` and the list in `files.txt` want
comparing with upstream's new packages.

Upstream includes some SDK headers in mixed case (`<CommCtrl.h>`,
`<ShlObj.h>`). MinGW has them in lower case only, which matters when
cross-compiling on Linux, so this fork spells those includes in lower case.
MSVC does not care either way. After an update from upstream, a
`fatal error: ...: No such file or directory` on a Windows header in a cross
build means a new one has come in.

### With GN and Ninja

The `BUILD.gn` files (not upstream's; added by this fork) build everything
upstream's nmake makefiles do: all 19 programs and DLLs under `CPP/7zip` and
the seven under `C/Util`. They are written for
[gn-legacy](https://github.com/Alex313031/gn-legacy), which supplies the
toolchain and the `//build` configuration they import, so this repository has
to be inside a gn-legacy checkout:

    cd gn-legacy
    git clone https://github.com/Alex313031/7zip-legacy src/7zip-legacy

Add `"7zip-legacy:7zip_all"` to `public_deps` in gn-legacy's `src/BUILD.gn`,
then:

    ./gn args out/7zip            # target_os = "win", target_cpu = "x86", ...
    ./ninja -C out/7zip all       # or one program: 7z.exe, 7zFM.exe, 7z.dll

The binaries land in the output directory itself.

The four packages are part of `7zip_all`, so `all` makes them too, under the
names the make build gives them. By themselves:

    ./ninja -C out/7zip 7zip_installer    # 7zip-legacy-<version>-<cpu>.exe
    ./ninja -C out/7zip 7zip_zip          # 7zip-legacy-<version>-<cpu>.zip
    ./ninja -C out/7zip 7zip_extra        # 7zip-legacy-<version>-<cpu>-extra.zip
    ./ninja -C out/7zip 7zip_sdk          # 7zip-legacy-<version>-<cpu>-lzma-sdk.zip
    ./ninja -C out/7zip 7zip_release      # those four

`7zipInstall.exe` in the output directory is not it: that is the installer
without its files, and says "Can't find 7z archive" when run.

It is `7zipInstall.exe` with the files of a release packed behind it, made by
`tools/make_installer.py`, and like `make installer` it needs a 7-Zip on the
machine doing the build. A GN build has one target architecture, so an x64
installer and zip get `7-zip32.dll` only when `sevenzip_shell32_dll` in
`args.gn` names an x86 build of `7-zip.dll`.

The three zip files are made by `tools/make_package.py`, which needs nothing
but Python, from the same files as `make zip`, `make extra` and `make sdk`
(see above for what is in each). Each is made again when a file in it
changes, by way of a depfile.

How the files are laid out:

- `7zip.gni` at the root has the `sevenzip_binary()` template every program
  is made with, and the list of directories shared code comes from.
- The root `BUILD.gn` has the config every target is compiled with (warnings,
  `Z7_WIN32_WINNT_MIN`).
- Each program's directory has a `BUILD.gn` that says what the program is
  called, which defines it is compiled with, and which files it takes from
  each shared directory. Those lists are the nmake makefile's `*_OBJS` lists
  under other names (`COMMON_OBJS` is `common`, `7ZIP_COMMON_OBJS` is
  `sevenzip_common`, `AR_OBJS` is `ar`, `7Z_OBJS` is `ar_7z`, and so on), in
  the same order, so the two can be compared line by line after an update
  from upstream.
- `BUILD.gn` in `C/`, `C/Util/`, `CPP/`, `CPP/7zip/`, `UI/` and `Bundles/`
  are groups, one level of the tree each. `7zip_all` at the root is all of it.

Why programs list files and do not link libraries: every program compiles the
shared code with defines of its own, and the result differs. Of the 19
programs under `CPP/7zip` only `7zFM.exe` and `7zG.exe` get identical objects
out of the files they share. And formats and codecs register themselves from
static initializers, which a linker never takes out of a static library. So
the only libraries are the ones that are safe: `C:7zip_common` (all of `C/`),
`CPP/Common:cpp_common`, `CPP/Windows:cpp_windows` and
`CPP/Windows/Control:cpp_common_controls`, all compiled with no `Z7_` defines.
`7zcl.exe`, `LZMAc.exe` and `LZMA.dll` set none either and link them; they are
also what another project would link.

Things to know:

- The Windows version comes from gn-legacy's `winver` argument, which sets
  both `_WIN32_WINNT` and `Z7_WIN32_WINNT_MIN`. For NT 4.0: `winver = "NT4"`.
  Without it gn-legacy targets XP on x86 and Windows 7 on x64, not this
  fork's defaults in `C/Precomp.h`.
- The file lists follow the nmake makefiles, which is how the official
  Windows builds are made, not the `makefile.gcc` files. The one visible
  difference: upstream's `makefile.gcc` links `CrcReg.cpp` into `7z.exe`, so
  the make build's `7z i` lists CRC32 twice.
- The standalone File Manager in `Bundles/Fm` is `7zFM_standalone.exe` here.
  Upstream names it `7zFM.exe` like the other one.
- `7zFM.exe`, `7zFM_standalone.exe` and `7-zip.dll` are compiled without link
  time optimization when the compiler is GCC, because GCC's cannot link them.
- With `use_llvm = true` gn-legacy also turns on `.pdb` files. They are named
  after the whole file name (`7z.exe.pdb`, `7z.dll.pdb`, `7z.sfx.pdb`). A
  gn-legacy from before that change names them `7z.pdb` and stops with
  "Duplicate output file"; update it, or set `use_pdbs = false`.
- Assembly is off unless `sevenzip_use_asm = true` is in `args.gn`; see
  "The assembly code" below. Without it the C versions of the CRC, AES, SHA,
  sort and LZMA code are used.

### The assembly code

`Asm/x86` has faster versions of a few files in `C/`, for x86 and x64 both:
CRC32 and CRC64, AES, SHA-1, SHA-256, the sort of the BWT (bzip2), and for
x64 only the match finder and the inner loop of the LZMA decoder. Both builds
leave them out unless asked, and then need an assembler that reads MASM
syntax on the machine doing the build:
[UASM](https://github.com/Terraspace/UASM) or
[Asmc](https://github.com/nidud/asmc). The compiler's own assembler does not
read these files.

    make ASM=1                     # asmc or uasm from PATH
    make ASM=1 MY_ASM=/path/uasm   # or this one

    # in args.gn
    sevenzip_use_asm = true
    sevenzip_asm = "uasm"          # a name on PATH, or a path; this is the default

In the GN build `Asm:7zip_asm` assembles each file once, with
`tools/run_asm.py`, and `sevenzip_binary()` links the object in place of the
C file of the same name wherever a program's `c` list has it. So the lists
in the `BUILD.gn` files are the same with and without assembly.

What this fork had to change for it:

- `C/7zip_gcc_c.mak`, which the programs written in C are built with, gave
  the assembler the flags for Linux in a MinGW build too. The x86 programs
  then did not link, and the x64 ones linked with code that takes its
  arguments in the wrong registers. It now has the flags
  `CPP/7zip/7zip_gcc.mak` has.
- `Asm/x86/Sort.asm` included `7zAsm.asm` by a path that is only right from a
  program's directory. It now includes it as the other files do.

The assembly code runs on any x86 processor: the CRC and sort code use
nothing a Pentium lacks, and the AES and SHA code, which is for processors
with those instructions, is only called after the C code has asked the
processor for them. A build with assembly has been run under Wine, both
architectures and both builds, not yet on Windows NT 4.0 or on an old
processor. The builds on GitHub Actions are made with it: the workflow
downloads UASM, a fixed version checked against a checksum.

### With MinGW, one directory by hand

Tested with the i686 GCC 16.2.1 toolchain from gn-legacy. The output
directory has to exist first, because with `IS_MINGW` set the makefile calls
plain `mkdir`, as it would on Windows:

    B=/path/to/mingw/i686/bin
    cd CPP/7zip/Bundles/Alone
    mkdir -p b/g_x86
    make -j -f ../../cmpl_gcc_x86.mak IS_MINGW=1 USE_ASM= \
      CC=$B/i686-w64-mingw32-gcc \
      CXX=$B/i686-w64-mingw32-g++ \
      RC=$B/i686-w64-mingw32-windres

This gives `b/g_x86/7za.exe`, linked statically against the GCC runtime and
importing only system DLLs. `UI/Console` (`7z.exe`) builds the same way.

Known problem: `Bundles/Format7zF` (`7z.dll`) does not build with GCC 16. It
stops on `-Werror=array-bounds` in `CPP/7zip/Common/ProgressUtils.h`, reached
from `Archive/HandlerCont.cpp`. The root `GNUmakefile` passes
`-Wno-error=array-bounds` for that reason; by hand, add
`CXXFLAGS_BASE2=-Wno-error=array-bounds`.

### With GCC or Clang, natively on Linux or macOS

    cd CPP/7zip/Bundles/Alone2
    make -j -f ../../cmpl_gcc.mak        # or cmpl_clang.mak

That builds a native `7zz`. Useful as a quick check that a change still
compiles, nothing more for this project.

## Legacy Windows

### The minimum Windows version switch

`C/Precomp.h` defines `Z7_WIN32_WINNT_MIN` if nothing else has, and uses it
for `_WIN32_WINNT`. In this fork the defaults are `0x0400` (NT 4.0) on x86,
`0x0502` (Server 2003 / XP x64) on x64 and IA64, `0x0602` on 32-bit ARM and
`0x0A00` on ARM64. Upstream's are `0x0500` on x86, `0x0503` on x64 and `0x0600`
on both ARMs. Code all over the tree tests it to decide between
calling a newer API directly and looking it up at run time or doing without:

- `CPP/Windows/FileDir.cpp` - `CreateHardLinkW`, `MoveFileWithProgressW`
- `CPP/Windows/FileFind.cpp`, `FileSystem.cpp`, `Shell.cpp`
- `C/Alloc.c`
- `CPP/7zip/UI/FileManager/` (`Panel.h`, `RootFolder.cpp`, `FSFolderCopy.cpp`)
- `CPP/7zip/UI/GUI/GUI.cpp`, `Bundles/SFXWin/SfxWin.cpp`
- `CPP/7zip/UI/Explorer/RegistryContextMenu.cpp`, `C/Util/7zipUninstall`

To build for a different minimum, override it on the command line
(`-DZ7_WIN32_WINNT_MIN=0x0500`) rather than editing the file. The GN build always
does, from gn-legacy's `winver` argument.

### Where things stand for NT 4.0

The x86 build runs on Windows NT 4.0; it has been tried there. What that
took, on top of the minimum version switch:

- The PE header asks for subsystem version 4.0, which the MinGW build does
  already.
- With upstream's x86 default (`0x0500`), `CreateHardLinkW` and
  `MoveFileWithProgressW` (both Windows 2000) are in the import table of
  every program. With this fork's default (`0x0400`) they are looked up when
  they are needed.
- `7zFM.exe`, `7zG.exe`, the shell extension, the installer and the
  uninstaller imported more that a plain NT 4.0 does not have, and a program
  does not start when one import is missing. Each is now looked up at run
  time below `0x0500`, or replaced:

  | Was imported | From | Now |
  |--------------|------|-----|
  | `CreateToolhelp32Snapshot`, `Process32FirstW`, `Process32NextW` | kernel32, Windows 2000 | Looked up; without them the process list comes from `ntdll.dll` (`UI/FileManager/PanelItemOpen.cpp`) |
  | `MonitorFromWindow`, `GetMonitorInfo` | user32, Windows 2000 | Looked up (`CPP/Windows/Control/Dialog.cpp`) |
  | `SHGetSpecialFolderPathW` | shell32 4.71, the IE 4 desktop update | Made of `SHGetSpecialFolderLocation` and `SHGetPathFromIDListW` (`UI/FileManager/RootFolder.cpp`) |
  | `SHGetFolderPathW` | shell32 5.0 | The same, in `C/Util/7zipInstall` and `7zipUninstall` |
  | `HtmlHelpW` | `hhctrl.ocx`, HTML Help | Help is opened with `hh.exe`; without HTML Help installed only the help is missing (`UI/FileManager/HelpUtils.cpp`) |
  | `InitCommonControlsEx` | comctl32 4.70, IE 3 | Looked up (`UI/FileManager/Panel.cpp`) |

  MinGW's `libhtmlhelp.a` imports `HtmlHelpW` directly, where the SDK's
  `htmlhelp.lib` loads it on first use, which is why upstream's MSVC build
  does not have that one.

The CI build checks the x86 programs for this (`.github/workflows/build_win.yml`):
subsystem version 4, and none of the functions in the table in an import
table. That catches one of them coming back, with an update from upstream for
example. It cannot catch a new one. The way to find those is to compare the
import tables with the DLLs of an NT 4.0 installation, or to run the programs
there.

x64 is not part of this: the oldest 64 bit Windows is XP x64, and this fork's
x64 default is `0x0502`.

### Other switches and helpers for old systems

- `Z7_OLD_WIN_SDK` (`C/7zWindows.h`) - supplies declarations that old SDK
  headers lack. Set automatically for old MSVC.
- `OLD_COMPILER=1` (nmake) - for Visual C++ 6.
- `_UNICODE` and `g_IsNT` - when a program is built without `_UNICODE`, it
  checks at run time whether it is on NT and falls back to the ANSI API on
  Windows 9x. `CPP/Windows/NtCheck.h` holds the check.
- `Z7_NO_LONG_PATH`, `Z7_NO_LARGE_PAGES` - turn off the `\\?\` long path and
  large page support. The SFX stubs already build with both.
