<img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/part-dos.gif" width="110" align="right" alt="DOS">

# FRAMELOG for DOS

FRAMELOG for DOS is a small program that stays in memory and watches the video card. Every time a game shows a new
frame, it writes down the exact time and sends it over the serial port. It draws nothing on the screen, doesn't
patch the game, and doesn't change any files. You load it once and then every game you start gets logged.

## Installing it

FRAMELOG runs inside HDPMI32i, the same DOS extender NUKED SB-EMU uses, so it goes after it in `AUTOEXEC.BAT`:

```
HDPMI32I.EXE -r -x
C:\FRAMELOG\FRAMELOG /COM:1
```

With NUKED SB-EMU, put it after the SC55 line. When it loads it tells you which COM port and baud rate it uses and
how fast it thinks your CPU is.

## Switches

You'll rarely need more than `/COM`, but here's the full list:

| Switch | What it does |
|---|---|
| `/COM:n[,baud]` | Which COM port (1-4) and speed. Default: COM1 at 115200. |
| `/COM:hex[,baud]` | A COM port at an unusual address, e.g. `/COM:2F8`. |
| `/AUTO` | Start logging straight away instead of waiting for the host. |
| `/3DA[:ms]` | For games that never flip pages (see below). Costs some CPU, so it's off by default. |
| `/WATCH[:ms]` | For games that copy each frame to the screen (Heretic, Duke ScreenMode 2, Quake mode 0). Needs FRAMELOG's own `HDPMI32I.EXE` (see below). |
| `/BANK` | For VESA games on older cards that copy each frame in banks instead of flipping (see below). |
| `/NOVESA` | Leave VESA alone. Try this if a VESA game or UNIVBE acts up with FRAMELOG loaded. |
| `/NOMETA` | Don't send the run info (card, resolution, CPU...). |
| `/NOGLIDE` | Leave 3dfx Glide games alone (see "DOS Glide games" below). |
| `/NEXT[:name]`, `/END`, `/WAIT[:s]`, `/QUIT:s` | For batch files, so a test runs with no keys: start the next run (named `name` on the host), end the run, wait until the host logs, and type Esc, Q, Y into the game after `s` seconds (quits Duke 3D). The card test uses them. |
| `/STATUS` | Show what the loaded copy has seen so far: flips, frames, lost frames, bytes sent, bytes from the host, VESA calls, bank switches, run info blocks and so on. It also hints when a game needs `/BANK`. |

## DOS Glide (3dfx) games

3dfx games don't flip pages the normal way, so FRAMELOG hooks Glide's buffer swap instead: every swap is a frame. It
happens in memory while the game loads; nothing on disk is changed. It's on by default.

Start things in this order:

```
C:\HDPMI\HDPMI32I.EXE -r -x
C:\FRAMELOG\FRAMELOG /COM:1
3DFX.BAT                         (or however the game starts)
```

- **Games that load `GLIDE2X.OVL`** (Extreme Assault, Archimedean Dynasty, Redguard) work since test8.
- **Games with Glide built in** work too: Carmageddon since test10, and Tomb Raider 3Dfx and Toshinden 2 3Dfx (the
  older Glide 2.03) since test12. When the game opens an `.EXE` or `.BDD` file, FRAMELOG scans it once for Glide's
  buffer swap and patches it in memory only if it finds exactly one. That takes 0.2-0.3 seconds while the game loads
  and nothing while it runs.
- **"DLL load aborted" under HDPMI32i:** 3dfx's Glide files expect DOS/4GW and stop under HDPMI32i, even without
  FRAMELOG. FRAMELOG fixes this as the game loads. With `/NOGLIDE` (or without FRAMELOG) run such a game with its
  own DOS4GW instead.
- **Check it worked:** `FRAMELOG /STATUS` shows "Glide hook" and "Static Glide" lines. The number of grBufferSwap
  calls should equal the frames logged.
- **The "Static Glide" line** shows the files scanned, how many got the hook, the last error and the scan time. The
  last error codes:

  | Code | Meaning |
  |---|---|
  | 0 | No error |
  | 20 | No Glide buffer swap in that file. That's normal for EXEs without Glide. |
  | 21 | More than one found (not patched) |
  | 22 | File format not known (not patched) |
  | 23 | A relocation sits in the bytes to patch (not patched) |
  | 24 | Read error (not patched) |

  If you see 21-24, the game wasn't hooked: please tell me which game it was. Very old Glide 2.1x builds without
  the Pentium Pro write fence aren't covered yet.
- So far it's only tested with Voodoo Graphics (Voodoo 1) in 86Box. Voodoo2 is untested, and neither of my own test
  machines has a 3dfx card.

## How it spots a frame

<p align="center"><img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/diagram-dos.svg" width="960" alt="How FRAMELOG for DOS turns a page flip into a serial record"></p>

<sub>More diagrams: [[How It Works]].</sub>

Most DOS games draw the next frame into a hidden page of video memory and then tell the card to show that page.
That "show this page now" moment is what FRAMELOG times. Games do it in a few ways, and FRAMELOG catches all of them:

- **Plain VGA and Mode X**: the game writes the new start address to the card (CRTC registers 0Ch/0Dh). This is
  the default and covers games like Duke Nukem 3D and Rise of the Triad. Several writes within half a millisecond
  count as one flip.
- **VESA**: SVGA games ask the VESA BIOS to switch pages, either through INT 10h function 4F07h or through the
  faster VBE 2.0 protected-mode interface. FRAMELOG hands the game a copy of the card's function table with one
  small change: SetDisplayStart notes the time first, then runs the card's own code. That's how Duke Nukem 3D's
  640x480 mode gets logged. This needs about 1.2 KB of DOS memory.
