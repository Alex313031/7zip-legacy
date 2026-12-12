# Top level makefile for building 7-Zip with MinGW (GNU make only).
#
# 7-Zip has no build at the top of its tree: every program has a directory of
# its own with a makefile.gcc in it. This file runs those, one per program,
# and gathers the results in one place. It adds no build rules of its own, so
# what gets compiled, and with which flags, is still decided by upstream's
# files under CPP/7zip and C.
#
#   make                 build everything, for x86
#   make 7za             build one program
#   make ARCH=x64        build for x64
#   make dist            gather the files of a release in out/<arch>/dist/
#   make installer       build the installer, out/<arch>/7zip-legacy-*.exe
#   make zip             the same files as a zip, out/<arch>/7zip-legacy-*.zip
#   make extra           pack the extra package, out/<arch>/7zip-legacy-*-extra.zip
#   make sdk             pack the LZMA SDK, out/<arch>/7zip-legacy-*-lzma-sdk.zip
#   make release         all four of the above
#   make clean           remove everything this makefile built
#   make help            list the programs and the options
#
# Results are in out/<arch>/, object files in out/<arch>/obj/.
# Nothing is written inside the source directories.
#
# Named GNUmakefile so that GNU make picks it up and nmake, which upstream's
# "makefile" files are for, does not.

# ---------------------------------------------------------------------------
# Options
# ---------------------------------------------------------------------------

# x86 or x64.
ARCH ?= x86

# Where everything goes.
OUT ?= out

# 1 to build with debug information and without -DNDEBUG.
DEBUG ?=

# 1 to use the assembly versions of the CRC, AES, SHA, sort and (for x64)
# LZMA code. Needs a MASM-syntax assembler: Asmc or UASM, whichever is on
# PATH, or MY_ASM=<path>. For JWasm, MY_ASM=jwasm USE_JWASM=1, which leaves
# AES in C. Without ASM the C versions are used, which are slower and need
# nothing.
ASM ?=

# Extra compiler flags, for C and C++ both. For example:
#   make EXTRA_FLAGS=-DZ7_WIN32_WINNT_MIN=0x0500
EXTRA_FLAGS ?=

# Warnings that are errors upstream but must not stop the build here.
# array-bounds: GCC 16 reports one in Common/ProgressUtils.h, reached from
# Archive/HandlerCont.cpp, and 7z.dll and 7zz do not build with it as an error.
WARN_RELAX ?= -Wno-error=array-bounds

ifeq ($(ARCH),x86)
  TRIPLE := i686-w64-mingw32
else ifeq ($(ARCH),x64)
  TRIPLE := x86_64-w64-mingw32
else
  $(error ARCH must be x86 or x64, not "$(ARCH)")
endif

# The toolchain prefix. A cross build needs one, since the tools carry the
# target's name. On Windows it depends on who built the toolchain: MSYS2 and
# most others have plain "gcc" and "windres", some have only
# "i686-w64-mingw32-windres", and some have both. So each tool is looked for
# under its full name first, which also cannot be mistaken for a compiler for
# the other architecture, and under its plain name if that is not there.
# Give the prefix, with a path if the tools are not on PATH, to settle it:
#   make CROSS_COMPILE=/opt/mingw/i686/bin/i686-w64-mingw32-
#   make CROSS_COMPILE=            (plain names)
ifeq ($(origin CROSS_COMPILE),undefined)
  ifeq ($(OS),Windows_NT)
    tool = $(if $(shell command -v $(TRIPLE)-$(1) 2>/dev/null),$(TRIPLE)-$(1),$(1))
  else
    tool = $(TRIPLE)-$(1)
  endif
else
  tool = $(CROSS_COMPILE)$(1)
endif

# Not CC and CXX: make gives those values of its own, which ?= would keep.
ifeq ($(origin MINGW_CC),undefined)
  MINGW_CC := $(call tool,gcc)
endif
ifeq ($(origin MINGW_CXX),undefined)
  MINGW_CXX := $(call tool,g++)
endif
ifeq ($(origin MINGW_RC),undefined)
  MINGW_RC := $(call tool,windres)
endif

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

# Absolute, because each program is built from inside its own directory.
BIN := $(abspath $(OUT))/$(ARCH)
OBJ := $(BIN)/obj

