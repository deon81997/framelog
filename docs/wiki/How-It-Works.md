# How It Works

This page explains FRAMELOG in pictures, from the big picture down to the bytes on the cable. Each diagram has a
short "what you're looking at" underneath. The other pages go into the details: [[DOS FRAMELOG]],
[[Windows 98 FRAMELOG]], [[Serial Protocol]] and [[Host Tools]].

## The big picture

<p align="center"><img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/diagram-overview.svg" width="960" alt="Game PC with the game, FRAMELOG and its COM port, joined by a serial cable to the host PC running fllog.py, which writes CSVs for flstats.py and flreport.py"></p>

Two PCs and one cable. On the **game PC**, FRAMELOG waits for the moment the game says "show this frame now",
reads the CPU's clock and queues the time. That's all the game pays for. The time goes out of the COM port as a
9-byte record. On the **host PC**, `fllog.py` writes every frame to a CSV, and `flstats.py` and `flreport.py` turn
the CSVs into numbers, graphs and web pages. The host also tells the game PC when to start (`S`) and stop (`X`).

For the few games that never flip pages, a VGA capture card and `flcap.py` can find the frames in the video instead,
and they end up in the same kind of CSV.

## Inside the DOS TSR

<p align="center"><img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/diagram-dos.svg" width="960" alt="The five ways a DOS game shows a frame (CRTC start address, VESA flip, banked VESA, vsync wait, Glide buffer swap) all lead to frame_event, a timestamp ring, pump() and the UART"></p>

A DOS game can show a frame in five ways, and FRAMELOG has a catch for each:

- **VGA and Mode X**: the game writes a new start address to CRTC registers 0Ch/0Dh. An HDPMI32i port trap on
  3D4h/3D5h sees the write.
- **VESA**: INT 10h 4F07h, or the faster VBE 2.0 protected-mode table. FRAMELOG gives the game a copy of that table
  whose SetDisplayStart notes the time first.
- **Banked VESA** (`/BANK`): older VBE 1.2 cards copy each frame in 64 KB banks. A bank switch back to the top of
  the screen is one frame.
- **Vsync waits** (`/3DA`): for games that draw on the visible screen but wait for the retrace first.
- **3dfx Glide**: `grBufferSwap` is hooked in memory as the game loads.

All five call the same function, which reads the TSC and puts the time in a ring. Then `pump()`, still inside the
same trap, turns the times into records and feeds the UART. There's no timer interrupt and no keyboard hook, which is
why FRAMELOG can sit next to NUKED SB-EMU and the SC-55 without getting in their way.

## Inside the Windows 98 hook

<p align="center"><img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/diagram-win98.svg" width="960" alt="FRAMELOG.EXE injects FLHOOK.DLL into the game; hooks on DirectDraw, Direct3D 8/9, Glide and OpenGL pass a frame filter, read RDTSC and fill a shared ring that the loader's worker thread sends to the COM port"></p>

On Windows 98 the work is split in two. **FLHOOK.DLL** goes into the game, either through Windows' own window hooks
or, when FRAMELOG starts the game itself, before the game's first instruction. Inside, it hooks every "present"
call: DirectDraw and Direct3D 5-7 `Flip`/`Blt`/`BltFast`, Direct3D 8/9 `Present`, Glide `grBufferSwap` and OpenGL
`wglSwapBuffers`. A call only counts if it worked, isn't nested inside another hooked call, and comes from the game
being logged. Then the DLL reads the TSC and drops the time into a ring in shared memory.

**FRAMELOG.EXE** owns the COM port. Its worker thread empties the ring and sends the records, and it reads the
host's `S` and `X`. The game never waits on the serial port.

## What a frame time is

<p align="center"><img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/diagram-timing.svg" width="960" alt="Timeline: after the host sends S, the first flip is the start line B, every later flip is a frame whose time is the gap to the one before; a long gap is a stutter; the host's X ends the log with E"></p>

A frame time is the gap between two "show it now" moments, in CPU clock ticks. After the host sends `S`, the next
flip is the start line (`B`), not a frame. Each flip after it is a frame, so N flips give N-1 frame times. The
`H` header tells the host how fast the clock runs, and that turns ticks into milliseconds.

On DOS, a game usually writes the start address as two port writes (0Ch, then 0Dh). Writes less than half a
millisecond apart count as one flip, timed at the first write.

Keeping every single frame time is the whole point. One long gap in a sea of short ones is a stutter you can feel,
and it's what the 1% and 0.1% lows on [[Host Tools]] measure.

## On the wire

<p align="center"><img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/diagram-protocol.svg" width="960" alt="Record layout A5h, type, payload, checksum; a 9-byte F record; the record types H M B F G D E; and a log session: S, H, M, B, F..., D, M, F..., X, E"></p>

Every record starts with `A5h` and a type letter, has a payload whose size depends on the type, and ends with a
checksum. If a byte gets garbled, the host scans for the next `A5h` whose checksum adds up and carries on. A frame
is 9 bytes, so 115200 baud has room for 1280 frames a second. The full byte-by-byte description is on
[[Serial Protocol]].

## On the host

<p align="center"><img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/diagram-host.svg" width="960" alt="Serial bytes go through flproto.py and fllog.py into one CSV per run; flstats.py and flreport.py read the CSVs; flcap.py makes the same CSV from captured video"></p>

`flproto.py` decodes the records and `fllog.py` writes them to CSVs: one per run, or one per timedemo with
`--suite`. The CSV is the hand-off point. Everything after it (`flstats.py`, `flreport.py`, your spreadsheet) just
reads files, and `flcap.py` writes the same format from captured video. See [[Host Tools]] for every option.

<sub>The diagrams are drawn by `docs/diagrams/make_diagrams.py`. Change the text there and run it again to update
them.</sub>
