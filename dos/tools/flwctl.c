/* FLWCTL OFF|STAT - test helper for FRAMELOG /WATCH cost runs (FRAMELOG's HDPMI32I.EXE only). OFF sets VGA mode
 * 13h (FRAMELOG arms its 13h layout), then clears the host's 4 write watches: FRAMELOG keeps its copy of the layout,
 * so the next program's mode 13h runs unwatched; its return to text mode re-syncs FRAMELOG (the next 13h is watched).
 * ON sets the 13h layout again (A0000h + 0, 16000, 32000, 48000). STAT prints the host's counters. */
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <dpmi.h>
#include "lib/hdpmipt.h"

int main(int argc, char **argv)
{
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
