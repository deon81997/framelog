#!/bin/sh
# mkhost.sh DIR [ZIP] - the host-PC folder (DIR/HOST) and, with ZIP, the stand-alone host pack zip (HOST/ only):
#   HOST/  "FRAMELOG HOST.BAT" (double-click: the GUI, app/flgui.py)  HOST.TXT
#          app/           flgui.py fllog.py flstats.py flproto.py flmeta.py flreport.py flcap.py README.md
#                         90s/ star.gif bar.gif vee.gif (flreport's page art)  suites/example.ini
#          command-line/  FLLOG.BAT CARDS.BAT LINKTEST.BAT REPORT.BAT LOG.BAT (the old prompts; run from HOST/)
#          results/ captures/ (empty; the GUI fills them)
# Python files come from serial-bench: SB=<path> (default ../serial-bench), its committed HEAD when it is a git repo
# (SB_WORKTREE=1 = the working tree). Called by mkzip.sh; runs alone too (no compilers needed).
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
SB=${SB:-$ROOT/../serial-bench}
SB=$(cd "$SB" && pwd)
H=$1/HOST
mkdir -p "$H/app/90s" "$H/app/suites" "$H/command-line" "$H/results" "$H/captures"
cp "$ROOT/pack/FRAMELOG HOST.BAT" "$ROOT/pack/HOST.TXT" "$H/"
for f in FLLOG.BAT CARDS.BAT LINKTEST.BAT REPORT.BAT LOG.BAT; do cp "$ROOT/pack/$f" "$H/command-line/$f"; done
for f in flgui.py fllog.py flstats.py flproto.py flmeta.py flreport.py flcap.py README.md suites/example.ini \
         docs/90s/star.gif docs/90s/bar.gif docs/90s/vee.gif; do
    d=$H/app/${f#docs/}
    if [ "${SB_WORKTREE:-0}" != 1 ] && git -C "$SB" rev-parse --git-dir >/dev/null 2>&1; then
        git -C "$SB" show "HEAD:$f" > "$d"
    else
        cp "$SB/$f" "$d"
    fi
done
printf 'Your CSVs land here (FRAMELOG Host, Log a run / Card test / Batch).\r\n' > "$H/results/README.TXT"
printf 'Put Datapath / VGA capture videos here for the Capture tab.\r\n' > "$H/captures/README.TXT"
find "$H" -exec env TZ=UTC touch -t 202601010000 {} +
if [ -n "${2:-}" ]; then
    Z=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
    rm -f "$Z"
    (cd "$1" && zip -X -q -r "$Z" HOST)
    echo "built $Z"
fi