# ---------------------------------------------------------------------------
# What is handed to upstream's makefiles
# ---------------------------------------------------------------------------

# IS_MINGW: build for Windows. Upstream sets it by itself only when make runs
#   on Windows, so a cross build has to say so.
# MY_MKDIR, RM: with IS_MINGW set upstream assumes cmd.exe ("mkdir", "del").
#   This makefile needs a POSIX shell in any case, so use its commands.
# CFLAGS_BASE2, CXXFLAGS_BASE2: empty hooks in upstream's flags.
SUB_VARS = \
  IS_MINGW=1 \
  CC="$(MINGW_CC)" \
  CXX="$(MINGW_CXX)" \
  RC="$(MINGW_RC)" \
  MY_MKDIR="mkdir -p" \
  RM="rm -f" \
  USE_ASM=$(ASM) \
  CFLAGS_BASE2="$(WARN_RELAX) $(EXTRA_FLAGS)" \
  CXXFLAGS_BASE2="$(WARN_RELAX) $(EXTRA_FLAGS)"

ifneq ($(DEBUG),)
  SUB_VARS += DEBUG_BUILD=1
endif

# Upstream's makefiles want "asmc" and nothing else unless told.
ifneq ($(ASM),)
  MY_ASM ?= $(firstword $(foreach t,asmc uasm,$(shell command -v $(t) 2>/dev/null)))
  ifeq ($(MY_ASM),)
    $(error ASM=1 needs a MASM-syntax assembler: asmc or uasm on PATH, or MY_ASM=<path>)
  endif
  SUB_VARS += MY_ASM="$(MY_ASM)"
endif

# The C++ programs have ready-made entry points: cmpl_gcc_x86.mak includes
# var_gcc_x86.mak (settings), warn_gcc.mak (warnings) and the local
# makefile.gcc. The C programs have the same three files and no entry point,
# so they are named one after another. Both paths are relative to the
# program's directory, which is always two levels below CPP/7zip or C.
MK_CPP := -f ../../cmpl_gcc_$(ARCH).mak
MK_C   := -f ../../var_gcc_$(ARCH).mak -f ../../warn_gcc.mak -f makefile.gcc

# ---------------------------------------------------------------------------
# The programs
# ---------------------------------------------------------------------------

# $(call program,<target>,<directory>,<CPP or C>,<file it builds>,<file name in out>,<variables>)
#
# The two file names differ only for the SFX modules, which the makefiles
# build as an .exe. <variables> is for a directory that builds two programs,
# and tells its makefile which one.
define program
ALL_PROGRAMS += $(1)
.PHONY: $(1)
$(1):
	@mkdir -p $(OBJ)/$(1)
	$$(MAKE) -C $(2) $$(MK_$(3)) $$(SUB_VARS) $(6) O=$(OBJ)/$(1) all
	@cp -f $(OBJ)/$(1)/$(4) $(BIN)/$(5)
	@echo "Built $(BIN)/$(5)"
endef

ALL_PROGRAMS :=

# The command line program and the DLL with every format, which it loads.
$(eval $(call program,7z,CPP/7zip/UI/Console,CPP,7z.exe,7z.exe))
$(eval $(call program,7z.dll,CPP/7zip/Bundles/Format7zF,CPP,7z.dll,7z.dll))

# The file manager, and the windows for compressing and extracting that it
# and the shell extension start. Both load 7z.dll.
$(eval $(call program,7zFM,CPP/7zip/UI/FileManager,CPP,7zFM.exe,7zFM.exe))
$(eval $(call program,7zG,CPP/7zip/UI/GUI,CPP,7zG.exe,7zG.exe))

# The shell extension: the 7-Zip menu in Explorer's context menu.
$(eval $(call program,7-zip.dll,CPP/7zip/UI/Explorer,CPP,7-zip.dll,7-zip.dll))

# Standalone command line programs: common formats, all formats, 7z only.
$(eval $(call program,7za,CPP/7zip/Bundles/Alone,CPP,7za.exe,7za.exe))
$(eval $(call program,7zz,CPP/7zip/Bundles/Alone2,CPP,7zz.exe,7zz.exe))
$(eval $(call program,7zr,CPP/7zip/Bundles/Alone7z,CPP,7zr.exe,7zr.exe))