- **Banked VESA** (`/BANK`, since test12): on older VESA cards (VBE 1.2, like the S3 Trio64 and ViRGE, Cirrus and
  Tseng) there's no linear frame buffer, so Duke Nukem 3D at 640x480 copies each frame to the screen in 64 KB
  banks and never flips. With `/BANK`, FRAMELOG counts a frame each time the game's bank switches wrap back to the
  top of the screen. `/STATUS` counts bank switches, so if it shows bank switches but no frames, reboot and load
  FRAMELOG with `/BANK`. On VBE 2.0 and newer cards (Voodoo3, ATI Mach64) the same Duke mode flips normally.
- **Games that never flip** (`/3DA`): some games draw straight onto the visible screen. If they wait for the
  vertical retrace before each frame, `/3DA` counts those waits instead. It's off by default because it slows the
  game's own wait loops down a bit; the frame rate itself stays the same.

A few games copy to the screen without waiting for anything (Heretic, Duke Nukem 3D in ScreenMode 2). There's no
port to trap there, so `/WATCH` (test15) watches the screen memory itself:

- **`/WATCH`** puts 4 CPU write watches (debug registers) on the screen: at the top, 1/4, 1/2 and 3/4 of it. The
  first watched write after a quiet gap (default 4 ms, `/WATCH:ms` to change it), or back at the top of the screen,
  is a frame. FRAMELOG moves the watches at each mode set (VGA 13h, mode X, VESA linear frame buffer or the A0000h
  window). Page flips win: a watched write within 1/4 s of a flip doesn't count, so flipping games log the same.
- **It needs FRAMELOG's `HDPMI32I.EXE`** (in `FRAMELOG\HDPMI`). The stock HDPMI32i swallows every debug trap, so
  the watches can't reach FRAMELOG. FRAMELOG's build is the same HDPMI32i that the SBEMU pack ships, plus one small
  file (`FLWATCH.ASM`, source and licence in `FRAMELOG\HDPMI\README.TXT`). SBEMU and the SC-55 run on it. Load it
  instead of the stock one (`C:\FRAMELOG\HDPMI\HDPMI32I.EXE -r -x`, or copy it over `C:\HDPMI\HDPMI32I.EXE` and
  keep the old one), then `FRAMELOG /COM:1 /WATCH`. For everything else the stock HDPMI32i works the same.
  Without it, `/STATUS` says "/WATCH needs FRAMELOG's HDPMI32I.EXE" and FRAMELOG logs flips as before.
- **Quick check, no typing:** boot to plain MS-DOS (no SC55, no HDPMI), then `CD \FRAMELOG` and `WATCHTST`. In about
  a minute it loads FRAMELOG's HDPMI32i and `FRAMELOG /WATCH`, runs FLIP (page flips) and FLIP C (screen copies) and
  prints PASS or FAIL for each (also in `C:\FLRES\WATCH.TXT`). Logging on the host is optional. Reboot afterwards.
- Tested on QEMU (86Box only honours data watches in a `DEBUGREGS486` build): Heretic `-timedemo demo1` logs 2769
  frames for its 2760 timed tics; Quake 1.06 `+vid_mode 0 +timedemo demo1` logs 973 frames at 43.2 fps where Quake
  itself says 969 frames at 42.9 fps; Duke ScreenMode 2 about 29 fps with none lost; FLIP C logs every copy. Blood
  shareware hangs at start in QEMU with or without FRAMELOG, so it still needs a real PC.
- Cost: 4 debug traps and one FRAMELOG call per frame, about what a page-flip trap costs. It's off by default.
  Without `/WATCH`, FRAMELOG's HDPMI32i logs flips, VESA, `/3DA` and Duke exactly like the stock one.

## Run info

When a log starts, FRAMELOG also tells the host what it's running on, so your CSV files label themselves:

- **gpu**: the name from the card's VESA BIOS, or just "VGA" if there isn't one
- **driver**: the VBE version and the card's software revision
- **res / depth / mode**: the screen mode, including the odd ones like Mode X at 320x240
- **cpu**: the CPU's name and the speed FRAMELOG measured

If the game switches screen modes mid-run, a new block goes out and the CSV gets a `# change@N=...` line at that
frame. Anything you type on the host side (`--gpu`, `--res`, a suite file) wins over what the game PC reports.

## Good to know

- It works with **protected-mode games** (DOS4GW, DJGPP, PMODE/W and friends). Real-mode games aren't logged yet;
  a `/RM` switch is in the works.
- Start and stop happen at the game's **next** frame, because that's when FRAMELOG looks at the serial port.
- Don't share the COM port with SBEMU's `/DBG` or with serial MIDI.

## Does it slow the game down?

Barely. On a Pentium II 450 page-flip logging costs about **0.35%** of the CPU at 70 fps. VESA flips and the run
info cost nothing I could measure. SB-EMU and the SC-55 emulation run exactly as before; FRAMELOG doesn't touch the
timer or the keyboard.

## The FLIP test program

`FLIP.EXE` is a tiny fake game for checking your setup:

```
FLIP seconds fps [long] [M] [B] [K]
```

It flips the screen at a steady rate, and every *long*-th frame (default every 10th) takes twice as long, so you can
see that FRAMELOG catches the hiccups too. `M` plays some MIDI on the MPU-401 at the same time, and `B` uses VESA
flips at 640x480 instead, and `K` draws in banks like Duke Nukem 3D on a VBE 1.2 card (for testing `/BANK`).
