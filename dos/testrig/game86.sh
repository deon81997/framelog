#!/bin/bash
# game86.sh ZIP GAME [SECONDS] [nofl] - a real game's attract demo on 86Box P3B-F PII-450 + ES1371 with SBEMU + SC-55 and
# FRAMELOG; COM1 = socat pty pair (/tmp/vcom1 <-> /tmp/hcom1) -> serial-bench fllog.py -> /tmp/flgame/GAME.csv + stats.
# GAME: duke heretic rott (unpacked in G=/tmp/g, see dos/testrig/README.md). Screenshot at the end: /tmp/flgame/GAME.png.
set -u
H=$(cd "$(dirname "$0")" && pwd); W=/tmp/flgame; MUX=${MUXED:-/home/claude/deon81997/nuked-sbemu-muxed}/sc55-pack/testrig
SB=${SB:-/home/claude/serial-bench}; G=${G:-/tmp/g}; ZIP=$1; GAME=$2; SECS=${3:-90}; NOFL=${4:-}; FLOPT=${FLOPT:-}   # FLOPT=/3DA
mkdir -p $W
if [ ! -f $W/pm.img ] || [ -n "${REBUILD:-}" ]; then
  sh $MUX/menustat/mkimg.sh "$ZIP" $W >/dev/null || exit 2
  mcopy -o -i $W/pm.img@@32256 ::/NUKEDSB/FILES/HDPMI/HDPMI32I.EXE $W/hdpmi.stock
  mmd -i $W/pm.img@@32256 ::/G 2>/dev/null
  for g in duke heretic rott quake blood; do [ -d $G/$g ] && mcopy -o -s -i $W/pm.img@@32256 $G/$g ::/G/; done
