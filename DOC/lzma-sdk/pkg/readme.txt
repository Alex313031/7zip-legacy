LZMA SDK 26.06
--------------

This is the LZMA SDK of 7-Zip Legacy, a build of 7-Zip for older versions of
Windows. It is not made by Igor Pavlov. Its source code and its bug tracker
are at:
https://github.com/Alex313031/7zip-legacy

The original LZMA SDK is at https://7-zip.org/sdk.html

It has what the original has, with these differences:

  - The source code in C, CPP and Asm is this fork's: the files of the
    original LZMA SDK, with the changes for Windows NT 4.0 and for building
    with MinGW. CS, Java and CPP/7zip/Bundles/LzmaSpec are the original's.
  - The programs in bin are built from that source with MinGW, and all of
    them use msvcrt.dll.
  - There is one package for each architecture, and bin has the programs for
    that one only:

      32-bit package (x86): Windows NT 4.0, 2000, XP and all later versions,
                            up to Windows 11.
      64-bit package (x64): Windows XP x64 Edition / Server 2003 x64 and all
                            later versions, up to Windows 11.

Files in bin:

7zr.exe      - standalone console version of 7-Zip for 7z, xz and lzma
               archives
lzma.exe     - LZMA file compressor
7zdec.exe    - small 7z extractor, written in C
7zSD.sfx     - SFX module for installers
7zS2.sfx     - small SFX module for installers, written in C
7zS2con.sfx  - the same, for the console
installer\   - example of an installer made with 7zSD.sfx

Documentation is in DOC. Begin with DOC/lzma-sdk.txt, which also has the
license. DOC/installer.txt tells how to use the SFX modules for installers.

The makefile.gcc files build with MinGW. For example, for 7zr.exe:

  cd CPP/7zip/Bundles/Alone7z
  make -f ../../cmpl_gcc_x86.mak IS_MINGW=1 USE_ASM=

The makefile files are for nmake and Microsoft's compiler, as DOC/lzma-sdk.txt
describes.