# The self-extractor modules: with a window, for the console, and for
# installers. Then the LZMA file compressor.
$(eval $(call program,7z.sfx,CPP/7zip/Bundles/SFXWin,CPP,7z.exe,7z.sfx))
$(eval $(call program,7zCon.sfx,CPP/7zip/Bundles/SFXCon,CPP,7zCon.exe,7zCon.sfx))
$(eval $(call program,7zS.sfx,CPP/7zip/Bundles/SFXSetup,CPP,7zS.exe,7zS.sfx))
$(eval $(call program,lzma,CPP/7zip/Bundles/LzmaCon,CPP,lzma.exe,lzma.exe))

# The rest of the "extra" package, with 7za above: the DLLs for 7z archives
# only, to write and extract and to extract only, and the plugin for Far
# Manager. The plugin is 7-ZipFar64.dll in an x64 package, as upstream's is.
$(eval $(call program,7za.dll,CPP/7zip/Bundles/Format7z,CPP,7za.dll,7za.dll))
$(eval $(call program,7zxa.dll,CPP/7zip/Bundles/Format7zExtract,CPP,7zxa.dll,7zxa.dll))
$(eval $(call program,7-ZipFar.dll,CPP/7zip/UI/Far,CPP,7-ZipFar.dll,7-ZipFar.dll))

# What is in no package, and upstream's makefiles build all the same: the
# 7z-only DLLs once more without encryption, LZMA compression as a DLL, and
# the File Manager with every format linked in, which needs no 7z.dll.
$(eval $(call program,7zra.dll,CPP/7zip/Bundles/Format7zR,CPP,7zra.dll,7zra.dll))
$(eval $(call program,7zxr.dll,CPP/7zip/Bundles/Format7zExtractR,CPP,7zxr.dll,7zxr.dll))
$(eval $(call program,LZMA.dll,C/Util/LzmaLib,C,LZMA.dll,LZMA.dll))
$(eval $(call program,7zFM_standalone,CPP/7zip/Bundles/Fm,CPP,7zFM.exe,7zFM_standalone.exe))

# Sample client of the DLL.
$(eval $(call program,7zcl,CPP/7zip/UI/Client7z,CPP,7zcl.exe,7zcl.exe))

# The programs written in C: a small 7z extractor and an LZMA compressor.
$(eval $(call program,7zdec,C/Util/7z,C,7zdec.exe,7zdec.exe))
$(eval $(call program,7lzma,C/Util/Lzma,C,7lzma.exe,7lzma.exe))

# The small self-extractor modules for installers, in C, with a window and
# for the console. Part of the LZMA SDK package.
$(eval $(call program,7zS2.sfx,C/Util/SfxSetup,C,7zS2.exe,7zS2.sfx))
$(eval $(call program,7zS2con.sfx,C/Util/SfxSetup,C,7zS2con.exe,7zS2con.sfx,SFX_CON=1))

# The installer and the uninstaller, also in C. 7zipInstall.exe by itself has
# nothing to install; "make installer" appends the files to it.
$(eval $(call program,7zipInstall,C/Util/7zipInstall,C,7zipInstall.exe,7zipInstall.exe))
$(eval $(call program,7zipUninstall,C/Util/7zipUninstall,C,7zipUninstall.exe,7zipUninstall.exe))

# 7z.exe is no use without 7z.dll beside it.
7z: 7z.dll
7zFM: 7z.dll
7zG: 7z.dll

# Upstream has no makefile.gcc for 7zFM, 7zG, the shell extension, 7z.sfx,
# 7zS.sfx, 7zS2.sfx and 7zS2con.sfx, the installer, the uninstaller, the Far
# plugin, 7za.dll, 7zxa.dll, 7zra.dll, 7zxr.dll, LZMA.dll and the standalone
# File Manager. Those fifteen makefiles are this fork's own.

# ---------------------------------------------------------------------------
# A release: the files 7-Zip installs, and the installer
# ---------------------------------------------------------------------------

# "26.06", from the header the programs take their version from.
VERSION := $(shell awk '/define MY_VERSION_NUMBERS/ { gsub(/"/, "", $$3); print $$3 }' C/7zVersion.h)