fi
# HDPMI=path: this HDPMI32I.EXE replaces the pack's (SETUP copies it to C:\HDPMI); unset = the pack's own (stock)
mcopy -o -i $W/pm.img@@32256 "${HDPMI:-$W/hdpmi.stock}" ::/NUKEDSB/FILES/HDPMI/HDPMI32I.EXE 2>/dev/null || { [ -n "${HDPMI:-}" ] && exit 2; }
mcopy -o -i $W/pm.img@@32256 $H/../output/framelog.exe $H/../output/flip.exe $H/../output/flwctl.exe $H/GAME.BAT ::/ || exit 2
# C:\FRAMELOG = the release folder layout (WATCHTST.BAT)
mmd -i $W/pm.img@@32256 ::/FRAMELOG ::/FRAMELOG/HDPMI 2>/dev/null
mcopy -o -i $W/pm.img@@32256 $H/../output/framelog.exe $H/../output/flip.exe $H/../output/flwctl.exe $H/../output/dukecfg.exe $H/../../pack/WATCHTST.BAT $H/../../pack/CARDS1.BAT $H/../../pack/CARDS2.BAT $H/../../pack/CARDS3.BAT ::/FRAMELOG/
mcopy -o -i $W/pm.img@@32256 $H/../hdpmi/HDPMI32I.EXE ::/FRAMELOG/HDPMI/
# configs: SB 220/7/1/5 (SBEMU default A220 I7 D1 H5), General MIDI on the MPU-401 330h (SC-55)
printf '[Setup]\nSetupVersion = "1.3D"\n\n[Screen Setup]\nScreenMode = %s\nScreenWidth = %s\nScreenHeight = %s\n\n[Sound Setup]\nFXDevice = %s\nMusicDevice = %s\nFXVolume = 220\nMusicVolume = 200\nNumBits = 16\nMixRate = 22000\nNumChannels = 2\nNumVoices = 8\nSoundToggle = 1\nMusicToggle = 1\nVoiceToggle = 1\nAmbienceToggle = 1\nReverseStereo = 0\nBlasterAddress = 0x220\nBlasterInterrupt = 7\nBlasterDma8 = 1\nBlasterDma16 = 5\nBlasterType = 6\nBlasterEmu = 0x620\nMidiPort = 0x330\n\n[Comm Setup]\nUserPath = ""\nRTSName = "DUKE.RTS"\n' "${DUKEMODE:-2}" "${DUKEW:-320}" "${DUKEH:-200}" "${DUKEFX:-0}" "${DUKEMUS:-4}" | sed 's/$/\r/' > $W/DUKE3D.CFG
printf 'snd_musicdevice 6\nsnd_sfxdevice 3\nsnd_sbport 544\nsnd_sbirq 7\nsnd_sbdma 1\nsnd_mport 816\n' | sed 's/$/\r/' > $W/HERETIC.CFG
# ROTT 1.3 SOUND.ROT (text, rt_cfg.c ParseSoundFile): Version 13, FXMode 2 = Sound Blaster, MusicMode ${ROTTMUS:-8} (GM guess)
printf 'Version 13\nMusicMode %s\nFXMode 2\nMusicVolume 200\nFXVolume 220\nNumVoices 8\nNumChannels 2\nNumBits %s\nMidiAddress $330\nStereoReverse 0\nSBType 6\nSBPort $220\nSBIrq 7\nSBDma8 1\nSBDma16 5\nSBMidi $330\nSBEmu $620\n' "${ROTTMUS:-8}" "${ROTTBITS:-8}" | sed 's/$/\r/' > $W/SOUND.ROT
mcopy -o -i $W/pm.img@@32256 $W/SOUND.ROT ::/G/ROTT/
mcopy -o -i $W/pm.img@@32256 $W/DUKE3D.CFG ::/G/DUKE/; mcopy -o -i $W/pm.img@@32256 $W/HERETIC.CFG ::/G/HERETIC/
mkdir -p $W/vm; cp -r $MUX/vesawc/86box/* $W/vm/
printf '\n[Ports (COM & LPT)]\nserial1_enabled = 1\nserial1_device = pipe\n\n[Named Pipe (COM) #1]\npath = /tmp/vcom1\nmode = 0\n' >> $W/vm/86box.cfg
pkill -f "socat.*vcom1"; rm -f /tmp/vcom1 /tmp/hcom1
setsid socat pty,raw,echo=0,link=/tmp/vcom1 pty,raw,echo=0,link=/tmp/hcom1 < /dev/null > /dev/null 2>&1 & sleep 1
printf '@ECHO OFF\r\nCALL C:\\GAME.BAT %s %s %s\r\n' $GAME "${NOFL:-fl}" "$FLOPT" > $W/T.BAT
L=$GAME${NOFL:+-nofl}$(echo "$FLOPT" | tr -d '/' | tr A-Z a-z | sed 's/^./-&/')${TAG:+-$TAG}
# WAV=1: 86Box sound -> $W/$L.wav (OpenAL Soft wave writer; needs MUXED run.sh honouring ALSOFT_DRIVERS)
[ -n "${WAV:-}" ] && { printf '[general]\ndrivers = wave\n[wave]\nfile = %s\n' $W/$L.wav > $W/alsoft-$L.conf; export ALSOFT_DRIVERS=wave ALSOFT_CONF=$W/alsoft-$L.conf; }
if [ "${ENG:-86box}" = qemu ]; then   # ENG=qemu: QEMU pentium3 + AC97 (CPU data breakpoints work there, /WATCH), COM1 -> TCP
  port=$((21000 + RANDOM % 2000))
  $MUX/common/run.sh -t $((SECS + ${BOOT:-60})) -k -s $W/$L.png $W/pm.img $W/T.BAT -- -chardev socket,id=c1,host=127.0.0.1,port=$port,server=on,wait=off -serial chardev:c1 > $W/$L.result 2>&1 &
  rp=$!
  OUTA="-o $W/$L.csv"; [ -n "${SUITE:-}" ] && { rm -rf $W/$L; OUTA="--suite $SUITE -o $W/$L"; }   # SUITE=ini: host suite (card test)
  for i in $(seq 100); do sleep 0.3; python3 $SB/fllog.py socket://127.0.0.1:$port $OUTA --seconds $((SECS + ${BOOT:-60} - 5)) --label "qemu-$L" -q 2> $W/$L.fllog && break
    grep -q "Connection refused\|could not open" $W/$L.fllog || break; done
else
$MUX/common/run.sh -e 86box -c $W/vm/86box.cfg -t $((SECS + 90)) -k -s $W/$L.png $W/pm.img $W/T.BAT > $W/$L.result 2>&1 &
  rp=$!
  python3 $SB/fllog.py /tmp/hcom1 -o $W/$L.csv --seconds $((SECS + 55)) --label "86box-PII450-$L" -q 2> $W/$L.fllog
fi
wait $rp; pkill -f "socat.*vcom1"
d=$(sed -n 's/^work dir: //p' $W/$L.result); [ -n "$d" ] && { for f in FLST.TXT FLOUT.TXT SBOUT.TXT SC55/SBLOG.TXT MEM.TXT GOUT.TXT G/QUAKE/ID1/QCONSOLE.LOG FLRES/WATCH.TXT FLRES/W0.TXT FLRES/WLOAD.TXT FLRES/WHOST.TXT; do mcopy -o -i $d/disk.img@@32256 ::/$f $W/$L-$(basename $f) 2>/dev/null; done; rm -rf $d; }
[ -n "${SUITE:-}" ] && { ls $W/$L; for f in $W/$L/*.csv; do python3 $SB/flstats.py $f | tail -1; done; exit 0; }
python3 $SB/flstats.py $W/$L.csv --skip ${SKIP:-0} --png $W/$L-graph.png
grep "^#" $W/$L.csv | tr '\n' ' '; echo
