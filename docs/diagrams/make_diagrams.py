#!/usr/bin/env python3
"""Draw the "How FRAMELOG works" diagrams as SVG files in docs/90s/.

    python3 docs/diagrams/make_diagrams.py

Plain Python, no packages. The SVGs use the site's 90s colours (navy page, yellow headings,
cyan / green / pink accents) and only common fonts, so they look the same on the GitHub wiki,
the README and the GitHub Pages guide. Edit the text here and run the script again.
"""
import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "90s")

SANS = "Verdana, Tahoma, 'DejaVu Sans', 'Bitstream Vera Sans', Arial, sans-serif"
MONO = "'Courier New', Courier, 'DejaVu Sans Mono', 'Liberation Mono', monospace"

BG, PANEL, TEXT, DIM = "#000033", "#00004d", "#f2f2d0", "#b8b8a0"
YEL, PINK, CYAN, GREEN, ORANGE, GREY, LAV = "#ffff00", "#ff66ff", "#66ffff", "#66ff66", "#ffaa33", "#c0c0c0", "#aaaaff"
CODE = "#99ff99"
COLORS = [YEL, PINK, CYAN, GREEN, ORANGE, GREY, LAV]


class SVG:
    def __init__(self, w, h, title, sub=None):
        self.w, self.h, self.parts = w, h, []
        self.title = title
        defs = []
        for c in COLORS:
            n = c[1:]
            defs.append('<marker id="a%s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                        'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>' % (n, c))
        self.parts.append('<defs>%s</defs>' % "".join(defs))
        self.parts.append('<rect x="0" y="0" width="%d" height="%d" fill="%s"/>' % (w, h, BG))
        self.parts.append('<rect x="4" y="4" width="%d" height="%d" fill="none" stroke="%s" stroke-width="3"/>'
                          % (w - 8, h - 8, GREY))
        self.parts.append('<rect x="9" y="9" width="%d" height="%d" fill="none" stroke="#606060" stroke-width="1.5"/>'
                          % (w - 18, h - 18))
        self.text(w / 2 + 2, 44, title, 26, PINK, bold=True, anchor="middle")
        self.text(w / 2, 42, title, 26, YEL, bold=True, anchor="middle")
        if sub:
            self.text(w / 2, 68, sub, 14, "#ccffcc", italic=True, anchor="middle")

    def raw(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=13, fill=TEXT, bold=False, italic=False, anchor="start", mono=False):
        self.parts.append('<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" fill="%s"%s%s text-anchor="%s">%s</text>'
                          % (x, y, MONO if mono else SANS, size, fill, ' font-weight="bold"' if bold else "",
                             ' font-style="italic"' if italic else "", anchor, escape(s)))

    def lines(self, x, y, items, size=13, gap=None, anchor="start"):
        """items: strings; a leading '`' = code colour + mono, a leading '!' = dim italic."""
        gap = gap or size + 5
        for s in items:
            if s.startswith("`"):
                self.text(x, y, s[1:], size, CODE, mono=True, anchor=anchor)
            elif s.startswith("!"):
                self.text(x, y, s[1:], size - 1, DIM, italic=True, anchor=anchor)
            elif s.startswith("*"):
                self.text(x, y, s[1:], size, YEL, bold=True, anchor=anchor)
            else:
                self.text(x, y, s, size, TEXT, anchor=anchor)
            y += gap
        return y

    def box(self, x, y, w, h, color, head=None, body=(), size=13, dashed=False, fill=PANEL, center=False):
        self.parts.append('<rect x="%d" y="%d" width="%d" height="%d" rx="6" fill="%s" stroke="%s" stroke-width="2"%s/>'
                          % (x, y, w, h, fill, color, ' stroke-dasharray="7 5"' if dashed else ""))
        ty = y
        if head:
            self.parts.append('<rect x="%d" y="%d" width="%d" height="24" rx="6" fill="%s"/>'
                              '<rect x="%d" y="%d" width="%d" height="8" fill="%s"/>'
                              % (x, y, w, color, x, y + 16, w, color))
            self.text(x + w / 2, y + 17, head, 14, "#000022", bold=True, anchor="middle")
            ty = y + 24
        if body:
            if center:
                self.lines(x + w / 2, ty + 20, body, size, anchor="middle")
            else:
                self.lines(x + 12, ty + 20, body, size)

    def group(self, x, y, w, h, color, label):
        self.parts.append('<rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="none" stroke="%s" '
                          'stroke-width="2" stroke-dasharray="10 6"/>' % (x, y, w, h, color))
        tw = len(label) * 8.6 + 20
        self.parts.append('<rect x="%d" y="%d" width="%d" height="22" fill="%s"/>' % (x + 16, y - 11, tw, BG))
        self.text(x + 26, y + 5, label, 14, color, bold=True)

    def arrow(self, pts, color=YEL, label=None, lx=None, ly=None, width=2.5, both=False, dashed=False, lsize=12,
              lanchor="middle"):
        d = "M" + " L".join("%.1f,%.1f" % p for p in pts)
        m = 'marker-end="url(#a%s)"' % color[1:]
        if both:
            m += ' marker-start="url(#a%s)"' % color[1:]
        self.parts.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" %s%s/>'
                          % (d, color, width, m, ' stroke-dasharray="6 4"' if dashed else ""))
        if label:
            if lx is None:
                (x1, y1), (x2, y2) = pts[0], pts[-1]
                lx, ly = (x1 + x2) / 2, (y1 + y2) / 2
            for i, s in enumerate(label if isinstance(label, (list, tuple)) else [label]):
                tw = len(s) * lsize * 0.6 + 8
                bx = lx - tw / 2 if lanchor == "middle" else lx - 4
                self.parts.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%d" fill="%s"/>'
                                  % (bx, ly - lsize + i * (lsize + 4) - 1, tw, lsize + 5, BG))
                self.text(lx, ly + i * (lsize + 4), s, lsize, color, anchor=lanchor)

    def save(self, name):
        s = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" '
             'aria-label="%s">\n<title>%s</title>\n%s\n</svg>\n'
             % (self.w, self.h, self.w, self.h, escape(self.title), escape(self.title), "\n".join(self.parts)))
        with open(os.path.join(OUT, name), "w") as f:
            f.write(s)
        print("wrote", name)


