# Changelog

Every build so far is a test build. They're on the [releases page](https://github.com/deon81997/framelog/releases),
and each zip has the DOS, Windows 98 and host parts together.

## test15 (not released yet, branch build)

**`/WATCH`: frames for games that copy to the screen.** Heretic, Duke Nukem 3D in ScreenMode 2 and other games that
never flip pages can now be logged: `FRAMELOG /WATCH` puts CPU write watches on the screen, and the first write of
each frame is the timestamp. It needs the `HDPMI32I.EXE` in the new `FRAMELOG\HDPMI` folder: the SBEMU pack's
HDPMI32i plus a small FRAMELOG addition (source, diff and licence included). SBEMU and the SC-55 run on it; for
everything else the stock HDPMI32i is the same. Tested in QEMU so far; real hardware wanted. See [[DOS FRAMELOG]].

**No more keys in the tests.** `WATCHTST` checks `/WATCH` in about a minute and prints PASS or FAIL. The card test
(CARDS1/2/3) no longer waits for a key at each step: start the part on the host, then the batch; every step is named and
logged by itself, and Duke quits by itself (`FRAMELOG /NEXT`, `/WAIT`, `/QUIT`, `/END`).

## test14 (December 16, 2026)

**FRAMELOG Host: no more command lines on the host PC.** Double-click `FRAMELOG HOST.BAT` and every host tool opens in
one browser page: log a run (the serial port is found for you, live fps and a frame-time graph, Stop button, or it
stops by itself after the last frame), the cable test, the video-card test step by step (with a Skip button), batches
of timedemos, a Results list with stats, side-by-side comparison graphs and the Shootout report, and the capture
analyzer. It installs pyserial by itself and offers to install Python when it's missing. The command-line tools and
the old BATs still work (in `HOST\app\` and `HOST\command-line\`). Host files only: the DOS and Windows 98 parts are
test13's, unchanged.

## test13 (November 23, 2026)

**Test your own video card without typing.** On the host, double-click `CARDS.BAT`. On the retro PC run `CARDS1`,
`CARDS2` (and `CARDS3` if it asks) in DOS, and double-click `WIN98\CARDS98.BAT` in Windows 98. Each step waits for a
key press, Duke Nukem 3D's screen mode is set for you and put back afterwards, and the CSVs and logs land in one
folder per PC. The steps are on [[Quick Start]]. `FRAMELOG.EXE` itself is the same as in test12.

## test12 (November 23, 2026)

**Tested on seven video cards, and banked VESA games log now.** FLIP, VESA flips, Duke Nukem 3D and Windows 98
(DirectDraw, Direct3D, OpenGL and Quake II) ran on 86Box with a Cirrus, an S3 Trio64 and ViRGE, a Tseng ET4000, a
Matrox Mystique, an ATI Mach64 and a Voodoo3. No frames were lost anywhere, Quake II stayed within 0.3% of its own
fps, and every CSV named the right card. The results are on [[Game Coverage]].

On older VESA cards (VBE 1.2: S3, Cirrus, Tseng) Duke Nukem 3D at 640x480 doesn't flip pages. It copies each frame
to the screen in 64 KB banks. The new `FRAMELOG /BANK` counts a frame each time the game's bank switches wrap back to
the top of the screen, and `/STATUS` now counts bank switches, so it tells you when you need `/BANK`.

This build's FRAMELOG.EXE also finds **Glide 2.03**, the older Glide that the Tomb Raider 3Dfx and Battle Arena
Toshinden 2 3Dfx demos have built in. On 86Box's Voodoo Graphics every buffer swap was logged with none lost: Tomb
Raider ran at about 30 fps and Toshinden 2's fights at about 51 fps.

## test11 (November 23, 2026)

**Clear answers when the serial link is dead.** `FLLOG.BAT` now tells three problems apart: "PORT BUSY" (another
program has the COM port), "NO SUCH PORT", and "NO BYTES AT ALL from the game PC" (the cable, the BIOS or the dock,
not the game). Before, you got a Python error or an empty CSV. Bytes without frames means the two ends use different
baud rates. The new `LINKTEST.BAT` listens at 9600 baud while the game PC types `MODE COM1:9600,N,8,1` and
`ECHO HELLO > COM1`: HELLO on screen means the cable and ports work. `HOST.TXT` has a "No bytes" checklist. Only
the host files changed; the DOS and Windows 98 files are test10's.

## test10 (November 18, 2026)

**Games with Glide built in.** Some 3dfx games don't load `GLIDE2X.OVL`; Glide is linked straight into the game,
like Carmageddon. FRAMELOG now scans the game's own files once while it loads, finds Glide's buffer swap and hooks
it in memory (the files on disk aren't changed). Carmageddon logged every one of 6887 swaps, with the race at 41-52
fps. The scan takes about a third of a second at load and costs nothing while you play. `/STATUS` has a new "Static
Glide" line.

## test9 (November 18, 2026)

**A live status line in the host logger.** While it records, `fllog.py` now shows one line that updates every
second: frames so far, fps over the last second and since the start, the slowest recent frame and any lost frames.
It also tells you when the game PC is connected but hasn't drawn yet. `--no-live` turns it off. The CSV files don't
change.

Every release now also comes with a separate **FRAMELOG-HOST** zip with just the host tools, including
double-click `FLLOG.BAT` and `REPORT.BAT`.

## test8 (November 18, 2026)

**DOS Glide games.** FRAMELOG for DOS now logs 3dfx games that load Glide from `GLIDE2X.OVL`: every buffer swap is
a frame. Tested on 86Box's Voodoo Graphics: the Extreme Assault and Archimedean Dynasty demos logged every swap with
none lost, and the Redguard demo logged too. Cost: under 0.1% of the CPU.

These games stop with "DLL load aborted" under HDPMI32i, even without FRAMELOG. FRAMELOG fixes that while the game
loads, so they run with HDPMI32i (and NUKED SB-EMU) after all. `/NOGLIDE` turns the Glide hook off.

## test7 (November 18, 2026)

**Every 3dfx card in Windows 98.** Tested on 86Box's Voodoo Graphics, Voodoo2, Voodoo Banshee and Voodoo3: Quake II
(MiniGL and OpenGL), Incoming and Unreal Tournament all matched their own fps counters. Three Windows 98 fixes came
out of it: the first DirectDraw game after a reboot sometimes lost its GPU name, Voodoo cards are now told apart
correctly, and a program that switches from one way of drawing to another gets fresh run info.

## test6 (November 17, 2026)

**Quake II's software renderer is logged now.** It turned out Quake II never flips pages in its software mode. It
copies each finished frame to the screen with DirectDraw's `BltFast`, which FRAMELOG wasn't watching. Now it is, and
Quake II scores the same 39.9 fps with and without FRAMELOG.

Also new: a `fast` mode for the DDTEST test program that draws the same way, and `/LOG` now shows how many Flip, Blt
and BltFast calls each program made. The DOS part didn't change.

## test5 (November 17, 2026)

**Direct3D 8 and 9.** FRAMELOG catches `Present` in DirectX 8 and 9 games. This is also the first build tested
against real games on an emulated Voodoo3: Quake II in OpenGL came within 1% of its own fps, and Forsaken within 0.5%.

## test4 (November 17, 2026)

**Windows 98!** The first Windows build, with DirectDraw, Direct3D 5-7, Glide 2 and 3, and OpenGL, plus a mode where
FRAMELOG launches the game itself. The DOS version learned to send run info (card, driver, resolution, CPU), so CSV
files label themselves. The HTML report tool joined the zip.

## test3

**VESA games.** Page flips through the VESA BIOS, including the fast VBE 2.0 protected-mode interface that Duke
Nukem 3D uses at 640x480. On by default; `/NOVESA` turns it off.

## test2

**Games that never flip.** The `/3DA` switch counts vertical-retrace waits instead, for games that copy to the
screen but wait for vsync first.

## test1

**The first package.** The DOS program that times page flips and sends them over serial, the FLIP test game, the host
logger and stats tool, and the first guide.
