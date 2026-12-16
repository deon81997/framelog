# Known Issues and Roadmap

<img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/construction.gif" width="200" align="right" alt="Under construction">

FRAMELOG is still a test build, so here's what doesn't work yet and what's coming.

<br clear="right">

## Known issues

**Nothing tested on real hardware yet.** Every result so far comes from 86Box and QEMU. That's the very next step;
see the [[Hardware Test Checklist]].

**3DMark99 crashes on 86Box's Voodoo3.** It shows garbage, then crashes the emulator or freezes Windows, with or
without FRAMELOG. On the emulated Voodoo2 and Banshee it runs to the end, so it's the emulator's Voodoo3. Per-test
numbers still need a real PC.

**Real-mode DOS games aren't logged.** FRAMELOG works with protected-mode games (DOS4GW, DJGPP, PMODE/W...). Real-mode
support (`/RM`) is on hold until the bigger jobs are done. The tricky part: the layer that traps a real-mode game's port writes currently
loses half of a 16-bit write, so half the page flips go missing.

**Copy-to-screen games need `/WATCH` and FRAMELOG's HDPMI32i.** Heretic and Duke Nukem 3D in ScreenMode 2 copy each
frame straight to the screen without flipping or waiting for anything. Since test15, `/WATCH` sees those copies with
CPU write watches, but only with the `HDPMI32I.EXE` from `FRAMELOG\HDPMI` (the stock one swallows the debug traps).
Not yet checked on real hardware; real-mode games (no HDPMI) and games that use the debug registers themselves are
out. A VGA capture card plus `flcap.py` still works for anything.

**Rise of the Triad shows regular ~65 ms hitches.** They might be real or might be the emulator; not explained
yet.

**DOS Glide is only tested on an emulated Voodoo 1.** Voodoo2 Glide files haven't been tried, and a few very old
Glide 2.1x builds aren't recognised yet. If `/STATUS` shows a "last error" of 21-24 on the Static Glide line,
please tell me the game.

**The very last frame of a DOS Glide run can be missing from the CSV.** It waits in FRAMELOG's buffer until the
next event that never comes. One frame out of thousands; a fix is planned.

**Some games hang in 86Box on certain cards, with or without FRAMELOG:** Expendable on Voodoo 1, Incoming in
`-primary` mode on Voodoo3, and Duke Nukem 3D's 640x480 mode on the Matrox Mystique (it stops at the title screen).
Emulator problems, not FRAMELOG's.

**Duke Nukem 3D at 640x480 on older VESA cards needs `/BANK`.** On VBE 1.2 cards (S3, Cirrus, Tseng) Duke copies each
frame in banks instead of flipping. Load FRAMELOG with `/BANK` for those; `/STATUS` tells you when (since test12).

**Direct3D 9 on a Voodoo3** fails with the 1.02.18 driver, because that driver is too old for D3D9. Direct3D 8
works.

**Killing FRAMELOG with End Task** while a DirectDraw game runs leaves things half-hooked. Quit the game before you
start FRAMELOG again.

Fixed in test6: Quake II's software renderer used to log nothing. It turned out to put frames on screen with
DirectDraw's `BltFast`, which FRAMELOG didn't watch yet. Fixed in test12: Tomb Raider 3Dfx and Toshinden 2 3Dfx (built-in
Glide 2.03) weren't found.

## What's next

1. **Real hardware results** from the D810 and the P5PE-VM, DOS and Windows 98. The card test (test13) makes these
   runs quick.
2. **3DMark99 on real hardware.**
3. **DOS Glide on a real Voodoo 1 / Voodoo2 PC** (done in 86Box since test8, test10 and test12), and **real-mode
   games** (`/RM`).
4. **A real VGA capture** for the capture analyzer (`flcap.py`: tear lines, runt and dropped frames), for the games
   no trap can see.
5. **Logging to a file on the game PC** (no second PC needed), and later over the network.