DIST := $(BIN)/dist
INSTALLER := $(BIN)/7zip-legacy-$(VERSION)-$(ARCH).exe

# What a release is made of, the same set DOC/dist/descript.ion names:
# these programs, the uninstaller, and DOC/dist (help, license, readme,
# history and the translations).
RELEASE_PROGRAMS := 7z 7z.dll 7zFM 7zG 7-zip.dll 7z.sfx 7zCon.sfx \
                    7zipInstall 7zipUninstall
RELEASE_FILES := 7z.exe 7z.dll 7zFM.exe 7zG.exe 7-zip.dll 7z.sfx 7zCon.sfx

# A 64 bit release also has 7-zip32.dll, the shell extension for 32 bit
# programs, which is the x86 build of 7-zip.dll. That needs the x86 compiler
# as well: found by its full name on PATH, or under X86_CROSS_COMPILE, the
# x86 counterpart of CROSS_COMPILE. NO_SHELL32=1 leaves the DLL out.
X86_CROSS_COMPILE ?=
NO_SHELL32 ?=

# The archiver that packs the files for the installer. Any 7-Zip on the
# machine doing the build: 7zz, 7z, 7za or 7zr.
SEVENZIP ?= $(firstword $(foreach t,7zz 7z 7za 7zr,$(shell command -v $(t) 2>/dev/null)))

# zip if there is one, and a 7-Zip that can write zip files if not (7zr
# cannot). The packages besides the installer are zip files and not 7z, so
# that getting 7-Zip does not take a 7-Zip.
ZIP ?= $(shell command -v zip 2>/dev/null)

# $(call pack,<directory>,<zip file>): the contents of the directory, zipped.
ifneq ($(ZIP),)
  pack = rm -f $(2) && cd $(1) && "$(ZIP)" -q -r -9 -X $(2) .
else
  pack = test -n "$(SEVENZIP)" || { echo "this needs zip, or a 7-Zip that writes zip files (7zz, 7z or 7za), on PATH"; exit 1; }; \
         rm -f $(2) && cd $(1) && "$(SEVENZIP)" a -tzip -mx=9 -bso0 -bsp0 $(2) .
endif

# The files of a release once more, for who does not want an installer.
DIST_ZIP := $(BIN)/7zip-legacy-$(VERSION)-$(ARCH).zip

.PHONY: dist installer zip

dist: $(RELEASE_PROGRAMS)
	rm -rf $(DIST)
	mkdir -p $(DIST)
	cd $(BIN) && cp -f $(RELEASE_FILES) $(DIST)/
	cp -f $(BIN)/7zipUninstall.exe $(DIST)/Uninstall.exe
	cp -Rf DOC/dist/. $(DIST)/
ifeq ($(ARCH),x64)
ifeq ($(NO_SHELL32),)
	@# Not through MAKEFLAGS, which would hand the x64 compiler to the x86 build.
	env -u MAKEFLAGS -u MAKEOVERRIDES $(MAKE) ARCH=x86 OUT=$(OUT) \
	  $(if $(X86_CROSS_COMPILE),CROSS_COMPILE=$(X86_CROSS_COMPILE)) \
	  DEBUG=$(DEBUG) ASM=$(ASM) $(if $(MY_ASM),MY_ASM="$(MY_ASM)") \
	  EXTRA_FLAGS="$(EXTRA_FLAGS)" 7-zip.dll
	cp -f $(abspath $(OUT))/x86/7-zip.dll $(DIST)/7-zip32.dll
endif
endif
	@echo "Release files are in $(DIST)"

# 7zipInstall.exe looks for a 7z archive after its own last byte and installs
# what is in it. Its decoder is a small one (see the defines in
# C/Util/7zipInstall): LZMA, and BCJ2 for programs. No LZMA2, which is what an
# archiver uses unless told otherwise, and not the plain BCJ filter either. So
# the archive is LZMA with no filter, which every 7-Zip can make. BCJ2 would
# save a little, and its options differ between versions of the archiver.
installer: dist
	@test -n "$(SEVENZIP)" || { echo "make installer needs a 7-Zip to pack the files: 7zz, 7z, 7za or 7zr on PATH, or SEVENZIP=<path>"; exit 1; }
	rm -f $(OBJ)/installer.7z
	cd $(DIST) && "$(SEVENZIP)" a -t7z -mx=9 -m0=LZMA:d=25 -mf=off -ms=on -mmt=1 -bso0 -bsp0 $(OBJ)/installer.7z .
	cat $(BIN)/7zipInstall.exe $(OBJ)/installer.7z > $(INSTALLER)
	@echo "Built $(INSTALLER)"