# ---------------------------------------------------------------------------------------------------------------
def overview():
    s = SVG(960, 600, "How FRAMELOG works: the big picture",
            "The game PC only notes the time of each frame. The host PC does everything else.")
    s.group(24, 96, 330, 430, GREEN, "GAME PC (the retro machine)")
    s.box(48, 122, 282, 92, GREY, "Your game", ["draws the next frame out of sight,", "then says \"show it now\"",
                                                "`flip / swap / present"])
    s.arrow([(189, 214), (189, 248)], GREEN, "the \"show it now\" moment", 189, 236, lsize=11)
    s.box(48, 250, 282, 150, GREEN, "FRAMELOG", ["*DOS: TSR under HDPMI32i", "*Win98: FLHOOK.DLL in the game",
                                                 "reads the CPU clock (RDTSC)", "and queues the time. That's all",
                                                 "the game pays for: < 1% CPU", "!no overlay, no disk, no patched files"])
    s.arrow([(189, 400), (189, 430)], GREEN)
    s.box(48, 432, 282, 74, YEL, "COM port (UART)", ["9 bytes per frame on the wire", "115200 baud = up to 1280 fps"])

    # cable
    s.arrow([(330, 470), (586, 470)], YEL, None, width=5)
    s.text(458, 458, "frame records  >>>", 13, YEL, bold=True, anchor="middle")
    s.arrow([(586, 492), (330, 492)], CYAN, None, width=2)
    s.text(458, 512, "<<<  S = start, X = stop", 13, CYAN, bold=True, anchor="middle")
    s.text(458, 436, "null-modem serial cable", 13, TEXT, italic=True, anchor="middle")

    s.group(606, 96, 330, 430, PINK, "HOST PC (any modern PC)")
    s.box(630, 432, 282, 74, PINK, "fllog.py", ["records + live fps line,", "one CSV per run"])
    s.arrow([(771, 432), (771, 402)], PINK)
    s.box(630, 324, 282, 76, GREY, "run.csv", ["one row per frame (ms)", "+ run info: gpu, res, cpu, game"])
    s.arrow([(700, 324), (700, 296)], PINK)
    s.arrow([(842, 324), (842, 296)], PINK)
    s.box(630, 192, 136, 102, CYAN, "flstats.py", ["avg fps,", "1% / 0.1% lows,", "frame-time PNG"], size=12)
    s.box(776, 192, 136, 102, CYAN, "flreport.py", ["HTML \"Retro", "GPU Shootout\"", "pages"], size=12)
    s.lines(771, 128, ["!saving, stats, graphs and reports", "!all happen here, never on the", "!game PC"],
            13, anchor="middle")

    # capture path
    s.box(24, 542, 912, 42, ORANGE, None, [], dashed=True, fill=BG)
    s.text(40, 568, "Optional for games that never flip:", 13, ORANGE, bold=True)
    s.text(320, 568, "VGA out -> capture card -> flcap.py finds each new frame in the video -> the same CSV",
           13, TEXT)
    s.save("diagram-overview.svg")


