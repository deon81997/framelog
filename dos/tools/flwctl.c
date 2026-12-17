/* FLWCTL OFF|STAT - test helper for FRAMELOG /WATCH cost runs (FRAMELOG's HDPMI32I.EXE only). OFF sets VGA mode
 * 13h (FRAMELOG arms its 13h layout), then clears the host's 4 write watches: FRAMELOG keeps its copy of the layout,
 * so the next program's mode 13h runs unwatched; its return to text mode re-syncs FRAMELOG (the next 13h is watched).
 * ON sets the 13h layout again (A0000h + 0, 16000, 32000, 48000). STAT prints the host's counters.
 * CHECK NAME FLIP.TXT BEFORE.TXT AFTER.TXT KEY: PASS if FRAMELOG's count after KEY ("flips seen" or "): frames") in
 * the /STATUS files grew by FLIP's "FLIP: N frames" (-2..+2 +1%); prints one line, ERRORLEVEL 1 on FAIL (WATCHTST.BAT). */
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <stdlib.h>
#include <dpmi.h>
#include "lib/hdpmipt.h"

static long num_after(const char *file, const char *key)
{
    char line[512]; FILE *f = fopen(file, "r"); long v = -1;
    if (!f) return -1;
    while (v < 0 && fgets(line, sizeof line, f)) {
        char *p = strstr(line, key);
        if (p) { p += strlen(key); while (*p && (*p < '0' || *p > '9')) p++; if (*p) v = strtol(p, NULL, 10); }
    }
    fclose(f); return v;
}

int main(int argc, char **argv)
{
    if (argc > 6 && !strcasecmp(argv[1], "CHECK")) {
        long drawn = num_after(argv[3], "FLIP:"), a = num_after(argv[4], argv[6]), b = num_after(argv[5], argv[6]);
        long got = (a < 0 || b < 0) ? -1 : b - a; int ok = drawn > 0 && got >= drawn - 2 && got <= drawn + 2 + drawn / 100;   /* + FLIP exit / BIOS start-address writes count as flips */
        printf("%s %s: FLIP drew %ld frames, FRAMELOG counted %ld\n", ok ? "PASS" : "FAIL", argv[2], drawn, got);
        return ok ? 0 : 1;
    }
    HDPMIPT_WREGS r; int k;
    memset(&r, 0, sizeof r);
    if (!HDPMIPT_WatchCall(&r) || r.eax != 0x464C5731u) { puts("FLWCTL: needs FRAMELOG's HDPMI32I.EXE"); return 2; }
    if (argc > 1 && !strcasecmp(argv[1], "OFF")) { __dpmi_regs v; memset(&v, 0, sizeof v); v.x.ax = 0x13; __dpmi_int(0x10, &v); memset(&r, 0, sizeof r); r.ebx = 4 | 0xFF00; HDPMIPT_WatchCall(&r); }
    else if (argc > 1 && !strcasecmp(argv[1], "ON"))
        for (k = 0; k < 4; k++) { memset(&r, 0, sizeof r); r.ebx = 3 | (k << 8); r.esi = 0xA0000 + k * 16000; r.ecx = 4 | (1 << 8); HDPMIPT_WatchCall(&r); }
    memset(&r, 0, sizeof r); r.ebx = 5; HDPMIPT_WatchCall(&r);
    printf("FLWCTL: hits %lu, merged %lu, callbacks %lu, skipped %lu, DR7 %08lX\n", (unsigned long)r.eax, (unsigned long)r.ecx,
           (unsigned long)r.edx, (unsigned long)r.esi, (unsigned long)r.edi);
    return 0;
}
