@ECHO OFF
REM WATCHTST.BAT [FRAMELOGDIR] - FRAMELOG /WATCH test, fully automatic (about 1 minute, no keys).
REM Boot to plain MS-DOS (no SC55 / HDPMI loaded yet), then WATCHTST. It loads FRAMELOG's own HDPMI32i
REM (FRAMELOG\HDPMI), FRAMELOG /WATCH, runs FLIP 20 70 (page flips) and FLIP 20 35 10 C (screen copies)
REM and says PASS or FAIL for each. Host: log a run as usual (optional). Results: C:\FLRES\WATCH.TXT.
SET FL=%1
IF "%FL%"=="" SET FL=C:\FRAMELOG
IF NOT EXIST %FL%\FRAMELOG.EXE GOTO nofl
IF NOT EXIST %FL%\HDPMI\HDPMI32I.EXE GOTO nofl
IF NOT EXIST C:\FLRES\NUL MD C:\FLRES
IF EXIST C:\FLRES\WATCH.TXT DEL C:\FLRES\WATCH.TXT
%FL%\HDPMI\HDPMI32I.EXE -r -x > NUL
%FL%\FRAMELOG /WATCH /AUTO > C:\FLRES\WLOAD.TXT
IF ERRORLEVEL 1 GOTO loadfail
%FL%\FRAMELOG /STATUS > C:\FLRES\W0.TXT
%FL%\FLWCTL STAT > C:\FLRES\WHOST.TXT
IF ERRORLEVEL 2 GOTO stock
ECHO.
ECHO Test 1 of 2: FLIP 20 70 (page flips, 20 seconds) ...
%FL%\FLIP 20 70 > C:\FLRES\WFLIP.TXT
%FL%\FRAMELOG /STATUS > C:\FLRES\W1.TXT
ECHO Test 2 of 2: FLIP 20 35 10 C (screen copies for /WATCH, 20 seconds) ...
%FL%\FLIP 20 35 10 C > C:\FLRES\WFLIPC.TXT
%FL%\FRAMELOG /STATUS > C:\FLRES\W2.TXT
%FL%\FLWCTL CHECK flips C:\FLRES\WFLIP.TXT C:\FLRES\W0.TXT C:\FLRES\W1.TXT "flips seen" >> C:\FLRES\WATCH.TXT
%FL%\FLWCTL CHECK /WATCH C:\FLRES\WFLIPC.TXT C:\FLRES\W1.TXT C:\FLRES\W2.TXT "): frames" >> C:\FLRES\WATCH.TXT
%FL%\FLWCTL STAT >> C:\FLRES\WATCH.TXT
ECHO.
TYPE C:\FLRES\WATCH.TXT
ECHO.
ECHO Done. Send C:\FLRES (and the host's CSV if you logged). Reboot before playing.
GOTO end
:nofl
ECHO FRAMELOG.EXE or HDPMI\HDPMI32I.EXE is not in %FL%. Run: WATCHTST FRAMELOGDIR
GOTO end
:loadfail
TYPE C:\FLRES\WLOAD.TXT
ECHO FRAMELOG did not load: reboot to plain MS-DOS and run WATCHTST again.
GOTO end
:stock
ECHO FAIL: another HDPMI32i was already loaded, /WATCH off > C:\FLRES\WATCH.TXT
ECHO Another HDPMI32i was already loaded (SC55 or AUTOEXEC.BAT), so /WATCH is off.
ECHO Reboot to plain MS-DOS without SC55 / HDPMI and run WATCHTST again.
:end