def dos():
    s = SVG(960, 800, "FRAMELOG for DOS: inside the TSR",
            "Five ways a DOS game can show a frame. Each one ends in the same place: a timestamp.")
    s.box(330, 88, 300, 48, GREY, None, [], fill=PANEL)
    s.text(480, 118, "DOS game (protected mode)", 15, TEXT, bold=True, anchor="middle")
    xs = [20, 208, 396, 584, 772]
    w = 168
    heads = ["VGA / Mode X", "VESA flip", "Banked VESA", "Vsync wait", "3dfx Glide"]
    tags = ["always on", "always on", "/BANK", "/3DA", "always on"]
    bodies = [
        ["`OUT 3D4h / 3D5h", "CRTC regs 0Ch/0Dh", "(start address)", "", "caught by an", "HDPMI port trap"],
        ["`INT 10h 4F07h", "or the VBE 2.0", "protected-mode", "table: a copy whose", "SetDisplayStart", "notes the time first"],
        ["`INT 10h 4F05h", "VBE 1.2 cards copy", "in 64 KB banks;", "bank wraps back to", "the top = 1 frame", "!Duke3D 640x480 on S3"],
        ["`IN 3DAh trap", "first retrace start", "after >= 6 ms away", "from 3DAh = one", "vsync wait = 1 frame", "!games that never flip"],
        ["`grBufferSwap", "hooked in memory:", "GLIDE2X.OVL at load,", "or a one-time scan", "of the .EXE / .BDD", "!disk files untouched"],
    ]
    cols = [CYAN, CYAN, LAV, LAV, ORANGE]
    for i, x in enumerate(xs):
        s.arrow([(480, 136), (x + w / 2, 160)], GREY, width=1.5)
        s.box(x, 162, w, 150, cols[i], heads[i], bodies[i], size=12)
        s.text(x + w / 2, 334, tags[i], 12, cols[i], bold=True, anchor="middle")
        s.arrow([(x + w / 2, 342), (480, 398)], cols[i], width=1.8)

    s.box(250, 400, 460, 70, GREEN, "frame_event(now)", ["RDTSC timestamp; start-address writes < 0.5 ms",
                                                         "apart are one flip, timed at the first write"], size=12)
    s.arrow([(480, 470), (480, 494)], GREEN)
    s.box(250, 496, 460, 46, GREEN, None, [], fill=PANEL)
    s.text(480, 516, "timestamp ring", 14, GREEN, bold=True, anchor="middle")
    s.text(480, 533, "(a lost slot is counted and sent as a D record)", 11, DIM, italic=True, anchor="middle")
    s.arrow([(480, 542), (480, 566)], GREEN)
    s.box(250, 568, 460, 120, GREEN, "pump()  - runs inside the trap itself",
          ["no timer, no IRQ0, no extra interrupt", "reads one host byte: S starts, X stops",
           "turns timestamps into F records (delta in TSC ticks)", "adds H header, M run info, B begin, D lost, E end"],
          size=12)
    s.arrow([(480, 688), (480, 712)], YEL)
    s.box(250, 714, 460, 56, YEL, None, [])
    s.text(480, 736, "UART ring -> COM port FIFO", 14, YEL, bold=True, anchor="middle")
    s.text(480, 755, "one FIFO load per flip -> cable -> host PC", 12, TEXT, anchor="middle")

    s.box(20, 400, 212, 370, PINK, "Next to SB-EMU", ["SB-EMU traps:", "!sound, PIC, joystick,", "!keyboard 60h, speaker",
                                                      "", "FRAMELOG traps:", "!VGA 3D4h/3D5h (+3DAh)", "",
                                                      "never touches the PIT,", "IRQ0, INT 1Ch or the", "keyboard",
                                                      "", "own COM port (not", "SB-EMU's /DBG or MIDI)"], size=12)
    s.box(728, 400, 212, 370, CYAN, "Load order", ["`HDPMI32I -r -x", "!DOS extender", "", "`SBEMU ... (+ SC-55)",
                                                   "!optional", "", "`FRAMELOG /COM:1", "!stays resident", "",
                                                   "then run any game:", "every one is logged,", "no per-game setup", "",
                                                   "!cost: ~0.35% CPU at", "!70 fps on a PII-450"], size=12)
    s.save("diagram-dos.svg")