zip: dist
	$(call pack,$(DIST),$(DIST_ZIP))
	@echo "Built $(DIST_ZIP)"

# ---------------------------------------------------------------------------
# The extra package: what is not installed, for other programs to use
# ---------------------------------------------------------------------------

# The counterpart of upstream's 7z<version>-extra.7z, for one architecture:
# 7za.exe, 7za.dll, 7zxa.dll, the Far Manager plugin in Far/, and the help,
# license and history of a release. DOC/extra has the files that are only in
# this package: its readme, and what goes beside the plugin. Upstream's has
# x64/ and arm64/ directories in one archive; here each architecture has an
# archive of its own, as it has an installer of its own.
EXTRA := $(BIN)/extra
EXTRA_ZIP := $(BIN)/7zip-legacy-$(VERSION)-$(ARCH)-extra.zip

EXTRA_PROGRAMS := 7za 7za.dll 7zxa.dll 7-ZipFar.dll
ifeq ($(ARCH),x64)
  EXTRA_FAR_DLL := 7-ZipFar64.dll
else
  EXTRA_FAR_DLL := 7-ZipFar.dll
endif

.PHONY: extra

extra: $(EXTRA_PROGRAMS)
	rm -rf $(EXTRA)
	mkdir -p $(EXTRA)
	cp -Rf DOC/extra/. $(EXTRA)/
	cd $(BIN) && cp -f 7za.exe 7za.dll 7zxa.dll $(EXTRA)/
	cp -f $(BIN)/7-ZipFar.dll $(EXTRA)/Far/$(EXTRA_FAR_DLL)
	cd DOC/dist && cp -f 7-zip.chm History.txt License.txt $(EXTRA)/
	$(call pack,$(EXTRA),$(EXTRA_ZIP))
	@echo "Built $(EXTRA_ZIP)"

# ---------------------------------------------------------------------------
# The LZMA SDK: the part of the source that is in the public domain
# ---------------------------------------------------------------------------

# The counterpart of upstream's lzma<version>.7z, for one architecture.
#
#   C, CPP, Asm   the files DOC/lzma-sdk/files.txt names, from this tree. That
#                 is the list of upstream's SDK, with this fork's makefile.gcc
#                 files for the directories that are whole in it, and the two
#                 StdAfx.h that GCC needs for them and upstream's SDK lacks.
#                 A file this fork adds to one of those programs has to be
#                 added to the list too.
#   DOC, CS, Java, bin/installer, CPP/7zip/Bundles/LzmaSpec, readme.txt
#                 DOC/lzma-sdk/pkg, laid over the above. Those are in upstream's
#                 SDK and not in its 7-Zip source, so they are kept here as
#                 they came, except readme.txt, which is this fork's.
#   bin           the programs. 7zSD.sfx is 7zS.sfx: upstream's 7zS.sfx has the
#                 C runtime linked in and its 7zSD.sfx uses msvcrt.dll, as
#                 every program of a MinGW build does.
SDK := $(BIN)/lzma-sdk
SDK_ZIP := $(BIN)/7zip-legacy-$(VERSION)-$(ARCH)-lzma-sdk.zip

SDK_PROGRAMS := 7zr lzma 7zdec 7zS.sfx 7zS2.sfx 7zS2con.sfx

.PHONY: sdk

sdk: $(SDK_PROGRAMS)
	rm -rf $(SDK)
	mkdir -p $(SDK)/bin
	tar -cf - -T DOC/lzma-sdk/files.txt | tar -xf - -C $(SDK)
	cp -Rf DOC/lzma-sdk/pkg/. $(SDK)/
	cd $(BIN) && cp -f 7zr.exe lzma.exe 7zdec.exe 7zS2.sfx 7zS2con.sfx $(SDK)/bin/
	cp -f $(BIN)/7zS.sfx $(SDK)/bin/7zSD.sfx
	$(call pack,$(SDK),$(SDK_ZIP))
	@echo "Built $(SDK_ZIP)"

