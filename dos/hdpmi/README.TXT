FRAMELOG\HDPMI\HDPMI32I.EXE - HDPMI32i with FRAMELOG write watches (for FRAMELOG /WATCH)
=========================================================================================

What it is
  The HDPMI32i DOS extender host that the SBEMU pack (NUKED-SBEMU-MUXED) ships, plus one
  addition built in with "FLWATCH": FRAMELOG can set up to 4 CPU data-write watches (debug
  registers DR0-DR3) on video memory that stay armed for the game. The first watched write
  after a quiet gap is a frame. Everything else is the same code as the stock build.
  Version line: "HDPMI v3.20 (c) japheth 1993-2021 + FRAMELOG".

  Use it only for FRAMELOG /WATCH (games that copy a frame to the screen: no page flip, no
  VESA display-start call). For everything else the stock HDPMI32I.EXE does the same job.
  SBEMU and the SC-55 run on it (tested: Duke 3D music on 86Box, Heretic on QEMU).

Licence
  HDPMI.TXT (HX source, section 10): "HDPMI is part of the HX DOS extender runtime, which is
  freeware. It may be used for any purpose. Copyright Japheth 1993-2020."
  HXRT.TXT: "The HX runtime can be freely distributed with any application."
  The SBEMU pack already ships a changed HDPMI32I.EXE on the same terms. The port-trap API
  (INT 2Fh 168Ah "HDPMI" vendor functions 6-14) is crazii's (github.com/crazii/HX).

Source
  github.com/crazii/HX commit 43182b4
  + hdpmi32i-fixes.diff (NUKED-SBEMU-MUXED third_party/hdpmi32fix: the pack's own fixes)
  + flwatch.diff (this folder: new Src/HDPMI/FLWATCH.ASM and 6 hook lines in 5 files, all
    inside "ifdef FLWATCH").
  Without FLWATCH the same tree builds the pack's file byte for byte
  (md5 811651f12b98c21ce673f0f637e81a7a, 39238 bytes).

Build (Linux)
  JWasm (github.com/Baron-von-Riedesel/JWasm 0a1008d, GccUnix.mak) and Open Watcom wlink
  (open-watcom-v2 Current-build ow-snapshot.tar.xz):
    git clone https://github.com/crazii/HX && cd HX && git checkout 43182b4
    git apply hdpmi32i-fixes.diff && git apply flwatch.diff
    J=<jwasm> L=<ow>/binl64/wlink bash build.sh <HX> <outdir>          (FLWATCH)
    J=<jwasm> L=<ow>/binl64/wlink bash build.sh <HX> <outdir> stock    (stock)
  Assembler switches: -D?32BIT=1 -D?PMIOPL=0 -D?VIODIROUT=1 (the "i" variant), -DFLWATCH.

How it works (Src/HDPMI/FLWATCH.ASM)
  - API: INT 2Fh AX=168Ah "HDPMI" vendor entry, AX=0Fh, BL = 0 query ('FLW1'), 1 callback,
    2 gaps, 3 set watch, 4 clear, 5 statistics, 6 reset.
  - intr01 (#DB) checks DR6 B0-B3 against our slots first; any other #DB (single step,
    other breakpoints) takes HDPMI's unchanged path.
  - A hit is a trap after the write. Hits within the gap (default 4 ms) are only counted,
    unless the write position is back at the top (slot at or above the previous hit's) and
    1 ms has passed. The first hit of a frame calls FRAMELOG's port-trap entry on the
    ring-3 side, then the game resumes with all registers and flags restored.
  - Hits from ring 0, V86 mode or during the callback are only counted (skipped).
  - DR7: our slots' bits are kept when HDPMI restores a client's DR7 (CLIENTS.ASM).