def win98():
    s = SVG(960, 760, "FRAMELOG for Windows 98: hooks in memory",
            "FLHOOK.DLL rides inside the game; FRAMELOG.EXE owns the serial port. Nothing on disk changes.")
    s.group(20, 96, 280, 600, GREEN, "FRAMELOG.EXE")
    s.group(320, 96, 620, 600, CYAN, "Game process")

    s.box(40, 116, 240, 162, GREEN, "Loader", ["starts FLHOOK.DLL in", "every program that", "opens a window", "",
                                               "or launches the game", "paused and loads it", "before its first step"],
          size=12)
    s.arrow([(280, 170), (360, 170)], GREEN, ["inject"], 320, 160, lsize=11)

    s.box(360, 122, 560, 46, CYAN, None, [])
    s.text(640, 150, "FLHOOK.DLL", 16, CYAN, bold=True, anchor="middle")

    hooks = [
        ("DDraw, D3D 5-7", ["`Flip, Blt, BltFast", "shared vtable slots;", "a watchdog re-hooks"]),
        ("Direct3D 8 / 9", ["`Present", "found by following", "Direct3DCreate8/9"]),
        ("Glide 2 / 3", ["`grBufferSwap", "a small jump at the", "start of the function"]),
        ("OpenGL", ["`wglSwapBuffers", "any GL DLL or MiniGL", "+ gdi32 SwapBuffers"]),
    ]
    for i, (h, b) in enumerate(hooks):
        x = 360 + i * 142
        s.arrow([(x + 64, 168), (x + 64, 190)], CYAN, width=1.5)
        s.box(x, 192, 134, 112, LAV, h, b, size=11)
        s.arrow([(x + 64, 304), (640, 332)], LAV, width=1.6)

    s.box(420, 334, 440, 132, ORANGE, "Is it really a frame?", [
        "the call worked (not \"still drawing\")", "outermost call only: D3D8 over DirectDraw,",
        "SwapBuffers over Glide never count twice", "only the program being logged", "flips win over blts in the same game"],
        size=12)
    s.arrow([(640, 466), (640, 490)], ORANGE)
    s.box(420, 492, 440, 52, GREEN, None, [])
    s.text(640, 515, "RDTSC on entry = the frame's time", 14, GREEN, bold=True, anchor="middle")
    s.text(640, 534, "!like PresentMon's MsBetweenPresents"[1:], 11, DIM, italic=True, anchor="middle")
    s.arrow([(640, 544), (640, 586)], GREEN)

    s.box(40, 588, 880, 52, YEL, None, [], fill="#1a1a00")
    s.text(480, 610, "shared ring: 4096 frame events in a file mapping above 80000000h", 13, YEL, bold=True,
           anchor="middle")
    s.text(480, 628, "Win9x maps it at the same address in every process, so the game writes and the loader reads",
           11, DIM, italic=True, anchor="middle")

    s.arrow([(160, 588), (160, 520)], GREEN)
    s.box(40, 400, 240, 118, GREEN, "Worker thread", ["drains the ring,", "builds H / M / B / F / E", "records and",
                                                      "hands them to the port"], size=12)
    s.arrow([(160, 400), (160, 384)], YEL)
    s.box(40, 290, 240, 92, YEL, "COM port", ["`WriteFile  >>> host", "`ReadFile   <<< S / X"], size=12)

    s.lines(480, 724, ["Patches live only in memory and are put back when FRAMELOG quits. No fake ddraw.dll or "
                       "opengl32.dll. Windows 95 / 98 / ME."], 12, anchor="middle")
    s.save("diagram-win98.svg")


