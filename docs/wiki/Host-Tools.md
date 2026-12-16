# Host Tools

<img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/scope.gif" width="300" align="right" alt="A frame-time graph scrolling by">

The host is the second PC at the other end of the cable. It does everything the game PC shouldn't have to: saving
the frames, crunching the numbers and drawing the graphs. The tools are small Python scripts from
serial-bench, and a copy ships in the zip's `HOST` folder.

**The easy way (since test14):** double-click `FRAMELOG HOST.BAT` in the `HOST` folder. Every tool on this page is
in one browser page there, with buttons instead of commands: log a run with a live graph, test the cable, run the
video-card test, run a batch, compare runs, build the report, analyse a capture. It finds the serial port for you,
and the only library it needs (pyserial) it installs by itself. The page is served by your own PC only.

The rest of this page is the command line, which still works as a backup. The scripts are in `HOST\app\`. You need
Python 3 and pyserial (matplotlib only for `flstats.py --png`):

```
pip install pyserial matplotlib
```

<br clear="right">

<p align="center"><img src="https://raw.githubusercontent.com/deon81997/framelog/main/docs/90s/diagram-host.svg" width="960" alt="The host tools, from serial bytes to CSVs, stats and reports"></p>

## fllog.py: recording

This is the one you'll use every time. It tells the game PC to start, writes every frame to a CSV file, and tells it
to stop when you press Ctrl+C.

```
fllog.py COM3 -o run.csv --label D810
```

The port can be `COM3`, `/dev/ttyUSB0`, or even a network address like `socket://127.0.0.1:4555` if your "game PC"
is an emulator.

While it records (since test9) it shows one status line that updates every second: frames so far, fps over the last
second and since the start, the slowest recent frame and any lost frames. It also tells you when the game PC is
connected but hasn't drawn anything yet. `--no-live` turns the line off; the CSV is the same either way. On Windows,
FRAMELOG Host (`FRAMELOG HOST.BAT`) does the same with buttons and a live graph.

### When nothing arrives (since test11)

`fllog.py` tells you plainly what's wrong with the link instead of leaving you with an empty CSV:

| It says | What it means |
|---|---|
| **PORT BUSY** | Another program has the COM port open (a terminal, a second logger). Close it. |
| **NO SUCH PORT** | That port doesn't exist; it lists the ones that do. |
| **NO BYTES AT ALL from the game PC** | Not one byte came over the cable: check the cable, the game PC's BIOS or the dock. It's not the game. The empty CSV is deleted. |
| Bytes came but no FRAMELOG frame | The two ends use different baud rates. |

If no byte arrives for 15 seconds while it waits, it says so on the live line too. `FLLOG.BAT` reacts to each of these
(exit codes 2, 3 and 1).

To test the cable on its own, double-click **`LINKTEST.BAT`** (or run `fllog.py COM3 --raw --baud 9600`): it prints
every byte it receives. Then on the game PC, in plain DOS, type `MODE COM1:9600,N,8,1` and `ECHO HELLO > COM1`. HELLO
on the host means the cable and both ports work. `HOST.TXT` in the zip has the whole "No bytes" checklist, and
[[Quick Start]] has the short version.

### The video-card test (since test13)

`CARDS.BAT` drives the card test from the host: you give it the port and the PC's name once, then pick a part (1-3
for DOS, 4 for Windows 98). Each step on the retro PC is logged to its own CSV in `results\<PC name>\`. The steps
are on [[Quick Start]].

### Labelling your runs

Each CSV starts with a few `# key=value` lines describing the run. The game PC fills most of them in by itself (card,
resolution, CPU...), but you can add or override anything:

```
fllog.py COM3 -o duke.csv --gpu "Voodoo3 3000" --res 640x480 --game "Duke3D" --notes "fresh boot"
```

There's also `--driver`, `--depth`, `--cpu`, and `--meta file.ini` for keeping the same labels in a file. If you and
the game PC disagree, your value wins and the game PC's is kept alongside as `pc_res` and so on.

### Benchmark suites

Running ten timedemos one after another? Write them down in a small INI file and let `fllog.py` split the stream
into one CSV per game:

```ini
[suite]
name = d810-dos
gap = 5
min_frames = 30
gpu = ATI Mobility Radeon X300
cpu = Pentium M 2 GHz

[duke]
game = Duke3D 1.3D attract
res = 320x200
depth = 8

[rott]
game = ROTT 1.3 attract
res = 320x200
depth = 8
```

```
fllog.py COM3 --suite suite.ini -o results/ --report report/
```

A run ends when the game exits, or after `gap` seconds without frames. Tiny fragments (fewer than `min_frames`) are
thrown away, like a menu you flicked through. Files are named `game-gpu-res.csv`, and with `--report` you get the
HTML pages as soon as the suite finishes.

## flstats.py: the numbers

```
flstats.py run.csv --png run.png
```

For each run you get the frame count, the length, the average fps, the shortest and longest frames, and the **1% and
0.1% lows**. Those lows are the frame rate of the slowest 1% and 0.1% of frames, and they're the best single
numbers for "does it stutter?". The PNG shows every frame's time, so the hitches jump right out.

Give it several CSVs and they're compared on one graph. `--group-by gpu` pools runs per card, `--where game=Duke3D`
filters, and `--skip 5` ignores the first five seconds (loading screens).

## flreport.py: the Retro GPU Shootout

```
flreport.py results/ -o report/
```

Point it at a folder of CSVs and it builds a little 90s-style website you can open offline:

- `index.html`: a summary table per graphics card (CPU, driver, games, average fps, wins) and the list of games.
- `game-<name>.html`: one page per game with every card and CPU it ran on: average, 1% low and 0.1% low bars,
  the frame times of all of them on top of each other, percentile curves, a ranked table and the run notes.
- `gpu-<name>.html`: one card's games, with its place in each game's shootout.
- `run-<name>.html`: one run in detail: every metadata line, the stats, frame times, percentiles, a histogram
  and the CSV itself.
- `shootout.csv` and `shootout.json`: every run with its metadata and stats, for a spreadsheet or a script.

Add `--3d` for 90s-magazine 3D charts too: 3D columns and a frame-time "waterfall" on every game page, and all
games x all cards as 3D columns on `compare.html`. They sit next to the flat charts, which are easier to read exactly.

If older CSVs lack a label, fill it in with `--default gpu="S3 Trio64"`.

## flcap.py: when the game can't be trapped

Some DOS games draw straight onto the visible screen without ever flipping, and nothing on the game PC can see
those frames. For them there's `flcap.py`: record the VGA output with a capture card, and it works out the frame
times from the video itself. It finds tear lines, repeated frames and "runts" (frames that only showed for a
sliver of the screen).

```
flcap.py capture.avi -o run.csv --fps 70.086
```

The CSV it writes looks just like the others, so flstats and flreport work on it too. If you also logged the same
run over serial, `--serial run.csv` lines the two up. It needs `pip install opencv-python numpy`.

## Under the hood

`flproto.py` speaks the wire format, including the run-info records, and recovers if line noise garbles a byte
(see [[Serial Protocol]]). The tools have their own tests: `python3 -m unittest discover -s tests`. To play with the
reports without any hardware, `python3 tests/synth.py /tmp/syn` makes some fake runs (Voodoo 1/2/3, Radeon X300,
GeForce 6800 look-alikes), and `tests/fixtures/86box-v3/` has real Quake II runs from 86Box.
