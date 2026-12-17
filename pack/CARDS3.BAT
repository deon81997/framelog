@ECHO OFF
REM CARDS3.BAT [DUKEDIR] [FRAMELOGDIR] - FRAMELOG video-card test, part 3: banked VESA: FRAMELOG /BANK, Duke 640x480, FLIP K
REM Boot to MS-DOS (no SBEMU needed), then CARDS3. On the host PC: HOST\CARDS.BAT, part 3.
REM Defaults C:\DUKE3D and C:\FRAMELOG. Results: C:\FLRES. No keys: start the host part first, every step runs and is logged by itself.
SET DUKE=%1
IF "%DUKE%"=="" SET DUKE=C:\DUKE3D
SET FL=%2
IF "%FL%"=="" SET FL=C:\FRAMELOG
IF NOT EXIST %FL%\FRAMELOG.EXE GOTO nofl
IF NOT EXIST C:\FLRES\NUL MD C:\FLRES
IF EXIST %FL%\HDPMI32I.EXE %FL%\HDPMI32I.EXE -r -x > NUL
IF NOT EXIST %FL%\HDPMI32I.EXE IF EXIST C:\HDPMI\HDPMI32I.EXE C:\HDPMI\HDPMI32I.EXE -r -x > NUL
IF NOT EXIST %FL%\HDPMI32I.EXE IF EXIST C:\SC55\HDPMI32I.EXE C:\SC55\HDPMI32I.EXE -r -x > NUL
IF NOT EXIST %FL%\HDPMI32I.EXE IF EXIST C:\NUKEDSB\HDPMI32I.EXE C:\NUKEDSB\HDPMI32I.EXE -r -x > NUL
%FL%\FRAMELOG /BANK > C:\FLRES\LOAD3.TXT
IF ERRORLEVEL 1 GOTO loadfail
%FL%\FRAMELOG /STATUS > C:\FLRES\LOAD3S.TXT
ECHO Start the host part now if it is not running (FRAMELOG HOST: Card test).
%FL%\FRAMELOG /WAIT
IF NOT EXIST %DUKE%\DUKE3D.EXE GOTO noduke
ECHO.
ECHO Step 1 of 2: Duke 3D 640x480 (ScreenMode 1). It plays its demo and quits by itself after a minute.
%FL%\FRAMELOG /NEXT:duke-640x480-bank
%FL%\DUKECFG %DUKE% 1 640 480
C:
CD %DUKE%
IF "%FLNODUKE%"=="" %FL%\FRAMELOG /QUIT:60
IF "%FLNODUKE%"=="" DUKE3D.EXE
CD \
%FL%\DUKECFG %DUKE% /RESTORE > NUL
%FL%\FRAMELOG /STATUS > C:\FLRES\S6.TXT
ECHO.
ECHO Step 2 of 2: FLIP 20 70 10 K (banked VESA, 20 seconds)
%FL%\FRAMELOG /NEXT:flipk-bank
%FL%\FLIP 20 70 10 K > C:\FLRES\FLIPK.TXT
%FL%\FRAMELOG /STATUS > C:\FLRES\S7.TXT
%FL%\FRAMELOG /END
ECHO.
ECHO Done: send the files in C:\FLRES and the host's results folder.
GOTO end
:nofl
ECHO FRAMELOG.EXE is not in %FL%. Run: CARDS3 DUKEDIR FRAMELOGDIR
GOTO end
:loadfail
TYPE C:\FLRES\LOAD.TXT
ECHO FRAMELOG did not load. If it says HDPMI32i: copy HDPMI32I.EXE (from the
ECHO NUKED SB-EMU pack or the HX package) into %FL% and run this again.
GOTO end
:noduke
ECHO No %DUKE%\DUKE3D.EXE: Duke steps skipped. Run with the Duke folder, e.g.
ECHO   CARDS1 D:\GAMES\DUKE3D
:end