def timing():
    s = SVG(960, 590, "What counts as a frame, on a timeline",
            "Every frame time is the gap between two \"show it now\" moments, measured with the CPU's own clock.")
    x0, x1 = 60, 920
    # host row
    s.text(x0 - 30, 122, "HOST", 13, PINK, bold=True)
    s.raw('<line x1="%d" y1="130" x2="%d" y2="130" stroke="%s" stroke-width="1.5"/>' % (x0 + 30, x1, PINK))
    s.arrow([(130, 130), (130, 236)], PINK, width=2)
    s.text(138, 150, "S", 15, PINK, bold=True)
    s.arrow([(842, 130), (842, 236)], PINK, width=2)
    s.text(850, 150, "X", 15, PINK, bold=True)

    # game row
    s.text(x0 - 30, 262, "GAME", 13, GREEN, bold=True)
    s.raw('<line x1="%d" y1="250" x2="%d" y2="250" stroke="%s" stroke-width="2"/>' % (x0 + 30, x1, GREEN))
    flips = [100, 200, 300, 400, 560, 660, 760, 880]
    for i, fx in enumerate(flips):
        c = GREY if fx < 130 or fx > 842 else (YEL if fx != 200 else CYAN)
        s.raw('<line x1="%d" y1="222" x2="%d" y2="278" stroke="%s" stroke-width="4"/>' % (fx, fx, c))
    s.text(100, 300, "before S:", 11, DIM, italic=True, anchor="middle")
    s.text(100, 314, "not logged", 11, DIM, italic=True, anchor="middle")
    s.text(200, 300, "B = start line", 12, CYAN, bold=True, anchor="middle")
    s.text(200, 314, "(not a frame)", 11, DIM, italic=True, anchor="middle")
    s.text(880, 300, "after X", 11, DIM, italic=True, anchor="middle")
    labels = ["F1", "F2", "F3", "F4", "F5"]
    for i, fx in enumerate(flips[2:7]):
        s.text(fx, 300, labels[i], 13, YEL, bold=True, anchor="middle")
    # deltas
    for a, b in zip(flips[1:6], flips[2:7]):
        s.arrow([(a + 4, 200), (b - 4, 200)], ORANGE, width=1.5, both=True)
    s.text(250, 192, "delta", 12, ORANGE, anchor="middle")
    s.text(350, 192, "delta", 12, ORANGE, anchor="middle")
    s.text(480, 192, "long delta = a stutter", 12, ORANGE, bold=True, anchor="middle")
    s.text(610, 192, "delta", 12, ORANGE, anchor="middle")
    s.text(710, 192, "delta", 12, ORANGE, anchor="middle")
    s.text(842, 262, "E", 15, PINK, bold=True, anchor="middle")

    # zoom on a DOS flip burst
    s.raw('<path d="M650,280 L560,360 M670,280 L760,360" stroke="%s" stroke-width="1" stroke-dasharray="4 3"/>' % GREY)
    s.box(420, 360, 500, 120, GREY, "DOS close-up: one flip, two port writes", [], fill=PANEL, size=12)
    s.raw('<line x1="440" y1="450" x2="600" y2="450" stroke="%s" stroke-width="1.5"/>' % GREEN)
    s.raw('<line x1="500" y1="420" x2="500" y2="466" stroke="%s" stroke-width="4"/>' % YEL)
    s.raw('<line x1="528" y1="426" x2="528" y2="466" stroke="%s" stroke-width="3"/>' % GREY)
    s.text(500, 414, "0Ch", 11, CODE, mono=True, anchor="middle")
    s.text(536, 420, "0Dh", 11, CODE, mono=True, anchor="start")
    s.text(620, 430, "port writes < 0.5 ms apart", 12, TEXT)
    s.text(620, 448, "= one flip, timed at the", 12, TEXT)
    s.text(620, 466, "first (yellow) write", 12, TEXT)

    s.lines(40, 360, ["*The rules", "N frames shown after S", "-> N-1 frame times", "",
                      "ms = delta / tsc_hz x 1000", "!(tsc_hz comes in the H header)", "",
                      "only successful presents count", "!(Win98: \"still drawing\" is not a frame)"], 13)
    s.lines(480, 562, ["Averages hide the long deltas. FRAMELOG keeps every one, so 1% and 0.1% lows show the "
                       "stutter."], 13, anchor="middle")
    s.save("diagram-timing.svg")