# Everything there is to download for one architecture.
.PHONY: release
release: installer zip extra sdk

# ---------------------------------------------------------------------------
# Targets
# ---------------------------------------------------------------------------

.DEFAULT_GOAL := all
.PHONY: all clean help

all: $(ALL_PROGRAMS)

# The whole output directory, every architecture.
clean:
	rm -rf $(abspath $(OUT))

help:
	@echo "Targets:"
	@echo "  all         every program below (the default)"
	@echo "  7z          7z.exe, the command line program, and 7z.dll"
	@echo "  7z.dll      7z.dll, all formats and codecs"
	@echo "  7zFM        7zFM.exe, the file manager, and 7z.dll"
	@echo "  7zG         7zG.exe, the compress and extract windows, and 7z.dll"
	@echo "  7-zip.dll   7-zip.dll, the shell extension"
	@echo "  7za         7za.exe, standalone, common formats"
	@echo "  7zz         7zz.exe, standalone, all formats"
	@echo "  7zr         7zr.exe, standalone, 7z only"
	@echo "  7z.sfx      7z.sfx, self-extractor module with a window"
	@echo "  7zCon.sfx   7zCon.sfx, console self-extractor module"
	@echo "  7zS.sfx     7zS.sfx, self-extractor module for installers"
	@echo "  lzma        lzma.exe, LZMA file compressor"
	@echo "  7za.dll     7za.dll, DLL for 7z archives only"
	@echo "  7zxa.dll    7zxa.dll, DLL for 7z archives only, extraction only"
	@echo "  7-ZipFar.dll  7-ZipFar.dll, plugin for Far Manager"
	@echo "  7zra.dll    7zra.dll, like 7za.dll, no encryption"
	@echo "  7zxr.dll    7zxr.dll, like 7zxa.dll, no encryption"
	@echo "  LZMA.dll    LZMA.dll, LZMA compression as a DLL"
	@echo "  7zFM_standalone"
	@echo "              7zFM_standalone.exe, the file manager with every format in it"
	@echo "  7zcl        7zcl.exe, sample client of the DLL"
	@echo "  7zdec       7zdec.exe, small 7z extractor in C"
	@echo "  7lzma       7lzma.exe, LZMA file compressor in C"
	@echo "  7zS2.sfx, 7zS2con.sfx"
	@echo "              small self-extractor modules for installers, in C"
	@echo "  7zipInstall, 7zipUninstall"
	@echo "              the installer without its files, and the uninstaller"
	@echo "  dist        the files of a release, in $(DIST)"
	@echo "  installer   the installer, $(INSTALLER)"
	@echo "  zip         the files of a release, zipped, $(DIST_ZIP)"
	@echo "  extra       the extra package, $(EXTRA_ZIP)"
	@echo "  sdk         the LZMA SDK, $(SDK_ZIP)"
	@echo "  release     installer, zip, extra and sdk"
	@echo "  clean       remove $(OUT)/"
	@echo
	@echo "Options (make NAME=value):"
	@echo "  ARCH=x86|x64       target, now: $(ARCH)"
	@echo "  CROSS_COMPILE=     toolchain prefix; the tools are now:"
	@echo "                       $(MINGW_CC), $(MINGW_CXX), $(MINGW_RC)"
	@echo "  OUT=               output directory, now: $(OUT)"
	@echo "  DEBUG=1            debug build"
	@echo "  ASM=1              use the assembly code (needs asmc or uasm)"
	@echo "  MY_ASM=            the assembler for ASM=1, now: $(MY_ASM)"
	@echo "  EXTRA_FLAGS=       extra compiler flags"
	@echo "  SEVENZIP=          archiver for 'installer', now: $(SEVENZIP)"
	@echo "  ZIP=               zip for 'zip', 'extra' and 'sdk', now: $(ZIP)"
	@echo "  X86_CROSS_COMPILE= x86 toolchain prefix, for 7-zip32.dll in an x64 'dist'"
	@echo "  NO_SHELL32=1       leave 7-zip32.dll out of an x64 'dist'"
	@echo
	@echo "Output: $(BIN)"
