# Quick Start

This gets you from zero to your first frame-time graph. You need two PCs, one cable and about five minutes.

<img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/cable.gif" width="300" align="right" alt="Game PC and host PC joined by a null-modem cable">

## What you need

- **The game PC**: your retro machine, running DOS or Windows 98, with a COM port.
- **The host PC**: anything that runs Python 3 (Windows or Linux), with a COM port or a cheap USB-serial adapter.
- **A null-modem cable.** This is the one gotcha. A normal "straight" serial cable won't work; the send and receive
  wires have to be crossed. If nothing arrives on the host, check the cable first.
- **The zip**: [FRAMELOG-0.1-test13.zip](https://github.com/deon81997/framelog/releases/tag/v0.1-test13). It has a
  `FRAMELOG` folder (DOS), a `WIN98` folder and a `HOST` folder. The modern PC only needs the smaller
  [FRAMELOG-HOST-0.1-test13.zip](https://github.com/deon81997/framelog/releases/download/v0.1-test13/FRAMELOG-HOST-0.1-test13.zip)
  from the same page.

<br clear="right">

## The double-click way (Windows host)

If your host PC runs Windows, you don't have to type commands at all. Since test14 there is one thing to
double-click: **`FRAMELOG HOST.BAT`**. It opens **FRAMELOG Host** in your web browser (a page served by your own PC;
nothing goes on the internet). The first time, it installs the one Python library it needs, and if Python itself is
missing it offers to install that too.

- **Log a run**: the serial port is picked for you (USB adapters first). Type a name, press **Start**, play the game,
  press **Stop** (or let it stop by itself 15 seconds after the last frame). While it logs you see fps, frame times,
  lost frames and a scrolling frame-time graph. The run is saved in `results\` with its stats.
- **Link test**: checks the cable on its own, without FRAMELOG. Handy when nothing arrives (see "Nothing arrives?"
  below).
- **Card test**: the video-card test below, step by step.
- **Batch**: several timedemos back to back, one CSV per run.
- **Results**: every run with its average fps and 1% / 0.1% lows. Tick runs and press **Compare** for their graphs side
  by side, or **Build the Shootout report** for the web pages.
- **Capture**: frame times from a Datapath / VGA capture video.

The old `FLLOG.BAT`, `REPORT.BAT`, `LINKTEST.BAT` and `CARDS.BAT` are still there, in `HOST\command-line\`.

### Testing your own video card (test13)

The card test runs every check from my emulator tests on your own PC, and you never type a command on either side:

1. On the host, double-click **`CARDS.BAT`**. Give it the serial port and a name for the PC once, then pick a part.
2. On the game PC, in MS-DOS mode: `CD \FRAMELOG`, then **`CARDS1`** (part 1). Reboot and run **`CARDS2`** (part 2).
   Run **`CARDS3`** only if CARDS2 tells you to (that's for older cards that draw in banks).
3. In Windows 98: pick part 4 on the host, then double-click **`WIN98\CARDS98.BAT`**.

Since test15 there are no keys to press: start the part on the host first, and the retro PC's batch waits for it, runs
every step and names it for the host by itself. Duke Nukem 3D quits by itself after about a minute (FRAMELOG types
Esc, Q, Y for you; if Duke shows no frames at all it can't, so press them yourself). The reboots between CARDS1,
CARDS2 and CARDS3 stay: those parts load FRAMELOG with different options. Duke's screen mode is set for you and put back afterwards. The CSVs end up in `results\<PC name>\` on the host, and
the retro PC's files in `C:\FLRES`. Send me both folders.

The batch files look for `HDPMI32I.EXE` in the FRAMELOG folder, `C:\HDPMI`, `C:\SC55` or `C:\NUKEDSB`, and for Duke
Nukem 3D in `C:\DUKE3D` (or `CARDS1 D:\GAMES\DUKE3D`). CARDS98 looks for Quake II in `C:\QUAKE2`.

The rest of this page is the same thing by hand, which works on Linux too.

## Step 1: set up the host

Install Python 3, then the two libraries the tools need:

```
pip install pyserial matplotlib
```

Copy the `HOST` folder over and start the logger. It's fine to start it before the game; it just waits.

```
py fllog.py COM3 -o run.csv --label D810
```

On Linux that's `python3 fllog.py /dev/ttyUSB0 -o run.csv --label D810`. On Windows there's also a shortcut,
`LOG.BAT COM3 run.csv D810`.

## Step 2a: a DOS game PC

Copy `FRAMELOG.EXE` to something like `C:\FRAMELOG`, and add this to `AUTOEXEC.BAT`:

```
C:\FRAMELOG\FRAMELOG /COM:1
```

It has to come **after** the `HDPMI32I.EXE -r -x` line (or after the SC55 line if you use NUKED SB-EMU), because
FRAMELOG lives inside HDPMI32i. Reboot and you should see it print its COM port, baud rate and CPU speed.

Want to try it before a real game? Run `FLIP 20 70`. It flips the screen 70 times a second for 20 seconds, so your
log should show a nice flat line at 70 fps.

## Step 2b: a Windows 98 game PC

Copy `FRAMELOG.EXE` and `FLHOOK.DLL` into one folder. Then you have two choices:

- Run `FRAMELOG /COM:1`, then start your games the usual way. Every game that draws something gets logged in
  turn.
- Or let FRAMELOG launch one game for you:

  ```
  FRAMELOG /COM:1 C:\QUAKE2\QUAKE2.EXE +timedemo 1 +demomap q2demo1.dm2
  ```

When you're done, quit FRAMELOG with **Q**, **Esc** or **Ctrl+C** (or `FRAMELOG /STOP` from a batch file).
Please always quit it before you shut down; it puts Windows' DirectDraw tables back the way it found them.

To check the setup, `WIN98\TEST\DDTEST 600 30` should give you 599 frames at 33.3 ms each.

## Step 3: look at the results

Press Ctrl+C on the host when the run is over, then:

```
py flstats.py run.csv --png run.png
```

You get average fps, the 1% and 0.1% lows (the numbers that tell you about stutter), and a frame-time graph. Give it
several CSVs and it compares them. For a whole folder of runs there's an HTML report too:

```
py flreport.py results/ -o report/
```

All of that is explained on **[[Host Tools]]**.

## Nothing arrives?

If `fllog.py` (or `FLLOG.BAT`) says **NO BYTES AT ALL from the game PC**, not one byte crossed the cable, so the
problem is the link, not the game. Check in this order:

1. **The port on the host.** "PORT BUSY" means another program has it open (a terminal, a second logger), so close
   that. "NO SUCH PORT" lists the ports that do exist.
2. **The cable.** It has to be a null-modem cable. A straight cable plus a null-modem adapter works too.
3. **The game PC's COM port.** It must be enabled in the BIOS (COM1 = 3F8). On a Dell D810 the serial port is on
   the dock: dock it before you power on. FRAMELOG says "no UART at 3F8" when there's no port there.
4. **A two-minute test without FRAMELOG.** Double-click `LINKTEST.BAT` on the host, then on the game PC, in plain DOS:

   ```
   MODE COM1:9600,N,8,1
   ECHO HELLO > COM1
   ```

   HELLO on the host means the cable and both ports work. Nothing means the cable, the BIOS or the dock. Try
   `COM2` in case the dock's port is COM2, and then use `FRAMELOG /COM:2`.

If bytes arrive but no frames, the two ends are at different speeds: use the same baud on both
(`FRAMELOG /COM:1,115200` and `fllog.py --baud 115200`, the default). There's more in `HOST.TXT` in the zip.