def protocol():
    s = SVG(960, 720, "The serial protocol: small, fixed records",
            "8N1, 115200 baud, little-endian. Every record carries a checksum so one bad byte never derails a log.")
    # byte layout
    s.text(40, 112, "Every record", 15, YEL, bold=True)
    cells = [("A5h", 70, YEL), ("type", 70, CYAN), ("payload (fixed size per type)", 300, GREEN), ("sum", 70, PINK)]
    x = 40
    for t, w, c in cells:
        s.box(x, 124, w, 40, c, None, [], fill=PANEL)
        s.text(x + w / 2, 150, t, 13, c, bold=True, anchor="middle")
        x += w + 4
    s.lines(580, 136, ["sum = (type + payload bytes) mod 256", "a reader that loses its place scans for A5h",
                       "and drops anything whose sum is wrong"], 12)
    s.text(40, 196, "Example: one frame", 13, YEL, bold=True)
    cells = [("A5", 50), ("'F'", 50), ("frame u16", 110), ("delta u32 (TSC ticks)", 230), ("sum", 50)]
    x = 40
    for t, w in cells:
        s.box(x, 206, w, 34, GREY, None, [], fill=PANEL)
        s.text(x + w / 2, 228, t, 12, CODE, mono=True, anchor="middle")
        x += w + 4
    s.text(560, 228, "= 9 bytes = 90 bits on the wire -> 1280 frames/s at 115200", 12, TEXT)

    # table
    s.text(40, 284, "Record types", 15, YEL, bold=True)
    rows = [("H", "8", "header: version, DOS/Win98, tsc_hz, modes"), ("M", "16", "run info chunk: gpu, res, cpu..."),
            ("B", "8", "begin: TSC when logging started"), ("F", "6", "frame: number + delta since last"),
            ("G", "10", "same as F, 64-bit delta (long pause)"), ("D", "4", "frames lost (ring full)"),
            ("E", "8", "end: total frames + lost")]
    y = 300
    s.box(40, y, 430, 26 + 26 * len(rows), CYAN, None, [], fill=PANEL)
    s.text(56, y + 18, "type", 12, CYAN, bold=True)
    s.text(104, y + 18, "bytes", 12, CYAN, bold=True)
    s.text(156, y + 18, "meaning", 12, CYAN, bold=True)
    for i, (t, n, m) in enumerate(rows):
        yy = y + 44 + i * 26
        s.text(68, yy, t, 14, YEL, bold=True, mono=True, anchor="middle")
        s.text(122, yy, n, 12, TEXT, anchor="middle")
        s.text(156, yy, m, 12, TEXT)
    s.lines(40, 540, ["*Host -> game PC: single bytes", "`S  start logging", "`X  stop logging",
                      "!The DOS TSR reads them at the next flip;", "!unknown bytes are ignored."], 13)

    # sequence
    hx, gx = 560, 860
    top, bot = 290, 696
    s.box(hx - 60, 266, 120, 30, PINK, None, [])
    s.text(hx, 286, "HOST", 13, PINK, bold=True, anchor="middle")
    s.box(gx - 60, 266, 120, 30, GREEN, None, [])
    s.text(gx, 286, "GAME PC", 13, GREEN, bold=True, anchor="middle")
    s.raw('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-dasharray="4 4"/>' % (hx, 296, hx, bot, PINK))
    s.raw('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-dasharray="4 4"/>' % (gx, 296, gx, bot, GREEN))
    msgs = [(">", "S", PINK), ("<", "H  header", YEL), ("<", "M M M  run info", LAV), ("<", "B  begin", YEL),
            ("<", "F F F F ...  one per frame", GREEN), ("<", "D  lost frames (rare)", ORANGE),
            ("<", "M  mode changed", LAV), ("<", "F F F ...", GREEN), (">", "X", PINK), ("<", "E  totals", YEL)]
    y = 322
    for d, t, c in msgs:
        if d == ">":
            s.arrow([(hx + 2, y), (gx - 4, y)], c, width=2)
        else:
            s.arrow([(gx - 2, y), (hx + 4, y)], c, width=2)
        s.text((hx + gx) / 2, y - 6, t, 12, c, bold=True, anchor="middle")
        y += 37
    s.save("diagram-protocol.svg")


