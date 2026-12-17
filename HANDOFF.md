# HANDOFF — FRAMELOG

## 2026-12-17 NEXT: release test15 (/WATCH + no-keys tests) - push it

Everything is on branch claude/sleepy-goodall-swbuiv (framelog 6+ commits, serial-bench dd7f3b1); main still = test14.
The release workflow (.github/workflows/release.yml) publishes any new release/FRAMELOG-<ver>.zip pushed to main as tag
v<ver>, with FRAMELOG-HOST-<ver>.zip next to it; its notes = the README line containing ": test15.**".
Steps (needs push to main in both repos; this session's harness only allowed the branch):
 1. serial-bench: merge claude/sleepy-goodall-swbuiv into main (fllog suite key `prefix`, flgui card test as one suite
    per DOS part). `python3 -m pytest -q tests`: 83 pass, the 2 test_flcap Cli failures are old (no cv2 here). Push main.
 2. framelog: `git pull --rebase`, merge claude/sleepy-goodall-swbuiv into main.
 3. Build: DJGPP on PATH (`make -C dos`), mingw for `make -C win98 check` (lessons: apt g++-mingw-w64-i686-win32),
    serial-bench next to framelog on main (SB=../serial-bench, committed HEAD is used): `./pack/mkzip.sh -test15`.
    Check the zip: FRAMELOG/ has FRAMELOG.EXE FLIP.EXE DUKECFG.EXE FLWCTL.EXE WATCHTST.BAT CARDS1-3.BAT FRAMELOG.TXT and
    FRAMELOG/HDPMI/ HDPMI32I.EXE (md5 1c867594...) README.TXT FLWATCH.DIF FIXES.DIF BUILD.SH; HOST/command-line/CARDS.BAT
    is the suite version; HOST/app/fllog.py has `prefix`. WIN98/ unchanged from test14.
 4. Quick check before pushing (QEMU, ~15 min): dos/testrig `ENG=qemu HDPMI=dos/hdpmi/HDPMI32I.EXE game86.sh ZIP watchtst
    90 nofl` -> WATCH.TXT PASS/PASS; `ENG=qemu DUKEFX=13 DUKEMUS=13 SUITE=<cards1.ini with prefix> game86.sh ZIP cards1 330
    nofl` -> rig-flip/flipb/duke-320x200 CSVs (Duke 640x480 logs nothing on QEMU's VBE: expected).
 5. README: new top news line `**12/17/2026: test15.** **/WATCH + no keys.** ...` (NEW gif, keep the art, see LESSONS
    wiki/README rules): copy-to-screen games (Heretic, Quake mode 0, Duke ScreenMode 2) with FRAMELOG /WATCH and
    FRAMELOG\HDPMI\HDPMI32I.EXE; WATCHTST one-command check; card test with no keys (Duke quits by itself). Both
    download links test14 -> test15 (lines ~40 and ~176), counter.gif +1 if it is kept in step. Wiki Changelog:
    "test15 (not released yet, branch build)" -> "test15 (December 17, 2026)".
 6. `git add release/FRAMELOG-0.1-test15.zip release/FRAMELOG-HOST-0.1-test15.zip README.md docs/wiki`, commit, push main.
    Check Actions: "release" made v0.1-test15 with both zips, "Website" synced the wiki + guide.
 7. Afterwards: PLAYBOOK row (priavte) -> released test15; delete branch claude/sleepy-goodall-swbuiv in framelog,
    serial-bench, priavte once merged (or note it as a leftover if the delete is refused).
User tests after release (D810, P5PE-VM): plain MS-DOS, `CD \FRAMELOG`, `WATCHTST` -> send C:\FLRES\WATCH.TXT; card test:
FRAMELOG HOST Card test part 1, then CARDS1 (no keys) -> results\<pc>\ + C:\FLRES. Known: Duke steps quit only while
Duke shows frames (if not, press Esc, Q, Y); reboots between CARDS1/2/3 stay.

## 2026-12-17 No keys: WATCHTST + card test fully automatic (branch claude/sleepy-goodall-swbuiv)

User: every manual command automatic where possible.
- pack/WATCHTST.BAT: loads FRAMELOG\HDPMI\HDPMI32I.EXE + FRAMELOG /WATCH /AUTO, FLIP 20 70 + FLIP 20 35 10 C, FLWCTL CHECK
  PASS/FAIL (flips -2..+2+1%, /WATCH +-2), C:\FLRES\WATCH.TXT. QEMU PASS/PASS; stock host first -> clear stop (FLWCTL exit 2).
- FRAMELOG /NEXT[:name] /END /WAIT[:s] /QUIT:s (second FRAMELOG run writes FLSTATE cmd/step/quit_*, then IN 3D4h with
  EAX='FC'<<16 x100 = the resident's pump runs now: old-run frames out, E, H M(game=name) B at the request time).
  /QUIT types Esc,Q,Y via 8042 D2h from the trap (needs the game's flips/traps: a step with no frames still needs keys).
- CARDS1/2/3: PAUSE -> FRAMELOG /NEXT:<step>, /WAIT after load, /QUIT:60 before DUKE3D, /END at the end. Host: CARDS.BAT
  and FRAMELOG HOST card test = one fllog --suite per part (gap 0, idle 120, new suite key prefix=<pc>: files
  <pc>-<game from the game PC>.csv, same names as before). serial-bench tests/test_suite prefix test.
- QEMU rig (cards1 + SUITE): rig-flip 1280, rig-flipb 1274, rig-duke-320x200 1418 frames / 60.5 s (quit by itself), all
  stop=marker, game= names right; Duke 640x480 on QEMU's VBE logs nothing (no flip/VESA call) so /QUIT never fired there.
- Still manual: reboots between CARDS1/2/3 (/3DA and /BANK are load options; runtime switching = trap install from
  the resident + vesastub flag, not done); Win98 CARDS98's final pause (just keeps the window).

## 2026-12-16 /WATCH done on branch claude/sleepy-goodall-swbuiv (not merged; QEMU-tested, hardware next)

Copy-to-screen games (no flip, no VESA call, no retrace wait) log with `FRAMELOG /WATCH` + FRAMELOG's HDPMI32I.EXE.
- Step 0: HDPMI licence = freeware, "may be used for any purpose" (HDPMI.TXT 10; HXRT.TXT: freely distributable).
  SBEMU's HDPMI32I = crazii/HX 43182b4 + MUXED third_party/hdpmi32fix diff; `dos/hdpmi/build.sh HX OUT stock`
  (JWasm 0a1008d + OW wlink) rebuilds it byte-identical (md5 811651f1..., 39238 B). Stock on 86Box PII-450: FLIP M
  734/0 lost, Duke SM0 1564/0 lost, SBEMU SC-55 mk1 boots + Duke music.
- Step 1: `dos/hdpmi/flwatch.diff` = new Src/HDPMI/FLWATCH.ASM + 6 hook lines (ifdef FLWATCH): vendor AX=0Fh (BL 0 query
  'FLW1', 1 callback, 2 gaps, 3 set, 4 clear, 5 stats, 6 reset); intr01 -> our DR6 B bits first, else HDPMI's path;
  DR7 our bits kept in restoreclientstate. Frame rule (ring 0): new frame if >= gap (4 ms) since the last hit, or
  the hit is at a slot <= the previous one (top-down copy restarted) and >= 1 ms. Callback = FRAMELOG's port-trap
  entry, EAX='FW'<<16, on the game's ring-3 stack, game context restored via a PMBREAK (_FLW_BACK_). Built:
  HDPMI32I.EXE md5 1c867594... ("+ FRAMELOG"); diff re-applies on a fresh clone to the same md5.
- Step 2: framelog.c /WATCH[:ms]: query host (else "/WATCH needs FRAMELOG's HDPMI32I.EXE"), 4 dword write watches at
  0, 1/4, 1/2, 3/4 of the screen (13h, mode X /4, planar, VESA LFB via 0800h or A0000 window), re-armed on mode set +
  CRTC start change; flips win (no watch frame within 250 ms of a flip); /STATUS counters. FLIP C (13h memcpy).
  tools/flwctl.c (FLWCTL OFF/STAT, cost A/B).
- Step 3 (QEMU pentium3 + SBEMU AC97, ENG=qemu): Heretic -timedemo demo1 2769 frames / 2760 tics (first rule only
  4 ms gap: 1907 -> slot rule added); Quake 1.06 +vid_mode 0 +timedemo demo1 973 frames 22.5 s 43.2 fps vs Quake 969 /
  22.6 s / 42.9; Duke SM2 3296 frames 29 fps 0 lost (DUKEFX/DUKEMUS=13: Duke's SB init fails on QEMU); FLIP C 160=160
  and 3x638 = 1915 logged; hits 4/frame, skipped 0 with SBEMU loaded. Blood shareware 1.11 (archive.org blood.exe
  emulated.zip) hangs after "Using Setup file" on QEMU with stock host and no FRAMELOG too -> hardware only.
- Cost: FLIP C 20 s x3 alternating watched / FLWCTL OFF in one QEMU boot: 451.7/483.1/535.6 M vs 524.7/536.4/463.8 M
  spare loops (QEMU noise +-8%; #DB is costly in TCG). Real HW estimate: 4 #DB (~1-2 us) + 1 callback (~ a CRTC trap,
  ~20 us) per frame = ~0.1% at 35 fps. Off by default.
- Regression 86Box PII-450 Voodoo3 + SBEMU/SC-55, patched host without /WATCH vs stock (counts depend on when fllog
  connects; all 0 lost, end_frames = logged): FLIP M 64.04/63.96 fps, FLIP B 63.70/63.72, flipmix 61.07/61.53,
  FLIP V /3DA 522/522 frames 13.08/13.09 fps, FLIP V no option 0/0, Duke SM0 48.33 vs 48.00/44.86 fps. SC-55 music WAV
  (Duke, 150-240 s, dropouts >= 5 ms): stock 406/377/497, patched 474/515 = 86Box at 44% speed noise, same order.
  Glide not re-run (FLWATCH touches only #DB/DR7, Glide path unchanged). 86Box DEBUGREGS486 build (/tmp/86dr) runs at
  10%: FLIP C logged 32.7 fps (target 35) before the timeout = watches work there, too slow for games.
- Ship: pack/mkzip.sh puts FRAMELOG\HDPMI\ HDPMI32I.EXE README.TXT FLWATCH.DIF FIXES.DIF BUILD.SH in the zip;
  FRAMELOG.TXT /WATCH section, wiki DOS-FRAMELOG/Game-Coverage/Known-Issues/Changelog (test15 "not released yet").
  No zip/tag built: merge to main + release = user (session can only push this branch).
Rig: game86.sh ENG=qemu (TCP serial), HDPMI=, TAG=, WAV=1 (needs MUXED common/run.sh `ALSOFT_DRIVERS=${ALSOFT_DRIVERS:-null}`
- local edit in the read-only clone, not pushed: add it to MUXED), B86=, DUKEFX/DUKEMUS; GAME.BAT heretict, quake
(-condebug, QCONSOLE.LOG copied out), blood, flipc, flipcab. Don't edit game86.sh while a run uses it (bash reads it
live). priavte testrig/framelog/wavgaps.py = WAV dropouts.
Test downloads (/tmp/dl): crazii/HX git 43182b4, HXRT217.zip (sourceforge, licence text), JWasm git 0a1008d, OW
ow-snapshot, 86Box source (cmake -DDEBUGREGS486=ON), quake106.zip (archive.org Quake_802, md5 8cee4d03),
blood.exe emulated.zip (archive.org blood.exe, installed shareware 1.11) + blood.zip (installer).
Open: hardware FLIP checks (D810, P5PE-VM: list below); user 12/16: no game runs needed on hardware (Heretic, Quake,
Duke SM2, Blood stay QEMU-only / Blood untested); VBE 1.2 banked copy games with /WATCH.
Hardware steps (both PCs): boot plain MS-DOS (no SC55/HDPMI), CD \FRAMELOG, WATCHTST (12/17, fully automatic, ~1 min:
loads FRAMELOG\HDPMI\HDPMI32I.EXE + FRAMELOG /WATCH /AUTO, FLIP 20 70 + FLIP 20 35 10 C, FLWCTL CHECK prints PASS/FAIL
per test: flips = FLIP's count -2..+2+1% (FLIP exit / BIOS start writes), /WATCH = exact +-2); send C:\FLRES\WATCH.TXT.
QEMU: patched host PASS/PASS (1274 -> 1282, 638 = 638); stock host loaded first -> stops with "already loaded" (FLWCTL
exit 2; FIND did not work in the rig's DOS). Rig: game86.sh watchtst nofl (C:\FRAMELOG = release layout).

## 2026-12-16 NEXT: FRAPS vs FRAMELOG overhead (not started)

Goal: show whether FRAMELOG costs the game less CPU than FRAPS. FRAPS 1.9D installer (user's): priavte branch store-fraps
(store/fraps19d.exe, NSIS: try /S). Rig = priavte testrig/framelog/w98cards.sh pattern (v3/run.sh G.BAT on the store-w98qi-86box-v3
VM, gfxcard Voodoo3, P3B-F PII-450); 86Box = store-86rig (apt Qt5 libs first, LESSONS); Quake II 3.14 demo = store-win98games.
Measure Quake II's own timedemo fps (q2demo1, software + OpenGL/3dfx ICD) in 4 setups: nothing / FRAMELOG (/COM:1 /Q, host
fllog logging) / FRAPS overlay on / FRAPS overlay off (+ FRAPS benchmark logging if 1.9D has it). >= 3 runs each, alternate
the order, one 86Box at a time (no other timing runs). First check FRAPS 1.9D starts on Win98 SE and hooks Q2 (screenshot the
fps counter); if it does not hook D3D/OpenGL on 98, say so and stop. Result table -> serial-bench docs/FRAPS.md + README/wiki line.
Ask the user for the same table on the D810 / P5PE-VM (steps in the report).

## 2026-12-16 test14: FRAMELOG Host (host GUI, no command line)

Done: serial-bench 74c2a3d flgui.py = FRAMELOG Host: stdlib ThreadingHTTPServer on 127.0.0.1:47110 (busy -> reuses a
running instance via /api/ping, else a free port), opens the browser; tabs Log a run (port auto-pick: USB-serial
first, live fps/avg/last/slowest/lost + 30 s frame-time canvas, Stop / auto-stop N s after the last frame), Link test
(raw 9600), Card test (= CARDS.BAT steps/names, idle 15 per step, Skip step; part 4 = the 6-run suite), Batch (suite
INI textarea -> suites/last.ini), Results (stats table, compare overlay + sorted frame times, move to deleted/, build +
open the Shootout report), Capture (flcap on captures/*.avi; needs cv2), Help (No-bytes checklist). One job at a time.
POST needs header X-FL + Host 127.0.0.1/localhost; /files/ serves only under HOST/. settings.json remembers port, PC,
baud, metadata. Installs pyserial itself (pip, then --user); auto-quits after 20 min without a page and no job.
fllog.py refactor: log_run()/log_suite()/raw_test() take a Reporter(on=callback, stop=fn); PortError instead of
sys.exit inside; CLI output/exit codes unchanged (78 old tests pass + tests/test_gui.py 4 = 82).
HOST pack layout (mkhost.sh): HOST/"FRAMELOG HOST.BAT" (finds py -3/python; no Python -> winget offer or python.org),
HOST.TXT (rewritten: tabs, folders, No bytes, command line), app/ (all .py, 90s/, suites/example.ini, README.md),
command-line/ (old BATs, now cd to HOST and call app\*.py, CSVs in results\), results/, captures/.
test14 = test13 zip with HOST/ rebuilt (FRAMELOG/ and WIN98/ byte-identical). Docs: wiki Quick Start/Host Tools/Home/
Changelog, README, site (build_guide.py docs/wiki).
Tested here: fake game PC over socket:// (run, link test, card part 1 with skip, suite, report, busy, bad port,
path traversal), Chrome screenshots. Not tested: the BAT files and the page on real Windows + a real COM port.
Next 3: (1) user runs FRAMELOG HOST.BAT on the Windows host (port pick with the Tripp Lite cable); (2) D810 + P5PE-VM
card results (test12 steps); (3) ring flush (test11 section).

## 2026-12-16 docs: "How It Works" diagrams

Done: docs/diagrams/make_diagrams.py (plain Python, no packages) draws 6 SVGs into docs/90s/: diagram-overview, -dos,
-win98, -timing, -protocol, -host (site colours, common fonts). New wiki page docs/wiki/How-It-Works.md (all 6 + text),
in _Sidebar after Quick Start; diagrams also on Home (overview), DOS FRAMELOG (dos), Windows 98 FRAMELOG (win98),
Serial Protocol (protocol + timing), Host Tools (host), README "What is this?" (overview), docs/index.html (overview,
links to guide/How-It-Works.html) and docs/PROTOCOL.md. Wiki pages use raw.githubusercontent URLs, which
build_guide.py turns into ../90s/ on the site. To change a diagram: edit the script, run it, push.

## 2026-11-23 test13: card test batches (no typing)

Done: pack/CARDS1/2/3.BAT (DOS: HDPMI32I found in FRAMELOG dir / C:\HDPMI / C:\SC55 / C:\NUKEDSB; steps FLIP, FLIP B, Duke
320x200 + 640x480 | /3DA FLIP V, says "run CARDS3" when S4.TXT shows bank switches | /BANK Duke 640x480 + FLIP K;
PAUSE before each step, /STATUS to C:\FLRES\S*.TXT), WIN98\CARDS98.BAT (DDTEST, D3DTEST, GLTEST, Q2 soft, logs to
C:\FLRES), HOST\CARDS.BAT (port + PC once; parts 1-3 = one fllog --idle 15 per step -> results\<pc>\<pc>-<step>.csv;
part 4 = --suite r1-r6 gap 0). New dos/tools/dukecfg.c (DUKECFG DIR MODE W H, backup DUKE3D.FLB, /RESTORE).
Tested on 86Box Trio64 with FLNOPAUSE=1 FLNODUKE=1 (test-only env): CARDS1 S1/S2 1274 flips, CARDS2 439/438 + the
CARDS3 hint branch, CARDS3 FLIP K 1274 wraps; DUKECFG on the host. Not tested: CARDS.BAT/CARDS98.BAT (Windows-only).
test13 = test12 zip + those files (FRAMELOG.EXE unchanged).

## 2026-11-23 test12: video cards (86Box, DOS + Win98) + FRAMELOG /BANK

Done: 86Box (store-86rig 4fef696) PII-450, 7 cards: Cirrus 5446, S3 Trio64, ViRGE/DX, ET4000/W32p, Mystique, Mach64VT2,
Voodoo3 (no Riva/TNT/Rage/ET6000 in 86Box). DOS: FLIP / FLIP B / FLIP K (/BANK) / FLIP V (/3DA) all frames = flips - 1,
0 lost, 70.00 fps; Duke SM0 0 lost; CSV gpu/driver = the card's VBE OEM strings (VBE 1.2: Cirrus/S3/Tseng, 2.0 Matrox/ATI,
3.0 Voodoo3). Win98 (inbox drivers from C:\WINCD, Voodoo3 VM copy + gfxcard): DDTEST 599/600, D3DTEST 299/300 (ViRGE,
Mystique, V3), GLTEST 299/300 (V3 ICD), Q2 soft own vs FRAMELOG +0.04..+0.29%; FRAMELOG.LOG clean. Table + fixtures:
serial-bench docs/CARDS.md, tests/fixtures/86box-<card>/ (b579b25).
Found: Duke ScreenMode 1 on VBE 1.2 = banked copy (INT 10h 4F05h window A 0-4 per frame, 4F0Ah unsupported, no 4F07h)
-> no frames. Fix: vesastub.asm counts 4F05h BX=0 switches (/STATUS hint) and with /BANK calls the flip callback when the
bank goes lower (lastb starts FFFFh: frames = game frames); stub 151 bytes -> VBEPM_SEG 8 -> 11 (+ _Static_assert);
FLIP K = banked test mode. Trio64 5620 / ViRGE 5955 / ET4000 5623 / Cirrus 3393 frames, 0 lost; Mach64 + V3 PM path
re-checked with the new exe. Mystique Duke SM1 stops at the title in 86Box even without FRAMELOG (emulator).
Cost (FLIP spare loops x3, V3): FLIP +0.0006%, FLIP B -0.0001% vs test11 exe; /BANK on FLIP K -0.09%.
test12 = test11 zip + FRAMELOG.EXE/FLIP.EXE/FRAMELOG.TXT (WIN98/HOST byte-identical). counter.gif still 9.
Rigs (priavte testrig/framelog): cards86.sh CARD CASE, cardsall.sh, cardsum.py, w98cards.sh CARD install|test, w98sum.py.
Next 3: (1) D810 + P5PE-VM card results (steps below); (2) real Voodoo 1/2 run; (3) ring flush (test11 section).
HW steps: DOS: HDPMI32I -r -x; FRAMELOG; /STATUS; FLIP 20 70; FLIP 20 70 10 B; Duke SM0 + SM1 640x480; reboot + /3DA +
FLIP 20 35 10 V; if /STATUS shows bank switches with no Duke frames: reboot + /BANK + Duke SM1 + FLIP 20 70 10 K. Win98:
FRAMELOG /LOG, DDTEST 600 30, D3DTEST hal 300 30, GLTEST 300 30, Q2 soft timedemo. Send /STATUS txts, CSVs, FRAMELOG.LOG.

## 2026-11-23 test11: serial link diagnostics (host only) + serial-bench Redguard/TR/Toshinden rows

Done: user's real link (Tripp Lite USB-serial = COM1 on the main PC) gave frames=0 junk=0 (DBGLOG nothing too) = no
byte arrives. serial-bench 8b2bb47 fllog.py: CountingPort counts every byte; open errors -> "PORT BUSY" / "NO SUCH
PORT (ports here: ...)" exit 2 (no traceback); end of run: "NO BYTES AT ALL from the game PC" exit 3 (empty CSV
deleted), bytes but no frame = baud verdict exit 1, frames = 0 (suite same); live hint after 15 s without a byte;
--raw = link test (prints bytes, text + hex). tests/test_link.py (5; full suite 78 pass, needs pyserial). pack/
FLLOG.BAT branches on errorlevel 2/3/1; new pack/LINKTEST.BAT (fllog --raw --baud 9600 + the DOS MODE/ECHO lines);
HOST.TXT "No bytes" checklist (port busy, null-modem, BIOS COM1, D810 docked before power-on, LINKTEST, COM2, /STATUS
host bytes vs bytes sent). mkhost.sh lists LINKTEST.BAT. test11 = test10 zip with HOST/ rebuilt by mkhost.sh (main
zip's HOST now = the HOST pack, flreport/flcap/BATs included); FRAMELOG/ and WIN98/ byte-identical to test10.
serial-bench GAMES.md: Redguard -> works (1275 = 1275, fixture replaced), Tomb Raider 3Dfx + Toshinden 2 3Dfx rows +
fixtures (from priavte pending/, deleted there); DOS-GLIDE mode text says static Glide is covered.
Not done: ring flush of the last record (dos/, left alone): pump() runs only from traps, so after a game's last swap
the UART ring tail (e.g. behind a big M record) and a host X sit until the next trap. Fix idea: FLSTATE exports the
resident U/ring linear address and FRAMELOG /STATUS (or /FLUSH) drains it in the foreground (busy-wait THRE, <= 100 ms)
+ handles a pending X; verify with TSD (1761 vs CSV 1760) in gv1.sh. counter.gif still 9.
Next 3: (1) user's link checklist results (HOST.TXT "No bytes"); (2) real Voodoo 1/2 run (FRAMELOG.TXT VOODOO list);
(3) ring flush as above.

## 2026-11-18 Static Glide 2.03: Tomb Raider 3Dfx + Toshinden 2 3Dfx demos log on 86Box Voodoo Graphics

Done: glstatic.c signature anchored on the swapbufferCMD store `89 /r 28 01 00 00`: fenced (`87 05 A` after, same A
<= 16 bytes before; 2.03h3-2.42) or unfenced with the swaps-pending wait `25 00 00 00 70 C1 E8 1C` <= 180h before
(2.03h2); end `5F 5E 5B C2 04 00` <= 50h after; start 8 bytes (ebp, 2.11+) or `53 56 57 8B 7C 24 10` (7, 2.03h3), must
agree with the end; no known start -> end patch (`FF 25` jmp thunk that runs pop x3 / ret 4). LE fixup check by source
size. gs_probe returns gs_hit {fn, n, epi, code}. Carmageddon/OVL path byte-identical (n = 8).
Tests: gstest.sh PASS, 52 files (47 of 7 demos + the other chat's 3 patches + 2): hits only where expected.
86Box PII-450 Voodoo Graphics (gv1.sh, SB=/tmp/sbh = HOST/ of the test9 zip): Tomb Raider 3Dfx demo (TOMB, LE, 2.03h3)
2156 = 2156, 0 lost, ~30 fps, quits by itself; Toshinden 2 3Dfx demo (TSD -fx, 2.03h2, no fence, end patch) 1761 swaps
= 1761 logged, 0 lost, CSV 1760 (last record stuck in the ring, known), fight 50.8 fps; Carmageddon 7659 = 7659, XA
329 = 329 (title), AD 2908 = 2908 (quit: Esc, 1, 1). Screamer 2 demo = software only (scan negative case).
Demos: priavte store-dosglide-demos 329728d (+ tomb3dem.zip, tsddemo_3dfx.zip, SCREAMER2.zip; SHA256SUMS).
Keys: priavte testrig/framelog/tsdkeys.py (+ tsdref/). serial-bench docs/GAMES.md rows NOT written (add_repo refused):
text in priavte pending/serial-bench-games-glstatic2.md.
Open: no 2.1x without the fence found; ring flush of the last record; real Voodoo 1/2 run.
Resume: restore as below + `git clone -b store-dosglide-demos` -> /tmp/dl/{tr1,tsd,scr2}; TR: `W=/tmp/tr LOG=tr SB=/tmp/sbh sh
dos/glide/gv1.sh 120 /tmp/dl/tr1/tomb3dem TR 'C:\GL\HDPMI32I.EXE -r -x > NUL' 'C:\GL\FRAMELOG /AUTO > C:\GL\LOAD.TXT' 'CD \TR'
'TOMB' 'C:\GL\FRAMELOG /STATUS > C:\GL\ST.TXT'`; TSD: same with 380 /tmp/dl/tsd TSD ... 'TSD -fx' + tsdkeys.py /tmp/tsd/vm REFS /tmp/tk.
## 2026-11-18 Redguard demo: scripted clean quit, grBufferSwap = frames (86Box Voodoo Graphics)

Done: rig copy of Redguard's MENU.INI with page0 `default[6] = 1` (QUIT highlighted; `default[0]` commented) + new
priavte testrig/framelog/rgkeys.py (screen-state driver like carmkeys.py; refs testrig/framelog/rgref: letter, game,
menu, dos): letter -> held Esc, held Esc until the book menu, Return, wait for the DOS prompt (1st try every run, ~80 s).
Result (test10 exe b3dad09b = main build, AD's OVL 2.42, HDPMI32i): /STATUS grBufferSwap 1275 = flips 1275 = frames
logged 1275 = CSV rows, 0 lost, median 28.7 fps over 84 s. test8 exe: 1240 swaps vs 1225 frames = its old < 0.5 ms
swap merge (15 such frames in the new CSV), gone since the static Glide commit. docs/GLIDE.md Redguard lines updated.
Gotcha: a quit writes C:\RG\SAVEGAME; the next start opens the book menu (SAVE highlighted, no letter): REBUILD=1 always.
Not done: serial-bench GAMES.md Redguard row + fixture (session could not attach serial-bench): staged in priavte
pending/serial-bench-redguard/ (CSV + row text) - apply in a chat with serial-bench attached.
Resume: Redguard dir = unshield x data1.cab (Common_Files/* + 3DFX_Art/fxart) + RGFX.EXE from the rar + AD's GLIDE2X.OVL
+ the MENU.INI edit, then `REBUILD=1 W=/tmp/rg1 LOG=redguard sh dos/glide/gv1.sh 200 /tmp/dl/rg RG 'C:\GL\HDPMI32I.EXE -r -x
> NUL' 'C:\GL\FRAMELOG /AUTO > C:\GL\LOAD.TXT' 'CD \RG' 'RGFX' 'C:\GL\FRAMELOG /STATUS > C:\GL\ST.TXT'` and after 25 s
`python3 priavte/testrig/framelog/rgkeys.py /tmp/rg1/vm priavte/testrig/framelog/rgref /tmp/rgk`.
Next 3: (1) serial-bench Redguard row + fixture from priavte pending/; (2) real Voodoo 1/2 PC run; (3) wiki Game Coverage.

## 2026-11-18 test10: static Glide zip (Carmageddon)

Done: release/FRAMELOG-0.1-test10.zip = test9 zip with FRAMELOG/FRAMELOG.EXE (DJGPP v3.4 build of main d862df7, dos/
unchanged since; md5 b3dad09b, test9 had 03b84a18 = no static Glide) + FRAMELOG.TXT swapped; FLIP.EXE, WIN98/ and HOST/
byte-identical to test9. FRAMELOG.TXT DOS GLIDE: "Static Glide (test10)" paragraph (EXE/BDD scanned once at load, /STATUS
"Static Glide" line, last error 20 none / 21 several / 22 format / 23 relocation / 24 read), Carmageddon tested line,
cost line, Voodoo checklist item. README: test10 news line (test5 line dropped, 5 shown), download links -> v0.1-test10.
Release: the release workflow makes tag v0.1-test10 + GitHub release from the pushed zip (check ls-remote / Actions).
Not done: docs/90s/counter.gif still shows 9 (not this task's file: make90s.py counter(n=10) + README alt "000010");
leftover branch wip/glstatic-2026-11-18 (delete in the browser). No new runtime test: same source as the 86Box runs below.
Next 3: real Voodoo 1/2 run of the test10 checklist; Redguard quit; LE-EXE static Glide with a real game.

## 2026-11-18 Static Glide (Carmageddon): grBufferSwap by signature in the EXE/BDD reads - works on 86Box Voodoo Graphics

Done: glide/glstatic.c (+ .h; #included by glhook.c): the stub also reports opens of *.EXE / *.BDD by a PM program;
gs_parse scans the file (load time only) for Glide 2.x SST-1 grBufferSwap = the P6-fenced swapbufferCMD write
`87 05 .. 89 /r 28 01 00 00 87 05`, nearest prologue `53 56 57 55 8B 5C 24 14` <= 180h before, `5D 5F 5E 5B C2 04 00`
<= 40h after; one hit, no PE reloc / LE fixup in the 8 bytes -> same FF 15 thunk as the OVL. Carmageddon's Glide 2.11
lives in 3DFX_DOS.BDD (PE BRender driver, read with plain DOS reads, file 0x53BC). gl_flip no longer merges swaps
< 0.5 ms apart (Carmageddon swaps twice at screen changes: 5790 vs 5782). Stub grew to 324 bytes: GL_THUNK 336,
GL_DLL 400. /STATUS "Static Glide" line (files scanned, patched, last error 20-24, scan time). docs/GLIDE.md
"Static Glide" section.
Tests: host `sh dos/glide/test/gstest.sh /tmp/dl` PASS (synthetic + all 35 EXE/BDD/OVL files of the 4 demos: hits only
in the BDD and the 2.31/2.42 OVLs). 86Box PII-450 Voodoo Graphics (gv1.sh): Carmageddon menus + race 6887 swaps =
6887 frames, 0 lost, race 41-52 fps; Extreme Assault 4149 = 4149; Archimedean Dynasty 14307 = 14307 (OVL only, their EXEs
scanned, no hit). Cost: AD fps old/new x3 alternating 152.5 vs 152.1 (-0.3 %, spread +-3 %) = noise; scan 178 ms
(FIGHT3.EXE) / 322 ms (Carmageddon, 3 files) once at load. Keys: priavte testrig/framelog/carmkeys.py (screen-state
driver; fixed KEYSEQ missed: race start drifts 30-40 s, 86Box drops/doubles arrows). XA quit: Esc, y, Esc, y, Esc.
Open: LE-EXE static path has no real game yet (host-tested only); Glide 2.1x without the P6 fence not covered; the
last frame record can wait in the ring until the next trap (seen once: 6932 swaps, 6931 logged, 0 lost).
Resume: restore as in the DOS Glide section below, `sh dos/glide/test/gstest.sh /tmp/dl`, Carmageddon:
`W=/tmp/gv1 LOG=c sh dos/glide/gv1.sh 440 /tmp/dl/carm CARM 'C:\GL\HDPMI32I.EXE -r -x > NUL' 'C:\GL\FRAMELOG /AUTO > C:\GL\LOAD.TXT'
'CD \CARM' 'CARM3DFX' 'C:\GL\FRAMELOG /STATUS > C:\GL\ST.TXT'` + `python3 priavte/testrig/framelog/carmkeys.py /tmp/gv1/vm REFS /tmp/ck`
(REFS = priavte testrig/framelog/carmref).

## 2026-11-18 test9: live status line in the host logger (fllog.py)

Done: fllog.py class Live: one status line redrawn once a second (\r, stderr, console only by default; --live forces it,
--no-live / -q turn it off): frames, fps over the last second (game-PC TSC deltas, not host time) and since the start,
last and slowest frame of the last second, lost (D records); "no frame in the last second (loading? paused?)" when the
game stalls; "connected, waiting for the first frame". Single run and suite (say() ends the line first, so "header" /
"run 1/1" / "port closed" print on their own lines). Counts reset on H and B only (suite: they run on across a gap split).
Tested with a fake game PC on socket:// (H, B, 60 fps F records with a 50 ms frame every 30, 1.3 s pause, D 2, E on X):
single run, suite (gap 1), piped run = no status line (rigs unchanged). CSV output unchanged (same rows as without it).
Docs: pack/FRAMELOG.TXT host step 2, pack/LOG.BAT usage, HOST/README.md fllog row, README news + counter 9.
test9 zip = test8 zip with HOST/fllog.py, HOST/README.md, HOST/LOG.BAT, FRAMELOG/FRAMELOG.TXT swapped (game PC and
WIN98 files byte-identical to test8).
serial-bench main 872162c has the same fllog.py/README.md + tests/test_live.py (3 tests; full suite 69, the one
failure test_games "Forsaken demo" was there before). Released by the new .github/workflows/release.yml (user-approved): on a push that changes release/*.zip it
makes tag v<ver> + the release with the zip if not out yet (notes = the README news line). Tag v0.1-test9 = e80ea07
(main then: test9 zip + the static Glide source commits, which are not in the test9 zip).
Next 3: as below (Redguard quit, real Voodoo 1/2 run, static Glide), (release: just commit the new zip to release/).

## 2026-11-18 test8: DOS Glide release (cost checked, Redguard quit still open)

Done: main 049f4af already held the merge (wip/dosglide2 7992ec1 + priavte pending/framelog-dosglide3.patch, dos/ =
patched tip byte for byte, test7 section kept); DJGPP v3.4 build clean (only the old lib/dpmi warnings). Cost (86Box
PII-450 Voodoo Graphics, docs/GLIDE.md): GLFLIP hooked vs unhooked -0.076 % / -0.061 % (2 boots x 4 pairs, logging
included, 0 lost); SBEMU perf86.sh idle test7 vs test8 exe identical (0.48x, 61 %, 0.0 % lost). Redguard: 2 quit tries
failed (Esc, Esc = book menu, Return selects, 86Box dropped 2 of 6 Downs) -> GAMES.md stays partial. gv1.sh got the
+Key (held) support the docs already described. test8 zip = test8 DOS exe 03b84a18 + FRAMELOG.TXT (DOS GLIDE section,
/NOGLIDE, cost, Voodoo 1/2 PC checklist) + test7's WIN98 files (win98/ unchanged; a fresh mingw build differs in bytes)
+ serial-bench HEAD host files. README news + counter 8.
Released: tag v0.1-test8 = 46a9a1a + GitHub release with the zip (made in Chrome: tag push "hung up" and did not land);
wip/dosglide-2026-11-18, wip/dosglide2-2026-11-18, priavte wip/framelog-dosglide3-2026-11-18 deleted (branches page).
Wiki not reposted for test8 (Game Coverage page still says test7).
Next 3: (1) Redguard: rig copy of MENU.INI default[6] = 1 (QUIT), Esc, Esc, Return -> /STATUS swaps vs frames;
(2) real Voodoo 1/2 PC run (FRAMELOG.TXT checklist); (3) static Glide (Carmageddon): grBufferSwap by signature.
Resume: as the section below; cost rig = `W=/tmp/gc1 LOG=cost EXTRA="glflip.exe GLIDE2X.OVL GLX.OVL DOS4GW.EXE" sh
dos/glide/gv1.sh 300 /tmp/none GL 'C:\GL\HDPMI32I.EXE -r -x > NUL' 'CD \GL' 'FRAMELOG /AUTO > C:\GL\LOAD.TXT'
[SET GLOVL=GLX.OVL / GLFLIP 600 50 0 / SET GLOVL= / GLFLIP 600 50 0] x4 'FRAMELOG /STATUS > C:\GL\ST.TXT'`.
Test downloads: OpenWatcom ow-snapshot (GLFLIP), andrewwutw/build-djgpp v3.4, npm node-unrar-js@2, apt unshield.

## 2026-11-18 DOS Glide: 3 real games log on 86Box Voodoo Graphics (HDPMI32i DLL-start fix); merged into main

Done: the 3dfx OVLs' Watcom DLL start code aborts under HDPMI32i even without FRAMELOG ("Run-time library initialization
failure: DLL load aborted": INT 21h 35E9h DOS/4GW loader hand-over missing, then ring-0 / fixed-selector path). glhook.c
gl_dllfix now patches it in the read buffers like grBufferSwap (signatures in the 512 bytes after the LE entry: 35E9h ->
thunk ES=EBX=PSP via AH=62h; FF00h DOS/4G check -> AL=1, GS=0); /STATUS "DLL start fixes 2". Same start code in OVL 2.31,
2.42 and the VRUSH one. Rig: dos/glide/gv1.sh (store-dos71, 86Box P3B-F PII-450, Cirrus + Voodoo Graphics 4 MB, KEYSEQ
with +Key = held key, SHOTS, LOG=fllog), dos/glide/csvbuck.py (fps per time bucket).
Results (serial-bench docs/GAMES.md, fixtures tests/fixtures/86box-v1-dosglide): Extreme Assault 1.1.1 3706 swaps = 3706
frames, 0 lost, mission ~29.5 fps; Archimedean Dynasty (`DOS4GW FIGHT3 solo`) 6552 = 6552, 0 lost, 95-148 fps; Redguard
(unshield data1.cab on the host instead of a Win98 install; no OVL in the demo -> AD's 2.42) gameplay 18.2 fps, 3829 frames,
exit not scripted; Carmageddon Splat Pack (static Glide) = negative case: 0 opens, 0 frames, clean quit.
State: on main (merge of wip/dosglide2-2026-11-18 + the DLL-start fix + this section, applied from priavte
pending/framelog-dosglide3.patch; real merge, main had the test7 Win98 fixes; dos/ = the tested branch tip, win98/ = main
54492f0). wip/dosglide-2026-11-18 + wip/dosglide2-2026-11-18 are merged: delete them on the branches page if still listed.
Demos: priavte store-dosglide-demos (+SHA256SUMS). No cost run yet for gl_dllfix (load-time only). No zip yet.
Next 3: (1) 86Box PII-450 cost check of the merged FRAMELOG.EXE (perf86.sh, Glide off = same as test7);
(2) test8 zip + FRAMELOG.TXT DOS Glide section (HDPMI32I + FRAMELOG before the game; no Voodoo in P5PE-VM/D810);
(3) static Glide (Carmageddon): grBufferSwap by byte signature in the EXE/BDD reads.
Resume: clone priavte store-dos71 + store-86rig + store-dosglide-demos + store-personal-1.0.0-beta.130-usb (HDPMI32I),
DJGPP v3.4, `W=/tmp/gv1 LOG=x sh dos/glide/gv1.sh 225 /tmp/dl/xa_inst XA 'C:\GL\HDPMI32I.EXE -r -x > NUL'
'C:\GL\FRAMELOG /AUTO > C:\GL\LOAD.TXT' 'CD \XA' 'CALL 3DFX.BAT' 'C:\GL\FRAMELOG /STATUS > C:\GL\ST.TXT'` (XA: install layout
= ROOT\* + DATA, DATA.SFX, DRIVERS, INSTALL beside it; keys as in GAMES.md).
Test downloads: archive.org xa_demo.exe, addemo.exe, REDGUARD-Demo.rar, splatdem.zip (SHA256 OK); npm node-unrar-js@2;
apt unshield; open-watcom-v2 bld/clib/startup (dllstart.asm, read-only reference).

## 2026-11-18 DOS Glide hook WORKS on 86Box Voodoo3 (GLIDE2X.OVL grBufferSwap patched at load; no release yet)

Findings (details + result codes: docs/GLIDE.md): DOS Glide 2 games load GLIDE2X.OVL = an LE DLL (Watcom
`system dos4g dll`) through 3dfx glide2x.lib's `call __loadme` thunks + Tenberry's DLL loader (plain DOS/4GW 1.97:
"error 2302: DLL modules not supported"); exports `_GRBUFFERSWAP@4` (upper case, stdcall). On a Voodoo3 a swap is a
command-FIFO packet: no port I/O, no CRTC write -> needs a code hook. Voodoo1-era games link Glide statically (not covered).
Hook (like the VBE PM thunk): RM INT 21h stub (dos/glide/glstub.asm) sees open of ...\GLIDE2X.OVL by a PM program
(caller CS = the DPMI host's, learnt at load, so COPY never gets patched bytes), gl_open_cb parses the LE (export ->
file offset, prologue >= 6 bytes, no fixups there), builds a 32-bit thunk (IN 3D4h with 'GL' 474Ch in EAX high ->
crtc_trap -> gl_flip) and gl_read_cb writes `FF 15 ptr` + NOPs into the read buffer before DOS/4GW copies it up.
Default on, /NOGLIDE; /STATUS line; header modes bit 5 (PROTOCOL.md). Voodoo3 Glide sets VESA 111h itself, so the M
record already says res=640x480 depth=16.
Test: GLFLIP.EXE (dos/glide/glflip.c + glload.c = small LE loader standing in for Tenberry's, OpenWatcom v2,
dos/glide/mk.sh) + dos/glide/gl86.sh (store-dos71 image, 86Box P3B-F PII-450 voodoo3_3k_agp, V3 OVL 2.61.00.0439 from
the store-w98qi-86box-v3 image C:\WINDOWS). fllog: 599/600 frames, 50.00 fps, 20.00-20.25 ms, 0 lost, modes=37.
Cost: 4x hooked vs 4x unhooked (GLX.OVL) alternating in one boot, 600 frames @ 50 fps with /AUTO: spare loops -0.07 %.
SBEMU (perf86.sh idle, SC-55 + FLIP 70 fps, 86Box PII-450): new = old main exe: SC55LOG 0.48x, SBDIAG 61 % CPU, 0.0 %
lost, longest IRQ 3.57 ms (old 3.64 / 3.57). Bug found + fixed on the way: the stub returned with retf 2 -> caller got IF=0
(BIOS ticks stopped: SC55LOG 0 s, SBEMU hung at start); now iret with the caller's flags + DOS's CF etc.
Gotcha: the OVL's Watcom start code ABORTS under HDPMI32i ("Run-time library initialization failure: DLL load
aborted" - INT 21h 35E9h hand-over that DOS/4GW answers itself); Glide 2.61 runs without it (GLFLIP skips it unless
GLINIT=1). A real game may hit this under HDPMI32i with or without FRAMELOG - first thing to check.
State: branch wip/dosglide2-2026-11-18 (fast-forward of main 6019295; old wip/dosglide-2026-11-18 = first prototype, delete). Not on main yet: the session could not push to main. No zip/tag taken.
Next 3: (1) a real DOS Glide game with the V3 OVL on 86Box (user: which game/demo do you own? e.g. Tomb Raider 3dfx,
Screamer Rally, Archimedean Dynasty, Redguard; or the 3dfx Glide 2.x SDK DOS test programs) -> /STATUS result 0 +
fllog; (2) test7 zip + FRAMELOG.TXT section + hardware checklist (P5PE-VM/D810 have no Voodoo: needs a Voodoo
PC); (3) statically linked Glide: grBufferSwap by byte signature in the EXE reads, same thunk.
Test downloads: OpenWatcom v2 snapshot (github open-watcom/open-watcom-v2 Current-build ow-snapshot.tar.xz ->
/tmp/dl/ow), dgVoodoo 1.x source (dege-diosg/dgVoodoo, OVL layout), sezero/glide (glimport.asm = __loadme thunks),
efliks/nostalgic-glide-demo (Voodoo1 SST1 OVL, checked with dos/glide/leinfo.py).

## 2026-11-18 host pack: FRAMELOG-HOST-<ver>.zip on every release

pack/mkhost.sh (also called by mkzip.sh) builds HOST/ = FLLOG.BAT (double-click logger), REPORT.BAT (double-click
shootout pages, optional --3d), LOG.BAT, HOST.TXT, serial-bench tools incl. flcap.py, 90s/ art; mkzip.sh also writes
release/FRAMELOG-HOST-<ver>.zip and release.yml attaches it (to a release that is out too). v0.1-test10 has it
(serial-bench 6283bef). Next release: mkzip.sh as usual, both zips land in release/; commit both.

## 2026-11-18 serial-bench: flreport = Retro GPU Shootout (host only, framelog code untouched)

serial-bench d82a78e: flreport.py writes index (summary table per GPU), game-*.html per game across GPUs + CPUs
(avg / 1% / 0.1% low bars, frame-time overlay, percentile curves, ranked table, run notes), gpu-*.html, compare.html,
run-*.html (metadata, stats, histogram, CSV), shootout.csv/.json; 90s look; --3d adds 3D columns/waterfall/matrix. Real fixtures tests/fixtures/86box-v3: Q2
demo GL 640x480 39.0 / 800x600 38.0 fps, soft 320x240 73.4 / 640x480 43.3 fps over the whole log incl. load (Q2 soft
640x480 itself 39.9 fps); 86Box PII-450 Voodoo3, test6. Old DOS 86Box CSVs (Duke/ROTT/FLIP) still look-alikes only.
Wiki Host-Tools updated (203cf9b, posted via the built-in browser).

## 2026-11-18 test7: Win98 games on Voodoo Graphics / Voodoo2 / Voodoo3 (86Box) + 3 Win98 fixes

VMs (priavte): store-w98qi-86box-v1 (Voodoo Graphics 4 MB add-on + Cirrus 5446, 3dfx 3.01.00), -v2 (Voodoo2 12 MB
add-on + Cirrus, 3.02.02), -vb (Voodoo Banshee 1.04.00), -v3 unchanged in the store (local copy got the demos). All
have C:\EXPEND (Expendable demo, unshield of archive.org expendabledemo), C:\INCOMING (archive.org incoming_201401),
C:\UT (archive.org UTDemo338, Glide, FirstRun=338). Rig: win98/testrig/3dfx (README; go.sh CARD TAG PARTS, table.py;
results.tgz = the 11/18 runs).
Results (game / FRAMELOG over the same window, same run): Q2 MiniGL V1 42.7/42.72, V2 41.4/41.36, V3 52.0/52.04; ICD
V1 39.7/39.70, V2 40.6/40.64, V3 56.9/56.95; Q2 soft Cirrus 24.5/24.56; Incoming V2 41.82/41.82; UT V3 (Hardcore off)
72.51/72.51, V1/V2 Hardcore on: UT's TimeDemo = real fps x 1.1 (divides by TimeDilation), FRAMELOG = UT/1.1;
Expendable ~1% (whole-second timer). Off vs on in 86Box swings 5-15% per boot (first game after boot slow): no use
for cost. 3DMark99: V2 runs to the end (3265/3498), Banshee 4180 -> only 86Box's Voodoo3 crashes. Fails without
FRAMELOG too: Expendable on V1 hangs black after writing timedemo.txt; Incoming -primary on V3 = garbage + hang;
G2TEST (pass without FRAMELOG) hung twice on V2 (not looked into).
Fixes (win98/): FRAMELOG.EXE waits 3 s (was 0.5) for the run info (first DDraw game lost gpu); Glide 2 type 0 split by
fbiRev (V1 2, V2 261, V3 69634) -> "3dfx Voodoo2" / "3dfx Voodoo Banshee/3"; a Blt-claimed process that starts to Flip
rebuilds meta + FLSHM.meta_gen -> fresh M block (3DMark99 on V2: change@177 api=ddraw-flip gpu=Voodoo2). Zip = test6
DOS/HOST + new WIN98 exe/dll/FRAMEL98.TXT.
Next 3: (1) 3DMark99 per-test fps vs FRAMELOG (Result Browser takes no keys in 86Box: mouse, or real hardware); (2)
Forsaken + Incoming on V1/V2; (3) real-hardware test7 (HWTEST list in FRAMEL98.TXT).

## 2026-11-17 Q2 software renderer FIXED (BltFast hook, main 7d006ac); 3DMark99 on 86Box = emulator dead end

Q2 soft (vid_ref soft, sw_mode 3 640x480): ref_soft in a linear mode presents with BltFast(front, 0,0, sysmem
offscreen) - no Flip, no Blt. FRAMELOG.EXE now patches slot 7 (BltFast) too (3 slots per surface vtable, FL_MAXSLOT
24, shm/stop names _2); BltFast to the primary = a frame (api ddraw-blt, only if no Flip seen). /LOG detach line
counts BltFast. DDTEST "fast" = the Q2 pattern (exclusive 640x480x8, BltFast back + front). Results v3 rig (86Box
PII-450 Voodoo3): DDTEST fast 299/300 at 50.2 fps; Q2 soft 743 presents (632 timedemo + load), Q2 itself 39.9 fps
without FRAMELOG, 39.9 / 39.8 with it (632-frame window in the CSV = 39.88). ModeX path (Flip) was already covered.
3DMark99 Max: 640x480 triple (unregistered) = same garbage + 86Box crash ("Bad CMDFIFO0", Qt segfault). Registered as
Max Pro (free Futuremark key from philscomputerlab.com/futuremark-3dmark.html: Futuremark / 78TR2-8DBDU-BMXXS ->
frame buffer + test choice unlock), 640x480 DOUBLE, Game 1+2 only: the guest hung before the run (86box.log
"Illegal instruction 00008B55" at 0147:B9BD, black windows, clock stops). Both = 86Box Voodoo3 emulation, not
FRAMELOG (fails without it too). Store VM NOT changed (v3 image here got the registration but was hard-killed).
Next 3: (1) 3DMark99 on real hardware (D810 Radeon X300 / P5PE-VM GeForce 6800, Pro key above, Game 1/2 fps vs
FRAMELOG); (2) test6 zip with the BltFast hook + D810/P5PE-VM run of Q2 soft + GL; (3) DOS Glide / capture / /RM.

## 2026-11-17 Win98 real games + D3D8/9 Present hook DONE (test5 zip; Voodoo3 VM = priavte store-w98qi-86box-v3)

D3D8/9 (win98/flhook.c): Direct3DCreate8/9 inline hook -> IDirect3D8/9 vtable CreateDevice slot (15 / 16, private
.rdata, VirtualProtect) -> on the first device inline-hook IDirect3DDevice8::Present (slot 15) / Device9::Present (17)
+ IDirect3DSwapChain9::Present (3). Meta: GetAdapterIdentifier (gpu/driver), back buffer res/format, windowed=1,
api d3d8/d3d9, d3d=8/9. One nesting guard g_ptid for every API (outermost present per thread counts); Glide swaps in a
process with an OpenGL DLL hooked are not frames (3dfx ICD init swaps). Tests: test/d3dxtest.c -> D3D8TEST/D3D9TEST
([win] [sc] [spin] N FPS), DDDYN (DDTEST without a DDRAW import), DDTEST modex. /LOG: "first Flip hr" + detach line
"Flip N Blt N nested N" per process.
VM: priavte store-w98qi-86box-v3 (vms/w98-86box-v3/acpi: P3B-F PII-450, Voodoo3 3000 AGP voodoo3_3k_agp, v3w9x 1.02.18
installed by PnP from C:\DRIVER (its VOODOO3.INF swapped, msvcrt line dropped), DX9.0c, SB16 only, 800x600x16;
C:\QUAKE2 demo, Forsaken demo installed, C:\3DMARK99 unpacked). Rig: win98/testrig/v3 (boot.sh GO.BAT FILES = one
boot, C: changes stay; run.sh = + fllog --suite 20 sections -> /tmp/v3out/csv; split.py; mkpak.py). Interactive
games: drive with vms/bin/86run.sh DIR key/shot while boot.sh runs.
Results (86Box PII-450, Voodoo3): all test programs N-1 frames at 25.00 ms on the real 3dfx driver (DDTEST flip/blt,
D3DTEST hal, GLTEST gdi/wgl, G2TEST real glide2x = +155 frames of the 3dfx splash, D3D8TEST full/win). D3D9 fails on
1.02.18 (E_OUTOFMEMORY = DX6 driver); with QuickInstall's Voodoo3 driver (4.12.1.1225, 6/2000; /tmp copy of
store-w98qi-86box + Voodoo3, not stored) D3D9TEST win / win sc 199/199, fullscreen NOTAVAILABLE. Cost spare loops:
D3D8 -0.5%, D3D9 -0.6..+2% (noise).
Quake II 3.14 demo GL: Q2 "632 frames 10.8 s 58.3 fps", FRAMELOG 742 presents incl. load/console, 56.7 fps whole run;
w/o FRAMELOG 56.1 fps. Command line that quits after the timedemo (exec of a cfg does NOT work in the demo, +set is
applied before the map and demomap clears nextserver): +set logfile 2 +set vid_fullscreen 1 +timedemo 1 +alias fin
"killserver; quit" +alias go "demomap q2demo1.dm2; set nextserver fin" +go.
Forsaken demo (PLAY DEMO, biodome.dmo, 100%): game AVG 85.19 FPS 19162 frames 3.44; FRAMELOG last 19162 frames before
Esc 225.96 s = 84.80 fps. The demo is long (~11 min, loops); Esc returns to the menu, Play Demo page shows AVG.
OPEN BUGS: (1) Q2 software renderer (vid_ref soft, DDraw 8-bit, ALLOWMODEX) logs nothing: FLHOOK attached, but zero
Flip/Blt reach the wrappers, while DDTEST/DDDYN/DDTEST modex (same flags) work - Q2's front buffer vtable is not one of
the 5 FRAMELOG.EXE patches; next: debug hook IDirectDraw::CreateSurface (DD vtable slot 6) to log the surface vtables
Q2 gets. Repro: v3 rig, FRAMELOG then start /w QUAKE2.EXE +set vid_ref soft +set sw_mode 3 (+ Q2 line above).
(2) 3DMark99 Max on 86Box Voodoo3 (default 800x600x16 triple buffer) shows garbage, then an error box, also WITHOUT
FRAMELOG -> emulator/driver issue; try 640x480 double buffer in its Display settings (GUI only, no command line).
Next 3: (1) Q2 soft bug above; (2) 3DMark99 at 640x480 (+ its per-test fps vs FRAMELOG); (3) hardware: test5 on the
D810/P5PE-VM (D3D8/9 games), DOS Glide / capture from the old list.

## 2026-11-17 DOS 'M' record (run info) DONE - shipped in test4 (DOS exe byte-identical to main 74daa21)

FRAMELOG.EXE sends M after H (and a fresh block, seq 0, before the next frame after INT 10h AH=00h / 4F02h while
logging): gpu (VBE 4F00h OEM + VBE2 vendor/product, else VGA), driver (VBE x.y, OEM rev, product rev), res/depth/mode
(VESA: mode list + 4F01h read at load, 4F03h current, tracked via the stub's 4F02h; VGA: 40:49 + CRTC 01/07/09/12h,
mode=X when chain-4 off), cpu (CPUID brand or vendor family/model/stepping + TSC MHz). /NOMETA = off (no mode hook).
Code: dos/flmeta.h (pure C builders + encoder), framelog.c meta_init (load) / meta_build (once per block: a few untrapped
VGA port reads, no INT 10h) / mode_cb (stub RMCB after the BIOS; reads AX/BX the stub pushed behind 'FL' - the Voodoo3
BIOS nests INT 10h AH=00h 5Fh inside 4F02h, so no shared variables). Stub now 96 bytes, VBE PM table copy at seg+8:0.
Tests: dos/testrig/meta/metatest.sh 14/14 (bytes == flproto.encode_meta); QEMU e2e plain B + sbemu PASS (SeaBIOS VBE
3.0 lines); 86Box Voodoo3: Duke ScreenMode 0 = res 320x200 mode=X, ScreenMode 1 = 640x480 mode=VESA 101h;
game86.sh flipmix (FLIP B then text FLIP) -> '# change@956=mode=text 03h'. serial-bench 44735ca: fllog writes a mid-run
block as '# change@N=k=v ...' ('k=' = gone), 67 tests; PROTOCOL-M.md marked done, table lives in docs/PROTOCOL.md.
Cost 86Box PII-450 perf86 FLIPARGS="MB 70", spare loops / FLIP's TSC Hz, test3 vs new, 3 runs each: 1.01147 1.00573
1.01095 vs 1.01015 1.00881 1.01133 (+0.07%, run spread 0.6%); SBDIAG 59% / 0.0% lost, SC55LOG 0.48x both.
Next 3: (1) hardware: CSV header lines vs the real card (D810 X300, P5PE-VM 6800) - checklist item in FRAMELOG.TXT;
(2) if a game's mode isn't in the VBE list -> res missing (only mode=VESA xxxh): add a 4F01h in mode_cb then;
(3) suite file names use the first block's res: a game that logs from a 320x200 intro gets the wrong name (host idea:
res of the longest stretch).

## 2026-11-17 Win98 hook DLL DONE (test4 zip): FRAMELOG.EXE + FLHOOK.DLL, all APIs pass in QEMU + 86Box

Code: win98/ (framelog.c loader + COM worker, flhook.c DLL, lde.c, flshared.h, makefile, tools/chkimp98.py +
w98exports.txt from the VM's system DLLs), docs: pack/FRAMEL98.TXT (in the zip as WIN98/), PROTOCOL.md (Win98 frame
definition + M keys), serial-bench GAMES.md rows. release/FRAMELOG-0.1-test4.zip = DOS (incl. the M record from the
parallel DOS chat, rebuilt with DJGPP) + WIN98/ + HOST/ (now also flmeta.py, flreport.py: fllog imports flmeta).
How (Win98 facts from win98/test/probe.c): DDRAW.DLL, GDI32, KERNEL32 load in the shared arena, code read-only
(VirtualProtect/WriteProcessMemory fail) but DDRAW's vtables are shared + writable -> loader points Flip/Blt slots of
Surface1-7 vtables at stubs in a named file mapping (same address in every process); a stub looks up fs:[30h] in the
procs table -> that process's FLHOOK wrapper, else the original. DDRAW rewrites its vtables whenever a process loads it
-> loader re-hooks every 5 ms + DLL at attach/CBT. opengl32/glide/3dfxgl are private -> 5-byte JMP + trampoline (LDE);
gdi32 SwapBuffers + kernel32 LoadLibraryA/ExA via IAT. Launch mode: CREATE_SUSPENDED, JMP at the exe entry -> shared
stub: LoadLibrary(FLHOOK) + VirtualProtect + copy the 5 bytes back.
Tests (win98/testrig/README.md): QEMU T1 6/6 (ddflip, ddblt, d3d6 RGB, GL gdi, GL wgl, Glide2 stand-in) 199/199 at the
set rate; T3 launch mode incl. a windowless Glide program; T5 host X then S mid-game (67 + 302 frames); T6 FRAMELOG /STOP
while 3 games present (all finish). 86Box PII-450 Cirrus (P1): spare loops with vs without: flip -0.5%, blt +0.5%,
D3D6 +1.5%, GL +0.06%, Glide +0.35% (noise ~0.5%) -> on, no switch needed.
Not done / next 3 steps: (1) user's hardware results (FRAMEL98.TXT checklist; real Voodoo Glide never run - only the
stand-in; no 3dfx driver binaries in the VMs, only INFs); (2) real games: Quake II demo, Forsaken demo, 3DMark99 not
downloadable here (only github.com reachable) - asked the user; (3) D3D8/9 (IDirect3DDevice8/9::Present vtable, same
stub idea) + 86Box Voodoo3 with the user's 3dfx drivers. Known limits: windowless games only in launch mode; FRAMELOG
killed (End Task) while a DDraw game runs -> last FLHOOK instance restores the vtables (untested path).
Rigs: q98.sh/t1.sh (QEMU, ~40 s boot), r86.sh (86Box, ~4 min); restore store-w98qi-qemu, store-w98qi-86box,
store-86rig, store-86box-roms (86Box needs apt librtmidi6).

## 2026-11-17 serial-bench (host side, parallel chat) - metadata, suites, reports, M record, capture analyzer done

serial-bench main d761b5f (66 unit tests, `python3 -m unittest discover -s tests`), framelog untouched except this section:
- Metadata: `fllog.py --gpu --driver --res --depth --cpu --game --notes [--meta file.ini]` -> `# key=value` CSV
  lines; `flstats.py --label-by/--group-by/--where`.
- 'M' record, host side: serial-bench docs/PROTOCOL-M.md (proposal: M = seq u8 + 15 text bytes, 'key=value\n' lines,
  NUL ends, after H before B). fllog merges it (user's values win, pc_<key> on mismatch). TO DO game-PC side: DOS
  TSR (VESA 4F00h OEM string, mode, CPUID) + Win98 DLL (DDraw GetDeviceIdentifier, mode); then move the table to PROTOCOL.md.
- Suites: `fllog.py [PORT] --suite suite.ini [--report DIR --report-src results/]`: one CSV per run `game-gpu-res.csv`
  (split at B/E or gaps, fragments < min_frames dropped), HTML report at the end.
- Reports: `flreport.py FOLDER -o report/` -> gpu-*.html + compare.html + index.html (`--default gpu=...` for old CSVs).
- Capture analyzer (milestone 4, host part): `flcap.py capture.avi -o run.csv [--serial fllog.csv] [--multi-tear 3]`:
  frame times / tear lines / repeats / runts from a VGA capture at the game's refresh, same CSV format. Tested on a
  scan-out simulator only (tests/capsynth.py) - needs one real capture (Heretic or Duke ScreenMode 2, 70 Hz).
- serial-bench docs/GAMES.md: coverage list, now with the VESA results (Duke ScreenMode 1, FLIP B) and CAPTURE rows.
Next: hardware suite run -> flreport; a real capture for flcap; M record in the DOS TSR / Win98 DLL.
Later (user 11/17, after the main goals): optional local logging on the game PC (no 2nd PC): DOS = frames in XMS,
  FRAMELOG.BIN written at stop/exit when InDOS=0 (never mid-game); Win98 = worker thread file; host `fllog.py --file`.
  Serial stays the default (live, survives crashes).
Later (user 11/17, when serial is done and fully working): network logging - Win98 DLL worker thread sends UDP
  (~64 frames per packet, same per-frame cost), host fllog.py UDP listener; DOS via packet driver after that
  (per-NIC testing, IRQ clashes with SBEMU).

## RESUME HERE (2026-11-17 handoff) - GOAL: one-stop retro GPU benchmark. Win98 hook DLL DONE (top section)

Repos: deon81997/framelog (this repo: DOS TSR, Win98 loader/DLL in win98/, protocol, HANDOFF = the only handoff),
deon81997/serial-bench (host tools: logger, stats, reports, later capture analyzer; no handoff of its own),
deon81997/priavte (PLAYBOOK, LESSONS, VM store), NUKED-SBEMU-MUXED read-only (borrowed code + testrig).
State: milestone 1 done, /3DA done. No hardware results yet - continue without them.

Priorities (user 11/17: wider game coverage before any public post; aim = close to a one-stop shop for retro GPUs):
1. Win98 loader + hook DLL (was milestone 3): global SetWindowsHookEx loader, DLL patches in memory DirectDraw
   Flip/Blt (D3D DX5-7 presents through it), Glide grBufferSwap (glide2x/glide3x), then OpenGL wglSwapBuffers/
   SwapBuffers incl. 3dfx MiniGL in the game folder; RDTSC -> lock-free queue -> worker thread -> COM (same protocol,
   source=1 Win98, modes bit 4); "framelog game.exe" launch fallback (CreateProcess suspended + inject). No proxy DLLs,
   no replaced files. Build: MinGW i686 win32 (Ubuntu g++-mingw-w64-i686-win32 = msvcrt; chkimp2-style import check
   for Win98, see priavte LESSONS: no _strtoui64, CreateThread needs a thread-id pointer). Test: priavte
   store-w98qi-86box (86Box PII-450, Voodoo/S3 + DirectX) and store-w98qi-qemu; COM1 -> socat pty -> fllog.py.
   Test apps: write tiny DDraw-flip / D3D / Glide / OpenGL test programs first, then demos (Quake 2 / Forsaken /
   3DMark99 if obtainable as free downloads - list what's needed from the user once).
2. Run metadata: GPU, driver, resolution, depth, CPU in the header/CSV (new 'M' text record, host --label fields).
3. VESA 4F07h hook for DOS (design below), then suites (one batch of timedemos, host logs one CSV per run) and a
   report generator in serial-bench (per-GPU page + side-by-side), and a game coverage list (docs/GAMES.md).
4. DOS Glide research (Voodoo MMIO: in-memory grBufferSwap hook in the loaded glide2x.ovl, or a Voodoo2
   swap-history register - unverified), capture-card analyzer (milestone 4), /RM last.

VESA design (for step 3): a 28-byte real-mode stub in our DOS block (seg+1:0) on the RM INT 10h vector (PM games'
INT 10h is reflected to RM): cmp ax,4F07h / jne chain / test bl,7Dh (00h,02h,80h,82h = set/schedule) / jnz chain /
call far [cs:cb] / chain: jmp far [cs:old]   bytes: 3D 07 4F 75 0A F6 C3 7D 75 05 2E FF 1E 14 00 2E FF 2E 18 00,
cb@20 old@24; cb = _go32_dpmi_allocate_real_mode_callback_retf -> rdtsc + CRTC burst merge + frame_event. VBE 2.0
PM-interface flips on VGA-compatible cards already hit the CRTC trap. Test: Duke ScreenMode = 1 640x480 on 86Box.
/RM: SBEMU qemm.c via JEMM + QPIEMU (SC55JEM.BAT), same handlers.

Restore: DJGPP (curl github.com/andrewwutw/build-djgpp/releases/download/v3.4/djgpp-linux64-gcc1220.tar.bz2 ->
/tmp/dl/djgpp), priavte store-* branches (README table), ROM zip store-personal-1.0.0-beta.130-usb, test games
store-personal (dos/testrig/README.md). apt: qemu-system-x86 zstd mtools socat xvfb xdotool openbox imagemagick
librtmidi6; pip: pyserial matplotlib. One VM rig at a time (2 cores).

## 2026-11-17 night - VESA hook DONE + checked, test3 zip; /RM parked on wip/rm-2026-11-17

Build: release/FRAMELOG-0.1-test3.zip (pack/mkzip.sh -test3; replaces test2). FRAMELOG.TXT: VESA section, /NOVESA,
Duke VESA line, FLIP B, VESA hardware checklist items.
Cost, 86Box PII-450 + SBEMU + SC-55, FLIP 30 s 70 fps flipping via INT 10h 4F07h + MIDI (FLIPARGS="MB 70" perf86.sh):
none / idle / log = spare loops 456.85M / 457.61M / 456.46M (-0.09% = noise), SBDIAG 59% / 0.0% lost / 3.5-3.6 ms
in all three, SC55LOG 0.48x, 1910/1910 frames, 0 drops. VESA stays on by default. Duke VESA with/without A/B not run
(user: only if quick); its 596-frame run is below.
/RM: parked (user 11/17) on wip/rm-2026-11-17 (dos/RM-WIP.md): QPI traps fire from V86 (2282 calls) but OUT 3D4h,AX
loses the data byte (one QPI callback per word, qemm.c passes AL only) -> only half the RMFLIP frames count. Removed
from main (qemm.c not linked; FLSTATE keeps 2 reserved words). RMFLIP.COM (tools/rmflip.asm) stays on main.
Next 3 steps: user's hardware results with test3; then the priorities in the RESUME section above (Win98 hook DLL);
/RM from the wip branch last.


VESA hook (default on, /NOVESA; header modes bit 2): INT 10h 4F07h via RM stub + RMCB (QEMU FLIP B: 836/836 calls,
e2e PASS with SBEMU) AND the VBE 2.0 PM interface (4F0Ah). Correction to the design above: Duke 3D VESA 640x480 on
86Box Voodoo3 never calls 4F07h and writes no CRTC - it takes the PM table (VESADBG log: 4F00, 4F01 x2, 4F02 4101h,
4F0Ah). Now we copy the table to seg+5:0 with a 19-byte thunk in front of SetDisplayStart (IN 3D4h with
EAX=464Cxxxxh -> crtc_trap -> flip; the code is position-independent per VBE 2.0). Duke: 596 frames, median 54.6 ms
(~18 fps), stop=marker, game fine. Stub source dos/tools/vesastub.asm -> dos/vesastub.h (tools/bin2h.py);
make VESADBG=1 = every 4F07h/4F0Ah call as text on the UART (read with cat /tmp/hcom1, not fllog).

## 2026-11-17 late - /3DA mode + ROTT done, waiting for hardware results (test2 zip)

Test build: release/FRAMELOG-0.1-test2.zip (pack/mkzip.sh -test2), replaces test1.
/3DA[:ms] (dos/framelog.c vsync_trap): traps 3DAh; frame = first retrace start the game reads after >= 6 ms away
from 3DAh (one vsync wait = one frame even over 2+ retraces). CRTC trap then only pumps; pump also on every retrace edge.
86Box PII-450 + SBEMU + SC-55:
- FLIP V (render half a frame, wait 2 retraces): 3/5-refresh frames exactly (10% long), 0 lost.
- With MIDI playing, 4 ms re-arm gave ~10% runt double counts (ISR 3.6 ms + trap time mid-wait); 6 ms: none -> default 6.
- Cost (perf86.sh FAST=fast FLIPARGS="MV 35" none log3da): SBDIAG 61% / 0.0% lost both; FLIP frames 395 vs 394;
  3.19M 3DAh traps in 30 s; FLIP spare loops 323M -> 113M (its wait loop is slower: every poll trapped). Opt-in.
- ROTT 1.3 (SOUND.ROT written by game86.sh: Version 13, FXMode 2, MusicMode 8, NumBits 8; 16-bit FX failed on DMA):
  page flips, 1073 frames, ~30 fps demo with regular ~65 ms hitches (not investigated).
- Heretic /3DA: 20 retrace waits in 41 s; Duke ScreenMode 2 /3DA: 65 in 52 s -> these copy-to-screen games neither
  flip nor vsync per frame: no port trap sees them. Options: capture card analyzer (milestone 4) or a memory-watch
  research item (DPMI 0B00h debug watchpoint on A0000h is per-client in HDPMI -> probably needs HDPMI/ring-0 help).

Next 3 steps: hardware results -> fixes; VESA 4F07h hook; /RM (JEMM/QEMM, qemm.c from SBEMU).

## 2026-11-17 evening - pre-hardware checks done, waiting for the user's hardware results

Test build (superseded by test2): FRAMELOG-0.1-test1.zip (pack/mkzip.sh -test1; FRAMELOG.TXT has the hardware checklist).
Tags/releases are refused here (403): the zip on main is the download.
Real games on 86Box PII-450 + SBEMU + SC-55 (dos/testrig/game86.sh, COM1 -> socat pty -> fllog.py):
- FLIP 40 s: 1839/1839 frames through 86Box's real UART timing, 0 junk, stop marker received.
- Duke 3D 1.3D ScreenMode = 0: 2508 frames, 0 lost, gameplay 10-20 ms, level-load gap 7.6 s (/tmp/flgame/duke-mode0.csv).
- Duke ScreenMode = 2 (screen buffered) and Heretic 1.2 (mode 13h copy): NO start-address writes -> 0 frames,
  the host never gets a header (S is read only at flips). These need /3DA (milestone 2). ROTT: needs SOUND.ROT
  (SNDSETUP), not run.
- fllog.py now streams rows, writes stop=marker|host (host = normal for DOS), sends X+S if the game PC was still logging.

## 2026-11-17 - MILESTONE 1 DONE (1a-1d), next: milestone 2

Done: 1a feasibility, 1b FRAMELOG.EXE TSR (dos/framelog.c), 1c host tools (deon81997/serial-bench: fllog.py,
flstats.py, flproto.py + tests), 1d overhead on 86Box PII-450. Not tested yet: real hardware (D810, P5PE-VM),
a real game, a real null-modem cable to a host PC. 3DAh-vs-SC-55 test skipped (3DAh mode = milestone 2).

1d numbers (86Box P3B-F PII-450 dynarec + ES1371, SBEMU + SC-55 mk1 resident, FLIP 30 s 70 fps + MIDI chord changes):
| case | SC55LOG | SBDIAG CPU / lost ticks / longest | FLIP spare loops |
|---|---|---|---|
| none | 0.48x real time | 61% / 0.0% / 3.55-3.61 ms | 578.69M, 578.67M |
| FRAMELOG idle | 0.48x | 61% / 0.0% / 3.47 ms | (not measured) |
| FRAMELOG logging (/AUTO, COM1 115200) | 0.48x | 61% / 0.0% / 3.56-3.61 ms | 576.79M, 576.60M (-0.33..0.36%) |
-> game-visible cost ~0.35% of its spare CPU at 70 fps (4 trapped CRTC writes per flip, ~20 us per flip);
SBEMU/SC-55 unchanged. Under 1%: CRTC logging stays on by default. 1921/1921 frames, 0 lost, 0 record drops.

QEMU e2e (dos/testrig/e2e.sh, COM1 -> TCP -> fllog.py): SBEMU + SC-55 resident, 852/852 frames, median 14.278 ms
at 70 fps (want 14.286); QEMU host stalls make FLIP catch up (runt frames), judge medians there.

Next 3 steps (milestone 2):
1. Real-hardware check list for the user (one list): D810 + P5PE-VM, FRAMELOG after SC55 in AUTOEXEC, null-modem
   to the host, fllog.py + flstats.py with Duke 3D / Doom (PM games). Compare with SBDIAG off/on.
2. /3DA mode (opt-in): trap 3DAh, frame = vsync edge seen by the game; measure vs SC-55 underruns on PII-450.
3. VESA 4F07h hook (INT 10h in PM via DPMI? or the RM vector) + /RM via JEMM/QEMM (qemm.c from SBEMU).
Known limits: only protected-mode games are trapped (HDPMI traps PM only); S/X take effect at the next flip
(no pump without CRTC writes - by design, no IRQ0/INT 1Ch); state found via 0040:00F0 (BIOS ICA) - move to AMIS
INT 2Dh later if a program clashes.

Findings (keep):
- HDPMI calls each client's handler with that client's own CS/DS (BX at install); our wrapper's stack = our DS.
  FLTEST: bad_ds = bad_ss = 0 over 8000+ calls, SBEMU's DSP still answers from the same program.
- OUT 3D4h,AX arrives as TWO byte calls (3D4h, then 3D5h). The 3D5h half's value = the handler's RETURN value
  shifted right 8 -> an OUT handler must return EAX unchanged. Byte calls carry stale EAX upper bits: use AL only.
- Trap cost on 86Box P3B-F PII-450 (dynarec): ~1700-1840 TSC ticks per trapped CRTC write idle,
  3300-4300 while the SC-55 renders (its ISR lands inside). A flip = 2-4 trapped writes -> ~0.1-0.3% CPU at 70 fps.
- SBDIAG with SC-55 + MIDPLAY 30 s: N (no FLTSR) / B (SBEMU then FLTSR) / C (FLTSR then SBEMU) identical:
  59% CPU, 344 int/s, longest 3.1-3.7 ms, 0.0% ticks lost, output 22050 Hz.
- QEMU's AC97 rig renders no audio (SBDIAG output 0 Hz): sound checks only on 86Box.
- Never call uclock() in test tools: it reprograms the PIT, which SBEMU watches. Use RDTSC.

Resume:
- export PATH=/tmp/dl/djgpp/djgpp/bin:$PATH; make -C dos   (DJGPP: curl github.com/andrewwutw/build-djgpp
  releases/download/v3.4/djgpp-linux64-gcc1220.tar.bz2; `gh release download` is 403 for unattached repos)
- VMs: priavte store-dos71 + store-86rig (86Box build). ROM zip: priavte store-personal-1.0.0-beta.130-usb
  (/tmp/sp/store/*.zip; never in this repo). NUKED-SBEMU-MUXED cloned read-only at /home/claude/deon81997/nuked-sbemu-muxed.
- QEMU: dos/testrig/feas.sh ZIP A B C, e2e.sh ZIP plain|sbemu 70 (~1 min). 86Box (B86=/home/claude/86box/src/build/src/86Box):
  feas86.sh ZIP N B C, perf86.sh ZIP none idle log (FAST=fast skips SC55LOG; ~2.5 min/case, ~1 min fast).


Test downloads: /tmp/dl/djgpp (DJGPP gcc 12.2, andrewwutw v3.4).

## Status

| Milestone | State |
|---|---|
| 1a feasibility (2 trap clients under HDPMI32i) | DONE 2026-11-17: feasible (QEMU A/B/C + 86Box N/B/C) |
| 1b DOS TSR | DONE: dos/framelog.c (FRAMELOG.EXE /COM: /AUTO /STATUS) |
| 1c Python host logger | DONE: serial-bench fllog.py / flstats.py |
| 1d overhead measurement | DONE: ~0.35% game CPU at 70 fps, SBEMU/SC-55 unchanged |
