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

# 1 to use the assembly versions of the CRC, AES, SHA and LZMA code. Needs a
# MASM-syntax assembler: asmc by default, or set MY_ASM=<path to uasm>.
# Without it the C versions are used, which are slower and need nothing.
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

# The toolchain prefix. On Windows the compiler is plain "gcc"; anywhere else
# this is a cross build and the tools carry the target's name. Give a path as
# well if they are not on PATH:
#   make CROSS_COMPILE=/opt/mingw/i686/bin/i686-w64-mingw32-
ifeq ($(OS),Windows_NT)
  CROSS_COMPILE ?=
else
  CROSS_COMPILE ?= $(TRIPLE)-
endif

# Not CC and CXX: make gives those values of its own, which ?= would keep.
MINGW_CC  ?= $(CROSS_COMPILE)gcc
MINGW_CXX ?= $(CROSS_COMPILE)g++
MINGW_RC  ?= $(CROSS_COMPILE)windres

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

# $(call program,<target>,<directory>,<CPP or C>,<file it builds>,<file name in out>)
#
# The last two differ only for the SFX module, which upstream's makefile
# builds as an .exe.
define program
ALL_PROGRAMS += $(1)
.PHONY: $(1)
$(1):
	@mkdir -p $(OBJ)/$(1)
	$$(MAKE) -C $(2) $$(MK_$(3)) $$(SUB_VARS) O=$(OBJ)/$(1) all
	@cp -f $(OBJ)/$(1)/$(4) $(BIN)/$(5)
	@echo "Built $(BIN)/$(5)"
endef

ALL_PROGRAMS :=

# The command line program and the DLL with every format, which it loads.
$(eval $(call program,7z,CPP/7zip/UI/Console,CPP,7z.exe,7z.exe))
$(eval $(call program,7z.dll,CPP/7zip/Bundles/Format7zF,CPP,7z.dll,7z.dll))

# The file manager. Also loads 7z.dll.
$(eval $(call program,7zFM,CPP/7zip/UI/FileManager,CPP,7zFM.exe,7zFM.exe))

# Standalone command line programs: common formats, all formats, 7z only.
$(eval $(call program,7za,CPP/7zip/Bundles/Alone,CPP,7za.exe,7za.exe))
$(eval $(call program,7zz,CPP/7zip/Bundles/Alone2,CPP,7zz.exe,7zz.exe))
$(eval $(call program,7zr,CPP/7zip/Bundles/Alone7z,CPP,7zr.exe,7zr.exe))

# The console self-extractor module, and the LZMA file compressor.
$(eval $(call program,7zCon.sfx,CPP/7zip/Bundles/SFXCon,CPP,7zCon.exe,7zCon.sfx))
$(eval $(call program,lzma,CPP/7zip/Bundles/LzmaCon,CPP,lzma.exe,lzma.exe))

# Sample client of the DLL.
$(eval $(call program,7zcl,CPP/7zip/UI/Client7z,CPP,7zcl.exe,7zcl.exe))

# The programs written in C: a small 7z extractor and an LZMA compressor.
$(eval $(call program,7zdec,C/Util/7z,C,7zdec.exe,7zdec.exe))
$(eval $(call program,7lzma,C/Util/Lzma,C,7lzma.exe,7lzma.exe))

# 7z.exe is no use without 7z.dll beside it.
7z: 7z.dll
7zFM: 7z.dll

# Not here yet, because upstream has no makefile.gcc for them: 7zG.exe,
# 7-zip.dll (the shell extension), 7z.sfx, 7zS.sfx and the installer.
# 7zFM's makefile.gcc is this fork's own.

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
	@echo "  7za         7za.exe, standalone, common formats"
	@echo "  7zz         7zz.exe, standalone, all formats"
	@echo "  7zr         7zr.exe, standalone, 7z only"
	@echo "  7zCon.sfx   7zCon.sfx, console self-extractor module"
	@echo "  lzma        lzma.exe, LZMA file compressor"
	@echo "  7zcl        7zcl.exe, sample client of the DLL"
	@echo "  7zdec       7zdec.exe, small 7z extractor in C"
	@echo "  7lzma       7lzma.exe, LZMA file compressor in C"
	@echo "  clean       remove $(OUT)/"
	@echo
	@echo "Options (make NAME=value):"
	@echo "  ARCH=x86|x64       target, now: $(ARCH)"
	@echo "  CROSS_COMPILE=     toolchain prefix, now: $(CROSS_COMPILE)"
	@echo "  OUT=               output directory, now: $(OUT)"
	@echo "  DEBUG=1            debug build"
	@echo "  ASM=1              use the assembly code (needs asmc or uasm)"
	@echo "  EXTRA_FLAGS=       extra compiler flags"
	@echo
	@echo "Output: $(BIN)"