def host():
    s = SVG(960, 560, "The host tools: from bytes to graphs",
            "Small Python scripts from serial-bench. They run on any modern PC; the CSV is the hand-off point.")
    s.box(24, 110, 160, 120, YEL, "Serial in", ["COM3, /dev/ttyUSB0", "or socket:// for", "an emulator"], size=12)
    s.arrow([(184, 170), (220, 170)], YEL)
    s.box(222, 110, 190, 120, LAV, "flproto.py", ["decodes records,", "checks sums, resyncs", "after line noise,",
                                                   "joins M chunks"], size=12)
    s.arrow([(412, 170), (448, 170)], LAV)
    s.box(450, 96, 250, 186, PINK, "fllog.py", ["live line: fps, slowest", "frame, lost frames", "",
                                                 "--suite: one stream ->", "one CSV per timedemo", "",
                                                 "says PORT BUSY / NO BYTES", "instead of an empty CSV"], size=12)
    s.arrow([(700, 170), (736, 170)], PINK)
    s.box(738, 110, 198, 140, GREY, "CSV per run", ["frame times in ms", "# gpu= res= cpu= game=", "",
                                                    "!your options win;", "!the game PC's run info", "!fills the gaps"],
          size=12)

    s.arrow([(800, 250), (640, 344)], CYAN)
    s.arrow([(870, 250), (870, 344)], CYAN)
    s.box(450, 346, 290, 140, CYAN, "flstats.py", ["frames, length, average fps", "min / max frame", "1% and 0.1% lows",
                                                   "PNG of every frame time", "!--group-by gpu, --where, --skip"],
          size=12)
    s.box(752, 346, 184, 140, CYAN, "flreport.py", ["90s-style HTML", "Retro GPU Shootout:", "per game, per card,",
                                                    "per run, + CSV/JSON", "!--3d magazine charts"], size=12)

    s.box(24, 346, 388, 140, ORANGE, "flcap.py  (no serial needed)", ["for games that never flip: record the VGA",
                                                                       "output with a capture card; it finds new",
                                                                       "frames, tear lines and runts in the video",
                                                                       "and writes the same kind of CSV",
                                                                       "!--serial run.csv lines both up"], size=12,
          dashed=True)
    s.arrow([(330, 346), (330, 314), (718, 314), (718, 236), (736, 236)], ORANGE, width=1.8, dashed=True)
    s.text(524, 307, "same CSV format", 11, ORANGE, italic=True, anchor="middle")
    s.lines(480, 524, ["Recording: FLLOG.BAT  -  Reports: REPORT.BAT  -  Cable check: LINKTEST.BAT"], 13,
            anchor="middle")
    s.save("diagram-host.svg")


if __name__ == "__main__":
    overview()
    dos()
    win98()
    timing()
    protocol()
    host()
