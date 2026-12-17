#!/bin/sh
# mkzip.sh [SUFFIX] - build release/FRAMELOG-<FL_VER><SUFFIX>.zip (e.g. ./pack/mkzip.sh -test1)
#   FRAMELOG/ FRAMELOG.EXE FLIP.EXE FRAMELOG.TXT DUKECFG.EXE CARDS1-3.BAT (card test) WATCHTST.BAT FLWCTL.EXE (/WATCH test)   (game PC, DOS 8.3 names)
#   FRAMELOG/HDPMI/ HDPMI32I.EXE (+ FRAMELOG write watches, for /WATCH) README.TXT FLWATCH.DIF FIXES.DIF BUILD.SH
#   WIN98/    FRAMELOG.EXE FLHOOK.DLL FRAMEL98.TXT, TEST/ DDTEST DDDYN D3DTEST D3D8TEST D3D9TEST GLTEST G2TEST
#   HOST/     "FRAMELOG HOST.BAT" (the GUI) HOST.TXT app/ command-line/ (host PC; pack/mkhost.sh)
# and release/FRAMELOG-HOST-<FL_VER><SUFFIX>.zip = HOST/ alone, the download for the host PC.
# Rebuilds the DOS exes first (DJGPP i586-pc-msdosdjgpp-gcc must be on PATH) and the Win98 files (make -C win98:
# i686-w64-mingw32-gcc, msvcrt; the import check win98/tools/chkimp98.py must pass).
# Host files come from serial-bench: SB=<path> (default ../serial-bench next to this repo), taken from its
# committed HEAD when it is a git repo (SB_WORKTREE=1 = use the working tree instead).
# Only the files listed above go in: no ROMs, SBEMU or private files (HDPMI only as FRAMELOG\HDPMI, see its README.TXT).
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
SB=${SB:-$ROOT/../serial-bench}
SB=$(cd "$SB" && pwd)
VER=$(sed -n 's/^#define FL_VER *"\([^"]*\)".*/\1/p' "$ROOT/dos/flstate.h")
[ -n "$VER" ] || { echo "mkzip: FL_VER not found in dos/flstate.h" >&2; exit 1; }
NAME=FRAMELOG-$VER${1:-}
ZIP=$ROOT/release/$NAME.zip
HZIP=$ROOT/release/FRAMELOG-HOST-$VER${1:-}.zip

make -C "$ROOT/dos" output/framelog.exe output/flip.exe output/dukecfg.exe output/flwctl.exe
make -C "$ROOT/win98" check

TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/FRAMELOG/HDPMI" "$TMP/WIN98/TEST" "$ROOT/release"
cp "$ROOT/dos/output/framelog.exe" "$TMP/FRAMELOG/FRAMELOG.EXE"
cp "$ROOT/dos/output/flip.exe" "$TMP/FRAMELOG/FLIP.EXE"
cp "$ROOT/dos/output/dukecfg.exe" "$TMP/FRAMELOG/DUKECFG.EXE"
cp "$ROOT/dos/output/flwctl.exe" "$TMP/FRAMELOG/FLWCTL.EXE"
for b in CARDS1 CARDS2 CARDS3 WATCHTST; do cp "$ROOT/pack/$b.BAT" "$TMP/FRAMELOG/"; done
cp "$ROOT/pack/CARDS98.BAT" "$TMP/WIN98/"
cp "$ROOT/pack/FRAMELOG.TXT" "$TMP/FRAMELOG/FRAMELOG.TXT"
H=$ROOT/dos/hdpmi; cp "$H/HDPMI32I.EXE" "$H/README.TXT" "$TMP/FRAMELOG/HDPMI/"
cp "$H/flwatch.diff" "$TMP/FRAMELOG/HDPMI/FLWATCH.DIF"; cp "$H/hdpmi32i-fixes.diff" "$TMP/FRAMELOG/HDPMI/FIXES.DIF"; cp "$H/build.sh" "$TMP/FRAMELOG/HDPMI/BUILD.SH"
cp "$ROOT/win98/FRAMELOG.EXE" "$ROOT/win98/FLHOOK.DLL" "$TMP/WIN98/"
cp "$ROOT/pack/FRAMEL98.TXT" "$TMP/WIN98/FRAMEL98.TXT"
for t in DDTEST DDDYN D3DTEST D3D8TEST D3D9TEST GLTEST G2TEST; do cp "$ROOT/win98/test/$t.EXE" "$TMP/WIN98/TEST/"; done
sh "$ROOT/pack/mkhost.sh" "$TMP" "$HZIP"

rm -f "$ZIP"
(cd "$TMP" && TZ=UTC touch -t 202601010000 FRAMELOG/* FRAMELOG/HDPMI/* WIN98/* WIN98/TEST/* && zip -X -q -r "$ZIP" FRAMELOG HOST WIN98)
echo "built $ZIP"
